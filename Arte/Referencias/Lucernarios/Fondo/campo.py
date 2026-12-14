"""Primer impacto en la escena 03 de una copia de Estudio. Neutral, lote o suelo."""
from pathlib import Path
import sys,math,json,bpy,hashlib,os,ctypes,tempfile,subprocess
import numpy as np
from mathutils import Matrix
base=Path(__file__).resolve().parent
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
t=[];k=[];names={}
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    z=o.data
    q=np.empty(len(z.vertices)*3,np.float32)
    z.vertices.foreach_get('co',q)
    a=np.empty(3*len(z.loop_triangles),np.int32)
    z.loop_triangles.foreach_get('vertices',a)
    m=np.array(o.matrix_world,dtype=np.float64)
    v=q.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    tri=v[a.reshape(-1,3)]
    if not len(tri):continue
    t.append(tri)
    valor=30000
    if o.get('clave'):valor=int(o['clave'][6:])+1
    else:
        if o.name not in names:names[o.name]=len(names)+30000
        valor=names[o.name]
    indice=np.full(len(tri),valor,dtype=np.int32)
    if valor<30000:
        z=tri[:,:,2]
        indice[np.ptp(z,axis=1)<.001]+=10000
    k.append(indice)
t=np.ascontiguousarray(np.concatenate(t),dtype=np.float64)
k=np.ascontiguousarray(np.concatenate(k),dtype=np.int32)
def lectura(comp,d):
    x,y,z,a,e,g=d['pose']
    w,h=d['tamano_px']
    r=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(g,3,'Y')@Matrix.Rotation(e,3,'X')
    cam=np.ascontiguousarray(np.vstack(([x,y,z],np.array(r).T[[0,2,1]])),dtype=np.float64)
    ids=np.empty((h,w),dtype=np.int32)
    inv=np.empty((h,w),dtype=np.float64)
    comp(len(k),t.ctypes.data,k.ctypes.data,w,h,cam.ctypes.data,d['focal_px'],.025,3500.,ids.ctypes.data,inv.ctypes.data)
    return ids,inv
with tempfile.TemporaryDirectory()as tmp:
    so=Path(tmp)/'presencia.so'
    cpp=base.parents[2]/'Geometria/Presencia/proyeccion.cpp'
    subprocess.run(['c++','-std=c++17','-O2','-fPIC','-shared',str(cpp),'-o',str(so)],check=True)
    comp=ctypes.CDLL(str(so)).evaluar
    I=ctypes.c_int;P=ctypes.c_void_p;D=ctypes.c_double
    comp.restype=None;comp.argtypes=[I,P,P,I,I,P,D,D,D,P,P]
    plan=json.loads((base.parent/'Camaras.json').read_text())
    campo={}
    for c,d in plan.items():
        m,inv=lectura(comp,d)
        rows=[]
        if c=='Torre' and os.environ.get('MAPA_TEMPORAL'):
            np.save(Path(os.environ['MAPA_TEMPORAL']),np.where(m<30000,m%10000,0))
        for i in np.unique(m[(m<30000)&(m>0)]%10000):
            u,v=np.where(m%10000==i)
            mask=(m==i)|(m==i+10000)
            y,x=np.where(mask)
            rows.append(dict(parte=int(i)-1,pixeles=int(len(y)),tapas=int(np.count_nonzero(m==i+10000)),
                             rectangulo=[int(x.min()),int(y.min()),int(x.max()),int(y.max())],
                             centro_px=np.round([x.mean(),y.mean()],1).tolist(),
                             profundidad_media_m=round(float(np.mean(1/inv[mask])),2)))
        rows.sort(key=lambda r:-r['pixeles'])
        campo[c]=rows
        print(c,[(r['parte'],r['pixeles'],r['tapas'])for r in rows[:16]])
out=dict(sha256_Estudio=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
         triangulos=len(t),lecturas=campo)
# El censo inicial se conserva si se abre una versión posterior del montaje.
nombre='Campo.json' if out['sha256_Estudio']=='2363ab47518473a517c9f65bfd460532893c38bc9f1f21fcebad5ee3c0d2657a' else 'Campo_reciente.json'
print('Lectura',nombre)
(base/nombre).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
