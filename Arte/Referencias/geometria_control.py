"""Lectura de GLB propios y distancias a cubierta y a malla. NumPy y SciPy."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import json,struct,hashlib
root=Path(__file__).resolve().parent
def triangulos(nombre):
    """Los activos propios tienen transformaciones de nodo por traslación, sin índices dispersos."""
    data=(nombre if isinstance(nombre,Path) else root/f'{nombre}_ensayo.glb').read_bytes()
    assert data[:4]==b'glTF'
    L=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+L])
    def lee(indice):
        a=doc['accessors'][indice]
        v=doc['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v and 'sparse' not in a
        tipo={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        n={'VEC3':3,'SCALAR':1}[a['type']]
        offset=28+L+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(data,dtype=tipo,count=a['count']*n,offset=offset).reshape((-1,n))
    mallas=[]
    for node in doc['nodes']:
        assert not any(k in node for k in ('rotation','scale','matrix','children'))
        for pr in doc['meshes'][node['mesh']]['primitives']:
            v=lee(pr['attributes']['POSITION']).astype('float64')+node.get('translation',[0,0,0])
            v=v[:,[0,2,1]]*[1,-1,1]
            mallas.append(v[lee(pr['indices']).reshape((-1,3))])
    return np.concatenate(mallas),hashlib.sha256(data).hexdigest()
def corte_vertical(tris,xy):
    """Rayo desde arriba. Tomamos el mayor Z de todas las caras con proyección no degenerada."""
    centro=tris[:,:,:2].mean(axis=1)
    radio=np.linalg.norm(tris[:,:,:2]-centro[:,None,:],axis=2).max(axis=1)+1e-6
    i,j,k=tris.transpose(1,0,2)
    a=j-i
    b=k-i
    det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    q=np.where(abs(det)>1.e-10)[0]
    hits=cKDTree(xy).query_ball_point(centro[q],radio[q])
    f=np.repeat(q,[len(h)for h in hits])
    h=np.concatenate(hits).astype(int)
    delta=xy[h]-i[f,:2]
    u=(delta[:,0]*b[f,1]-delta[:,1]*b[f,0])/det[f]
    v=(delta[:,1]*a[f,0]-delta[:,0]*a[f,1])/det[f]
    valid=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)
    z=i[f,2]+u*a[f,2]+v*b[f,2]
    salida=np.full(len(xy),-np.inf)
    np.maximum.at(salida,h[valid],z[valid])
    return salida
def distancia_superficie(tris,puntos):
    """Distancia 3D mínima a cualquier triángulo. Cada vértice da una cota superior.
    Se descarta una cara solo si toda su esfera queda más lejos que esa cota.
    """
    centro=tris.mean(axis=1)
    radio=np.linalg.norm(tris-centro[:,None,:],axis=2).max(axis=1)+1.e-6
    sup=cKDTree(tris.reshape((-1,3))).query(puntos)[0]
    tree=cKDTree(puntos)
    i,j,k=tris.transpose(1,0,2)
    a=j-i
    b=k-i
    normal=np.cross(a,b)
    norm2=(normal*normal).sum(axis=1)
    for begin in range(0,len(tris),2000):
        s=np.arange(begin,min(begin+2000,len(tris)))
        s=s[norm2[s]>1.e-20]
        if len(s)==0:continue
        hits=tree.query_ball_point(centro[s],radio[s]+np.max(sup)+1.e-7)
        f=np.repeat(s,[len(h)for h in hits])
        if not len(f):continue
        h=np.concatenate(hits).astype(int)
        cercano=np.linalg.norm(puntos[h]-centro[f],axis=1)<sup[h]+radio[f]+1.e-7
        f=f[cercano];h=h[cercano]
        n=normal[f];p=puntos[h];m=norm2[f]
        producto=lambda x,y:(x*y).sum(axis=1)
        u=producto(np.cross(p-i[f],b[f]),n)/m
        v=producto(np.cross(a[f],p-i[f]),n)/m
        interior=(u>=0)&(v>=0)&(u+v<=1)
        dist=np.full(len(f),np.inf)
        dist[interior]=(abs(producto(p-i[f],n))/np.sqrt(m))[interior]
        for x,y in [(i,j),(i,k),(j,k)]:
            dx=y[f]-x[f]
            px=p-x[f]
            t=np.clip(producto(px,dx)/producto(dx,dx),0,1)
            dist=np.minimum(dist,np.linalg.norm(px-dx*t[:,None],axis=1))
        np.minimum.at(sup,h,dist)
    return sup
def zona(poly,datos):
    """Interior por paridad con margen de 40 cm a todos los segmentos."""
    x,y=datos.T
    dentro=np.zeros(len(datos),bool)
    dist=np.ones(len(datos))*np.inf
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        v=b-a
        if v@v<1.e-8:continue
        rel=datos-a
        p=np.clip((rel@v)/(v@v),0.,1.)
        dist=np.minimum(dist,np.linalg.norm(rel-p[:,None]*v,axis=1))
        if abs(v[1])>1.e-9:
            dentro^=((a[1]>y)!=(b[1]>y))&(x<a[0]+(y-a[1])*v[0]/v[1])
    return dentro&(dist>=.40)
def resumen(error):
    mask=np.isfinite(error)
    e=error[mask]
    return dict(observaciones=len(mask),sin_corte=int((~mask).sum()),sesgo_mediano=round(float(np.median(e)),3),
                error_abs_mediano=round(float(np.median(abs(e))),3),p95_abs=round(float(np.quantile(abs(e),.95)),3),
                maximo_abs=round(float(np.max(abs(e))),3),porcentaje_menor_05_m=round(100*np.sum(abs(e)<.5)/len(mask),2))
# Ensayo sintético de un triángulo en cota 1 y puntos interiores, exteriores y de borde.
test_tri=np.array([[[0.,0.,1.],[2.,0.,1.],[0.,2.,1.]]])
test_pts=np.array([[.2,.3,.2],[0.,0.,3.],[.5,.4,1.],[1.5,1.5,1.],[.1,2.1,1.]])
assert np.allclose(corte_vertical(test_tri,test_pts[:,:2]),np.array([1.,1.,1.,-np.inf,-np.inf]))
assert np.allclose(distancia_superficie(test_tri,test_pts),[.8,2,0,.5**.5,.02**.5])
