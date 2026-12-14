"""Primer impacto opaco sobre el conjunto 03 con y sin el ajuste. Sin cambiar la escena de partida."""
from pathlib import Path
import sys,math,json,bpy,hashlib,os,ctypes,tempfile,subprocess
import numpy as np
from mathutils import Matrix
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base)]
sys.dont_write_bytecode=True
from montaje import s,ids,archivados,nuevos,leer
datos=[q for q in leer(base/'Propuestas.json')if q['id']in ids]
def tmesh(o):
    z=o.data
    q=np.empty(len(z.vertices)*3,np.float32)
    z.vertices.foreach_get('co',q)
    a=np.empty(3*len(z.loop_triangles),np.int32)
    z.loop_triangles.foreach_get('vertices',a)
    m=np.asarray(o.matrix_world,dtype=np.float64)
    v=q.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    return v[a.reshape(-1,3)]
def raster(comp,d,t,k):
    x,y,z,a,e,g=d['pose']
    w,h=d['tamano_px']
    r=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(g,3,'Y')@Matrix.Rotation(e,3,'X')
    cam=np.ascontiguousarray(np.vstack(([x,y,z],np.array(r).T[[0,2,1]])),dtype=np.float64)
    o=np.empty((h,w),dtype=np.int32)
    inv=np.empty((h,w),dtype=np.float64)
    comp(len(k),t.ctypes.data,k.ctypes.data,w,h,cam.ctypes.data,d['focal_px'],.025,3500.,o.ctypes.data,inv.ctypes.data)
    return o,inv
def grupo(objs,modo):
    t=[];k=[]
    for o in objs:
        a=tmesh(o)
        if not len(a):continue
        if modo=='lote':
            labels=[]
            n=0
            for q in datos:
                f=2*(len(q['tri'])+len(q['limite']))
                sel=a[n:n+f,:,:2]
                p=np.array(q['puntos'])[:,:2]
                assert len(sel)==f and abs(sel.min(axis=(0,1))-p.min(axis=0)).max()<.0001
                labels.extend([q['id']+(10000 if 'Teja'in o.name else 0)]*f)
                n+=f
            assert n==len(a)
            kk=np.array(labels,dtype=np.int32)
        elif modo=='previo':
            kk=np.full(len(a),int(o['clave'][6:]),dtype=np.int32)
            kk[np.ptp(a[:,:,2],axis=1)<.001]+=10000
        else:kk=np.ones(len(a),dtype=np.int32)
        t.append(a);k.append(kk)
    return np.ascontiguousarray(np.concatenate(t),dtype=np.float64),np.ascontiguousarray(np.concatenate(k),dtype=np.int32)
g=grupo([o for o in s.objects if o.type=='MESH'and not o.hide_render and o not in archivados+nuevos],'comun')
u=grupo(archivados,'previo');v=grupo(nuevos,'lote')
