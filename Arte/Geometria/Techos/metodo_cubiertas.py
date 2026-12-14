"""Triangulación, ajuste y control común del casco y la extensión exterior, en metros."""
import math,collections,struct,json
import numpy as np
from shapely import constrained_delaunay_triangles
from scipy.spatial import cKDTree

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
