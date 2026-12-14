"""Reflejos locales aproximados. No usa fotos ni añade geometría al pueblo.
Ejecutar tras el catálogo y el horneado de oclusión
    blender -t 2 -b --factory-startup --python-exit-code 1 --python Arte/Luz/reflejos.py
"""
from pathlib import Path
import math, json,base64,hashlib,time,struct,re,zlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
repo=root.parents[1]
def leer(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
t0=time.monotonic()
frentes={};origenes={};caras=[];puntos=[];valores=[]
tot=0
ang=48;alt=26;ncol=32
def sumar(p,t,luz):
 global tot
 assert np.isfinite(p).all()
 puntos.append(p);caras.append(t+tot);valores.append(luz)
 tot+=len(p)
def procesar(f):
 raw=f.read_bytes();origenes[f.name]=hashlib.sha256(raw).hexdigest()
 n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n])
 data=memoryview(raw)[28+n:]
 def access(k):
  e=g['accessors'][k];b=g['bufferViews'][e['bufferView']]
  count=e['count'];channels={'VEC3':3,'VEC4':4,'SCALAR':1}[e['type']]
  dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[e['componentType']]
  assert 'byteStride' not in b
  return np.frombuffer(data,dtype=dtype,offset=b.get('byteOffset',0)+e.get('byteOffset',0),count=count*channels).reshape(count,channels)
 for node in g['nodes']:
  if 'mesh' not in node:continue
  assert not any(key in node for key in ('rotation','scale','matrix'))
  for mesh in g['meshes'][node['mesh']]['primitives']:
   m=mesh['attributes']
   pos=access(m['POSITION'])+np.array(node.get('translation',[0,0,0]),np.float32)
   norm=access(m['NORMAL'])
   tri=access(mesh['indices']).reshape(-1,3).astype(np.int32)
   name=g['materials'][mesh['material']]['name']
   if name.startswith('Cristal · '):
    assert name not in frentes
    frentes[name]=(pos,norm,tri)
   rgb=access(m['COLOR_0'])[:,:3].astype(float)
   luz=rgb[tri[:,0]]@np.array([.213,.715,.072])
   luz=np.clip(luz,0,1)
   if name in occlusion:
    k=np.frombuffer(base64.b64decode(occlusion[name]),np.uint8)
    assert len(k)==len(pos)
    luz*=.29+.71*k[tri].mean(axis=1)/255
   sumar(pos,tri,luz)
occlusion=leer(root/'Oclusion.json')
from sys import path as dirs
dirs.insert(0,str(root))
from vigentes import mallas
for f in mallas():procesar(f)
procesar(root.parent/'Geometria/Techos/Casco_2025.glb')
# Partes que conservan las caras verticales originales, siguiendo catalogo.mjs.
lotes=repo/'PrototipoWeb/lotes.js'
reemplazadas=set(leer(root.parent/'Geometria/Techos/partes.json'))
reemplazadas.update([540,551,817,819,591,394,395,396,821,834,586])
for c in re.findall(r'partes:(\[[0-9,]*\])',lotes.read_text()):reemplazadas.update(json.loads(c))
vol=repo/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
elev=root.parent/'Geometria/volumenes.json'
for i,((_,rings),(z,h)) in enumerate(zip(leer(vol),leer(elev))):
 if i in reemplazadas:continue
 for ring in rings:
  a=[];t=[]
  for j,(x,y) in enumerate(ring):
   b=2*j;u=(b+2)%(2*len(ring));a.extend([[x,z,-y],[x,h,-y]])
   t.extend([[b,u,u+1],[b,u+1,b+1]])
  sumar(np.array(a),np.array(t),np.full(len(t),.51))
