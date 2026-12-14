"""Lectura independiente de cubiertas del fondo sobre tesela LiDAR 437-4572, con reserva de control."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import numpy as np,json,csv
from shapely import Polygon,contains_xy
from scipy.spatial import cKDTree
from itertools import combinations
base=Path(__file__).resolve().parent
leer=lambda p:json.loads(p.read_text('utf8'))
P=leer(base.parents[3]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
vol=leer(base.parents[2]/'Geometria/volumenes.json')
vistas=leer(base/'Campo.json')['lecturas']
elegidas=sorted(set(r['parte'] for c in ['Torre','Aerea'] for r in vistas[c] if r['pixeles']>=1000))
red=lambda x:np.round(np.asarray(x,dtype=float),5).tolist()
def modelo(datos,semilla):
    x,y,z=datos[:,:3].T
    xy=np.c_[x,y,np.ones(len(x))]
    rng=np.random.default_rng(semilla)
    ens=rng.permutation(len(z))
    q=ens[::5]
    t=np.delete(ens,np.arange(0,len(z),5))
    planos=[]
    # Cada paño se identifica con los datos de ajuste. La reserva no interviene en el ajuste o elección.
    activos=t.copy()
    for _ in range(5):
        if len(activos)<16:break
        h=rng.choice(activos,size=(360,3))
        M=xy[h]
        k=abs(np.linalg.det(M))>.32
        if not k.any():break
        planos0=np.linalg.solve(M[k],z[h][k,:,None])[:,:,0]
        planos0=planos0[np.linalg.norm(planos0[:,:2],axis=1)<1.]
        if not len(planos0):break
        scores=(abs(xy[activos]@planos0.T-z[activos,None])<.10).sum(axis=0)
        l=planos0[np.argmax(scores)]
        for j in range(3):
            m=abs(xy[activos]@l-z[activos])<.10
            if m.sum()<12:break
            l=np.linalg.lstsq(xy[activos[m]],z[activos[m]],rcond=None)[0]
        if m.sum()<max(12,len(t)*.04):break
        planos.append((l,int(m.sum()),np.median(datos[activos[m],:2],axis=0)))
        activos=activos[~m]
    if not planos:return {}
    def publicar(j):
        l,n,p=planos[j]
        return dict(abc_xyz=red(l),apoyo=n,centro_de_ecos_xy=red(p),pendiente_pct=red(100*np.linalg.norm(l[:2])))
    opts=[]
    for n in [1,2,3,4]:
        for J in combinations(range(len(planos)),n):
            L=np.array([planos[k][0] for k in J])
            d=abs(np.min(xy@L.T,axis=1)-z)
            opts.append((np.mean(np.minimum(.7,d[t]))+.005*n,J,d))
    score,J,d=min(opts,key=lambda a:a[0])
    return dict(n_ajuste=len(t),n_reserva=len(q),planos=[publicar(k)for k in range(len(planos))],
        envolvente=list(J),p50_p95_max_m=red(np.percentile(d[q],[50,95,100])),
        proporcion_reserva_a_15cm=red(np.mean(d[q]<=.15)))
def medir(d):
    tree=cKDTree(d[:,:2])
    res=[]
    for i in elegidas:
        _,pol=P[i]
        p=Polygon(pol[0],pol[1:])
        o=np.array(p.centroid.coords[0])
        r=max(np.linalg.norm(np.array(pol[0])-o,axis=1))+1.
        m=d[tree.query_ball_point(o,r)]
        # Margen al borde de 40 cm para reducir las contaminaciones de esquinas y medianeras.
        q=m[contains_xy(p.buffer(-.40),*m[:,:2].T)]
        info=dict(id=i,area_m2=red(p.area),centro_xy_m=red(o),cota_plana_local_m=vol[i][1],muestras=int(len(q)),
                  estado_tesela='parcial'if p.bounds[3]>-50 else 'completa')
        if len(q):
            c=q[q[:,3]==6]
            info.update(esperado_6=len(c),p05_p50_p95_todas_las_clases=red(np.percentile(q[:,2],[5,50,95])))
            if len(c)>=20:
                info.update(mediana_error_inicial_m=red(np.median(abs(c[:,2]-vol[i][1]))),p05_p50_p95_cubierta=red(np.percentile(c[:,2],[5,50,95])),ajuste=modelo(c,i))
        res.append(info)
    return res
if __name__=='__main__':
    d=np.load(sys.argv[1],allow_pickle=False)
    res=medir(d)
    (base/'Planos.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
    for r in res:
        q=r.get('ajuste')or {}
        print(r['id'],r.get('esperado_6'),r['muestras'],r.get('mediana_error_inicial_m'),q.get('envolvente'),q.get('p50_p95_max_m'),q.get('proporcion_reserva_a_15cm'), [round(t['pendiente_pct'],1)for t in q.get('planos',[])])
