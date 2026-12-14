"""Lectura del patrón de teja solo para los estudios clasificados.
Las caras quedan en el orden del glTF. Vuelta a V de Blender al escribir.
"""
from pathlib import Path
import numpy as np
import hashlib,base64,json
base=Path(__file__).resolve().parent/'Canales'
def cargar():
    h=(base/'Canales.json').read_bytes()
    r=json.loads((base/'Estudio.json').read_bytes())
    assert r['sha256']==hashlib.sha256(h).hexdigest()
    return json.loads(h),r
def firma(v):
    return hashlib.sha256(np.ascontiguousarray(v.astype('<f4')).tobytes()).hexdigest()
def malla(o):
    m=o.data
    assert len(m.materials)==1 and len(m.uv_layers)==1 and len(m.loops)==3*len(m.polygons)
    assert np.allclose(np.array(o.matrix_world)[:3,:3],np.eye(3))
    n=len(m.vertices)
    x=np.empty((n,3),'<f4');m.vertices.foreach_get('co',x.ravel())
    f=np.empty((len(m.polygons),3),'<i4');m.loops.foreach_get('vertex_index',f.ravel())
    return x,f
def proyectar(o,ficha,lectura):
    v,f=malla(o)
    assert len(v)==ficha[0] and len(f)==ficha[1]
    assert firma(v[f])==lectura['posiciones_locales'],o.name
    assert np.max(abs(np.array(o.location)-lectura['pivote']))<.00001
    m=o.data
    c=m.color_attributes['Color']
    a=np.empty((len(c.data),4),'<f4');c.data.foreach_get('color',a.ravel())
    a=a[f] if c.domain=='POINT'else a.reshape(-1,3,4)
    t=np.array(o.location)+v.astype(float)[f]
    tipos=np.frombuffer(base64.b64decode(ficha[2]),dtype='u1')
    assert len(tipos)==len(f)
    uv=np.empty((len(f),3,2),'<f4');m.uv_layers[0].data.foreach_get('uv',uv.ravel())
    tonos=np.ones((len(f),3,4),'<f4')
    for i,(p,q,r,g,b,peso) in enumerate(ficha[3],1):
        ind=tipos==i
        assert sum(ind)>0
        k=np.hypot(p,q);s=k*1e-5
        x,y,z=t[ind].transpose(2,0,1)
        uv[ind,:,0]=(x*q-y*p)/k/2.926
        uv[ind,:,1]=-((x*p+y*q)/k+s*z)/np.hypot(1,s)/2.696
        col=np.clip((np.array([r,g,b])/255)**2.2,.055,.73)
        alpha=peso/1000
        ind=(tipos&127)==i
        tonos[ind,:,:3]=a[ind,:,:3]*(1-alpha)+col*alpha
    return tipos,uv,tonos
