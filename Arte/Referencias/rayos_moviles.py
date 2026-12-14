"""Visibilidad en las cámaras Blender de las dos plazas, por rayos en triángulos del estudio.
Usar Blender con Estudio_Sepulveda.blend. No se guarda ningún cambio en esa escena.
"""
from pathlib import Path
import bpy,numpy as np,sys,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
raiz=Path(__file__).parent.resolve()
sys.path.insert(0,str(raiz))
from render_moviles import s,agregar,leer
agregar()
datos=leer(raiz/'mobiliario_moviles.json')
grupos=[];ids=[]
for fila in datos:
    grupos.append(np.mean(fila['puntos'],axis=0));ids.append(fila['elemento'])
grupos=np.asarray(grupos)
# Se descarta solo la geometría fuera de la envolvente de las estaciones y los objetos.
class Recinto:
    def __init__(self):self.v=[];self.f=[];self.label=[]
    def poner(self,v,f,etiquetas):
        i=len(self.v)
        self.v.extend(v.tolist());self.f.extend((f+i).tolist())
        if etiquetas is not None:self.label.extend(etiquetas)
    def cerrar(self):
        self.bvh=BVHTree.FromPolygons(self.v,self.f,all_triangles=True)
        self.v=np.array(self.v);self.f=np.array(self.f)
otro=Recinto();equipos=Recinto()
for ob in s.objects:
    if ob.type!='MESH' or ob.hide_render:continue
    M=np.asarray(ob.matrix_world)
    zona=np.c_[np.asarray(ob.bound_box),np.ones(8)]@M.T
    if np.any(np.max(zona[:,:3],axis=0)<[-25,-57,68]) or np.any(np.min(zona[:,:3],axis=0)>[92,93,94]):continue
    mesh=ob.data
    xyz=np.empty((len(mesh.vertices),3),dtype=np.float32);mesh.vertices.foreach_get('co',xyz.ravel())
    v=xyz@M[:3,:3].T+M[:3,3]
    mesh.calc_loop_triangles()
    f=np.empty((len(mesh.loop_triangles),3),dtype=np.int32);mesh.loop_triangles.foreach_get('vertices',f.ravel())
    if 'Moviles_ensayo' in ob.name:
        cerca=v[f].mean(axis=1)[:,:2]
        etiquetas=np.argmin(((cerca[:,None,:]-grupos[None,:,:])**2).sum(axis=2),axis=1)
        equipos.poner(v,f,etiquetas.tolist())
    else:
        mask=np.all(v[f].max(axis=1)>=[-25,-57,68],axis=1)&np.all(v[f].min(axis=1)<=[92,93,94],axis=1)
        if mask.any():
            puntos,ix=np.unique(f[mask].ravel(),return_inverse=True)
            otro.poner(v[puntos],ix.reshape(-1,3),None)
otro.cerrar();equipos.cerrar()
assert len(equipos.f)==leer(raiz/'Moviles_ensayo.json')['malla']['triangulos']
def vistos(nom,cam):
    O=cam.matrix_world.translation;rot=cam.matrix_world.to_quaternion()
    F=rot@Vector((0,0,-1));U=rot@Vector((1,0,0));V=rot@Vector((0,1,0))
    W,H=1440,900
    K=W*cam.data.lens/cam.data.sensor_width
    v=equipos.v-np.asarray(O);up=v@np.asarray(V);rt=v@np.asarray(U);z=v@np.asarray(F)
    X=W*.5+rt*K/z;Y=H*.5-up*K/z
    pix=set()
    # Visitar únicamente los píxeles de los rectángulos que abarcan cada mueble proyectado.
    for i,nom_obj in enumerate(ids):
        mask=np.unique(equipos.f[np.array(equipos.label)==i])
        if max(z[mask])<0:continue
        xa=max(0,int(np.floor(min(X[mask]))));xb=min(W,int(np.ceil(max(X[mask]))))
        ya=max(0,int(np.floor(min(Y[mask]))));yb=min(H,int(np.ceil(max(Y[mask]))))
        if min(z[mask])<=0:xa,xb,ya,yb=0,W,0,H
        pix.update((x,y)for x in range(xa,xb)for y in range(ya,yb))
    contador=np.zeros((len(ids),2),dtype=int)
    for x,y in pix:
        r=(F+U*((x+.5-.5*W)/K)+V*((.5*H-y-.5)/K)).normalized()
        p,n,j,d=equipos.bvh.ray_cast(O,r)
        if j is None:continue
        a=equipos.label[j];contador[a,0]+=1
        if otro.bvh.ray_cast(O,r,d)[2]is None:contador[a,1]+=1
    return dict(posicion=list(O),n_rayos=len(pix),potencial=int(sum(contador[:,0])),visible=int(sum(contador[:,1])),
        objetos={k:dict(potencial=int(a),visible=int(b))for k,(a,b)in zip(ids,contador)if a>0})
nombres=['C%02d'%j for j in [1,2,3,4,5,6,19,20,21,22,17,18,24]]
out={}
for nom in nombres:
    cam=next(c for c in s.objects if c.name.startswith(nom+' ·')and c.type=='CAMERA')
    assert all(abs(q)<1.e-6 for q in [cam.data.shift_x,cam.data.shift_y])
    out[nom]=vistos(nom,cam)
    print(nom,out[nom]['visible'],out[nom]['potencial'])
d=dict(sha256=hashlib.sha256((raiz/'Moviles_ensayo.glb').read_bytes()).hexdigest(),
    metodo='Cámaras a 1440 × 900. Un rayo por centro de píxel. Potencial es el impacto más próximo entre los muebles. Visible exige además que la geometría del estudio deje libre el segmento. Sin dinámicos, ni coches o terrazas móviles. Sin corrección de transparencia.',
    triangulos_contexto=len(otro.f),triangulos_mobiliario=len(equipos.f),camaras=out)
(raiz/'Rayos_moviles.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
