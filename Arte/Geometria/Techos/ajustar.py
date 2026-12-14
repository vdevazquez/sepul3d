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
def triangulate(p,step=1.88):
    # Partir exclusivamente aristas compartidas. El criterio solo depende de los dos
    # extremos y preserva todos los vértices, incluidos anillos interiores.
    points=[];tri=[];mapped={}
    def add(a):
        if a not in mapped:
            mapped[a]=len(points)
            points.append(a)
        return mapped[a]
    def half(a,b):return tuple((u+v)*.5 for u,v in zip(a,b))
    def split(a,b,c):
        if math.dist(a,b)>step:
            d=half(a,b)
            if math.dist(b,c)>step:
                e=half(b,c)
                if math.dist(c,a)>step:
                    f=half(c,a)
                    for x,y,z in [(a,d,f),(d,b,e),(f,e,c),(d,e,f)]:split(x,y,z)
                else:
                    for x,y,z in [(a,d,c),(d,e,c),(d,b,e)]:split(x,y,z)
            elif math.dist(c,a)>step:split(c,a,b)
            else:
                split(a,d,c);split(d,b,c)
        elif math.dist(b,c)>step:split(b,c,a)
        elif math.dist(c,a)>step:split(c,a,b)
        else:tri.append((add(a),add(b),add(c)))
    for cell in constrained_delaunay_triangles(p).geoms:
        a,b,c=cell.exterior.coords[:3]
        if not cell.exterior.is_ccw:b,c=c,b
        split(a,b,c)
    pts=np.asarray(points);tri=np.array(tri,dtype=int)
    h=pts[tri]
    V=h[:,1:,:]-h[:,0:1,:]
    ar=np.linalg.det(V)*.5
    assert np.min(ar)>0 and abs(ar.sum()-p.area)<.00001
    edges=collections.Counter()
    for a,b,c in tri:
        for i,j in [(a,b),(b,c),(c,a)]:
            if (j,i) in edges:del edges[j,i]
            else:edges[i,j]+=1
    assert all(n==1 for n in edges.values())
    assert abs(sum(math.dist(pts[a],pts[b]) for a,b in edges)-p.length)<.00001
    return pts,tri,np.array(list(edges))
def pred(vertices,src):
    # Ajuste local sin extrapolar chimeneas o sombras del vecino.
    d,idx=cKDTree(src[:,:2]).query(vertices, min(18,len(src)))
    z=src[idx,2]
    off=src[idx,:2]-vertices[:,None]
    X=np.concatenate([np.ones((*idx.shape,1)),off],axis=-1)
    w0=np.exp(-np.square(d/np.maximum(.89,d[:,0:1]+.53)))
    med=np.median(z[:,:8],axis=1,keepdims=True)
    w=w0/(1+np.square((z-med)/.42))
    for _ in range(3):
        A=X.transpose(0,2,1)*w[:,None,:]
        p=np.linalg.solve(A@X+np.diag([.0000001,.04,.04]),A@z[...,None])
        error=z-(X@p)[...,0]
        w=w0/(1+np.square(error/.165))
    values=np.clip(p[:,0,0],z[:,:6].min(1)-.37,z[:,:6].max(1)+.37)
    steep=np.linalg.norm(p[:,1:,0],axis=1)>.94
    values[steep]=med[steep,0]
    return values,d[:,0]
