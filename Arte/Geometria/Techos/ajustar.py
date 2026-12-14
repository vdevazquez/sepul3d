"""Cubiertas en UTM local. Requiere NumPy, SciPy y Shapely 2.2.0. Entrada de Arte/Nube/recortar.py."""
import numpy as np
from pathlib import Path
import math,sys,struct,json,csv,hashlib,collections
from shapely import contains_xy,Polygon,Point,constrained_delaunay_triangles
from scipy.spatial import cKDTree
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
base=root.parents[2]/'BaseOriginal'/'Base_Sepulveda'
g=np.asarray(read(root.parents[1]/'Nube'/'suelo2025.json'))
allparts=read(base/'Volumenes_Catastro.json')
vol=read(root.parent/'volumenes.json')
cloud=Path(sys.argv[1])
raw=np.load(cloud)
isbuilding=raw['c']==6
q=np.stack([raw[k][isbuilding] for k in ['x','y','z','r','g','b']],axis=1).astype(float)
tree=cKDTree(q[:,:2])
def at(xy):
    x,y=xy.T
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=i.astype(int),j.astype(int)
    u,v=i-a,j-b
    return np.where(u+v<=1,(1-u-v)*g[a,b]+u*g[a+1,b]+v*g[a,b+1],(u+v-1)*g[a+1,b+1]+(1-u)*g[a,b+1]+(1-v)*g[a+1,b])
sys.path.insert(0,str(root))
from metodo_cubiertas import triangulate,pred,validation,sector,add_geometry,export
def main():
    report=[];accept=[];batches={};dev=[];old_dev=[];triangles=0
    omit={394,395,396,539,540,542,586,591,817,819}
    rng=np.random.default_rng(140936)
    for i,(floors,rings) in enumerate(allparts):
        p=Polygon(rings[0],rings[1:]);cx,cy=p.centroid.coords[0]
        if math.hypot(cx,cy)>130:continue
        reason=None
        if i in omit:reason='estudio específico'
        elif p.area<6.2:reason='área escasa'
        elif max(map(abs,p.bounds))>=151.9:reason='borde del recorte'
        if reason:report.append([i,reason,round(p.area,3)]+['']*13);continue
        rmax=max(math.dist((cx,cy),a) for a in rings[0])
        candidates=q[tree.query_ball_point([cx,cy],rmax+.005)]
        inner=p.buffer(-.20)
        pts=candidates[contains_xy(inner,*candidates[:,:2].T)]
        if len(pts)<max(30,.8*p.area):report.append([i,'faltan ecos',round(p.area,2),len(pts)]+['']*12);continue
        z50=np.median(pts[:,2])
        if np.percentile(pts[:,2],95)-np.percentile(pts[:,2],5)>7:
            report.append([i,'desnivel ambiguo',round(p.area,2),len(pts)]+['']*12);continue
        vertices,t,edges=triangulate(p)
        test=rng.permutation(len(pts))<len(pts)*.2
        predicted,dt=pred(vertices,pts[~test])
        err=validation(np.c_[vertices,predicted],t,pts[test])
        z0,d=pred(vertices,pts)
        near=np.percentile(d,95)
        low0,top0=vol[i]
        baseline=abs(pts[test,2]-top0)
        if near>1.92 or d.max()>2.7:reason='apoyo disperso'
        elif np.median(err)>.27 or np.percentile(err,95)>.95:reason='residuo alto'
        elif np.percentile(err,95)>np.percentile(baseline,95)+.10 and np.median(err)>np.median(baseline)+.03:reason='sin mejora'
        elif err.max()>2.5:reason='retorno extremo'
        elif np.min(z0-at(vertices))<.55:reason='terreno próximo'
        elif np.max(np.ptp(z0[t],axis=1))>2.65:reason='cambio brusco'
        # Se mantiene la partición de datos de cada parte para que añadir un estudio
        # específico no altere las reservas aleatorias de las piezas posteriores.
        if i in {507,534,829}:reason='estudio específico'
        floor=min(low0,float(at(vertices).min())-1)
        count=2*len(t)+2*len(edges)
        if not reason:
            key=f'Sector_{math.floor(cx/40):+03}_{math.floor(cy/40):+03}'
            b=batches.setdefault(key,sector(key))
            b['partes'].append(i)
            # Color general del retorno, con compensación pequeña para evitar negros absolutos.
            rgb=np.percentile(pts[:,3:6],58,axis=0)
            color=np.clip((rgb/255)**2.2,.085,.73)
            add_geometry(b,np.c_[vertices,z0],t,edges,floor,color)
            triangles+=count;accept.append(i);dev.extend(err);old_dev.extend(baseline)
        report.append([i,reason or 'aceptado',round(p.area,2),len(pts),int(test.sum()),round(near,3),round(np.median(err),3),round(np.percentile(err,95),3),
            round(np.median(baseline),3),round(floor,4),round(top0,4),round(np.min(z0),4),round(z50,4),round(np.max(z0),4),count if not reason else '',key if not reason else ''])
    export(root/'Casco_2025.glb',list(batches.values()))
    with (root/'control.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';');w.writerow('id estado superficie_m2 ecos_interior retencion P95_distancia_m mediana_error_m P95_error_m mediana_anterior_m base_local_m plano_anterior_local_m minimo_local_m mediana_observada_local_m maximo_local_m triangulos sector'.split());w.writerows(report)
    (root/'partes.json').write_text(json.dumps(accept),encoding='utf-8')
    def stats(x):return dict(mediana=round(np.median(x),4),p95=round(np.percentile(x,95),4),p99=round(np.percentile(x,99),4),max=round(max(x),4))
    info={'nube_sha256':hashlib.sha256(cloud.read_bytes()).hexdigest(),'casco_sha256':hashlib.sha256((root/'Casco_2025.glb').read_bytes()).hexdigest(),'n_centroides_130_m':len(report),'estados':collections.Counter(row[1] for row in report),
       'sectores':len(batches),'triangulos':triangles,'retencion_muestras_del_mismo_vuelo':len(dev),'desviacion_absoluta_z_anterior_m':stats(old_dev),'desviacion_absoluta_z_cubiertas_ensayo_m':stats(dev),
       'aviso':'Solo en las piezas seleccionadas por soporte y validación. El control de retención no es una medida de precisión externa.'}
    print(json.dumps(info,ensure_ascii=False,indent=2))
    (root/'revision.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