suelo=root.parent/'Nube/suelo2025.json'
origenes.update({p.name:sha(p)for p in (lotes,vol,elev,suelo,root/'Oclusion.json')})
# La malla de 50 cm se usa solo para determinar si el reflejo termina en el suelo.
v=np.array(leer(suelo));Y,X=np.mgrid[0:611,0:611]
b=np.arange(v.size).reshape(611,611)[:-1,:-1].ravel()
tri=np.vstack([np.column_stack([b,b+611,b+1]),np.column_stack([b+1,b+611,b+612])])
sumar(np.column_stack([X.ravel()*.5-152.5,v.ravel(),Y.ravel()*.5-152.5]),tri,np.full(len(tri),.24))
lum=np.sqrt(np.concatenate(valores))
tree=BVHTree.FromPolygons(np.vstack(puntos).tolist(),np.vstack(caras).tolist(),all_triangles=True)
print('BVH',len(lum),'triángulos',round(time.monotonic()-t0,1),flush=True)
def grupos(p,t):
 # Caras conectadas por vértice, sin reunir el canto y la parte plana de la hoja de cristal.
 parent=list(range(len(p)))
 def buscar(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b,c in t:
  parent[buscar(a)]=buscar(b);parent[buscar(b)]=buscar(c)
 d={}
 for i in range(len(p)):d.setdefault(buscar(i),[]).append(i)
 return d.values()
sondas=[];porVidrio={};observaciones={}
for nombre,(pos,norm,tri) in frentes.items():
 elegidas=[];referencia=np.zeros(len(pos),dtype='<u2')
 for grupo in grupos(pos,tri):
  p=pos[grupo]
  if len(p)<3:continue
  vert=norm[grupo].mean(axis=0)
  if abs(vert[1])>.13 or np.linalg.norm(vert)<.8:continue
  anchura=math.hypot(*(p.max(axis=0)-p.min(axis=0))[[0,2]])
  if anchura<.12 or np.ptp(p[:,1])<.15:continue
  frente=Vector((float(vert[0]),0,float(vert[2]))).normalized()
  lado=Vector((frente.z,0,-frente.x))
  centro=Vector(p.mean(axis=0).tolist())
  origen=centro+frente*.065
  claros=sum(tree.ray_cast(origen+lado*x,frente,.93)[0] is None for x in (-.11,0,.11))
  if not claros:continue
  k=next((k for k in elegidas if (sondas[k-1][0]-origen).length<1.88 and sondas[k-1][1].dot(frente)>.993),None)
  if k is None:
   sondas.append((origen,frente,lado,nombre))
   k=len(sondas);elegidas.append(k)
  referencia[grupo]=k
 porVidrio[nombre]=base64.b64encode(referencia.tobytes()).decode()
 observaciones[nombre]={'sondas':len(elegidas),'vertices':len(pos),'asignados':int((referencia>0).sum())}
print('Proyecciones',len(sondas),round(time.monotonic()-t0,1),flush=True)
nfil=math.ceil((len(sondas)+1)/ncol)
assert nfil*alt<4096 and ncol*ang<4096
tex=np.zeros((nfil*alt,ncol*ang,2),np.uint8)
angulos=[(i,j,math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b))for i,a in enumerate(np.linspace(-math.pi*.498,math.pi*.498,ang))for j,b in enumerate(np.linspace(-math.pi*.487,math.pi*.487,alt))]
alcance=102
meta=[];aciertos=0
for k,(o,f,x,nombre) in enumerate(sondas,1):
 a=k%ncol*ang;b=k//ncol*alt
 meta.append([round(y,4)for y in (*o,f.x,f.z)])
 for i,j,ix,iy,iz in angulos:
  dir=x*ix+f*iz;dir.y=iy
  punto,n,id,dist=tree.ray_cast(o,dir,alcance)
  if punto is None:continue
  # El tono no contiene iluminación directa, se regula en el material según la hora.
  valor=lum[id]*(.82+.18*abs(n.y))
  tex[b+j,a+i,0]=round(min(1,valor)*31)*8
  tex[b+j,a+i,1]=round(math.log1p(dist)*26)*2+2
  aciertos+=1
out=root/'Vidrios.json'
raw=tex.tobytes()
out.write_text(json.dumps({'w':ang,'h':alt,'filas':nfil,'columnas':ncol,'origenes':meta,'indices':porVidrio,'textura':base64.b64encode(zlib.compress(raw,9)).decode()},separators=(',',':'),ensure_ascii=False))
report={'sha256':sha(out),'origenes_sha256':origenes,'materiales':observaciones,'sondas':len(sondas),'malla':[ang,alt],'extension_m':alcance,'triangulos':len(lum),'rayos':len(angulos)*len(sondas),'aciertos':aciertos,'texeles_rg8':len(raw)//2,'uso':'Solo reflexión aproximada de arquitectura, luminancia de COLOR_0 y profundidad. Sin fotografías, sin actores, sin vegetación y sin caras interiores. Cámara y colisión intactas.'}
(root/'control_vidrios.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(report['sha256'],out.stat().st_size,aciertos,'incidencias',round(time.monotonic()-t0,1),flush=True)