def validation(xyz,t,obs):
    pts=xyz[t,:2]
    mat=np.linalg.inv((pts[:,1:]-pts[:,0:1]).transpose(0,2,1))
    out=[]
    for group in np.array_split(obs,1+len(obs)//90):
        uv=np.einsum('tij,ntj->nti',mat,group[:,None,:2]-pts[None,:,0,:])
        weights=np.concatenate([1-uv.sum(2,keepdims=True),uv],axis=-1)
        ip=weights.min(axis=2).argmax(axis=1)
        w=weights[np.arange(len(group)),ip,:]
        assert w.min()>-.001
        out.extend(abs((w*xyz[t[ip],2]).sum(axis=1)-group[:,2]))
    return np.asarray(out)
# Sectores visuales, compartiendo la misma referencia mundial y conservando la clave.
def sector(name):
    return {'nombre':name,'partes':[],'vertices':[],'indices':[]}
def add_geometry(b,v,t,edges,floor,color):
    # Todos los conjuntos tienen cara superior, faldones y fondo.
    # Orden en Blender y rotación de determinante positivo para glTF.
    n=len(v)
    vv=np.vstack((v,np.column_stack([v[:,:2],np.full(n,floor)])))
    a,d=edges.T
    faces=np.vstack([t,t[:,::-1]+n,np.c_[a+n,d+n,d],np.c_[a+n,d,a]])
    count=collections.Counter((i,j) for f in faces for i,j in zip(f,np.roll(f,-1)))
    assert all(num==1 and count[j,i]==1 for (i,j),num in count.items())
    v3=vv[faces]
    normals=np.cross(v3[:,1]-v3[:,0],v3[:,2]-v3[:,0])
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    assert np.all(normals[:len(t),2]>0)
    # Paredes en tono neutro. Una única muestra de color por cubierta, sin texturas privadas.
    color0=np.tile(np.array([.643,.573,.455]),(len(faces),1))
    color0[:len(t)]=color
    color0[len(t):2*len(t)]*=.73
    data=np.concatenate([v3[:,:,[0,2,1]]*[1,1,-1],
        np.tile((normals[:,[0,2,1]]*[1,1,-1])[:,None,:],(1,3,1)),np.tile(color0[:,None,:],(1,3,1))],axis=2).reshape(-1,9)
    b['vertices'].append(data)
def export(name,batches):
    blob=bytearray()
    cr='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, producto derivado sin carácter oficial.'
    graph={'asset':{'version':'2.0','generator':'Taller Sepúlveda · cubiertas 2025','copyright':cr},'scene':0,
    'scenes':[{'nodes':[]}],'nodes':[],'materials':[{'name':'Cubiertas de ensayo y volumen neutro','pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'roughnessFactor':.96,'metallicFactor':0}}],
    'meshes':[],'accessors':[],'bufferViews':[]}
    def store(values,target=34962):
        v=np.ascontiguousarray(values)
        components=v.shape[1] if v.ndim==2 else 1
        view={'buffer':0,'byteOffset':len(blob),'byteLength':v.nbytes,'target':target}
        blob.extend(v.tobytes())
        accessor={'bufferView':len(graph['bufferViews']),'byteOffset':0,'componentType':5126 if v.dtype==np.float32 else 5125,
            'count':len(v),'type':{1:'SCALAR',3:'VEC3'}[components]}
        if components==3:accessor.update(min=v.min(axis=0).tolist(),max=v.max(axis=0).tolist())
        k=len(graph['accessors']);graph['accessors'].append(accessor);graph['bufferViews'].append(view)
        return k
    for i,sector in enumerate(batches):
        k=sector['nombre']
        joined=np.concatenate(sector['vertices']).astype('float32')
        unique,idx=np.unique(joined,axis=0,return_inverse=True)
        assert np.isfinite(unique).all()
        tri=joined[:,:3].reshape(-1,3,3).astype(float)
        face=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        assert (np.einsum('ij,ij->i',face,joined[::3,3:6])>0).all()
        attr={'POSITION':store(unique[:,:3]),'NORMAL':store(unique[:,3:6]),'COLOR_0':store(unique[:,6:9])}
        graph['meshes'].append({'name':k,'primitives':[{'attributes':attr,'indices':store(idx.astype('<u4').reshape(-1),34963),'mode':4,'material':0}]})
        graph['nodes'].append({'name':k,'mesh':i,'translation':[0,0,0],'extras':{'candidatas':sector['partes'],'estado':'estudio LiDAR 2025'}})
        graph['scenes'][0]['nodes'].append(i)
    graph['buffers']=[{'byteLength':len(blob)}]
    g=json.dumps(graph,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    g+=b' '*(-len(g)%4)
    name.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(g)+len(blob),len(g),0x4e4f534a)+g+struct.pack('<II',len(blob),0x004e4942)+blob)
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
