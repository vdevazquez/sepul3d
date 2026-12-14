"""Visibilidad difusa local por vértice, sin sol incrustado. Requiere Blender con NumPy.
blender -b --factory-startup --python-exit-code 1 --python Arte/Luz/ocluir.py
Base glTF de arquitectura inalterada. Vuelve a lanzar tras cada nueva exportación.
"""
from pathlib import Path
import json,struct,hashlib,time,math,base64,os,sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
cache=root/'Oclusion.json';manifest=root/'medidas.json'
d=json.loads(cache.read_text()) if cache.exists() else {}
m=json.loads(manifest.read_text()) if manifest.exists() else {}
rays=24
base=[]
for k in range(rays):
 a=2.39996323*k;u=(k+.5)/rays
 base.append((math.sqrt(u)*math.cos(a),math.sqrt(u)*math.sin(a),math.sqrt(1-u)))
def procesar(f):
 inicio=time.monotonic();raw=f.read_bytes();sha=hashlib.sha256(raw).hexdigest()
 if m.get(f.stem,{}).get('sha256')==sha and m[f.stem]['rayos']==rays and all(key in d for key in m[f.stem]['canales']):return
 n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n])
 data=memoryview(raw)[28+n:]
 def access(k):
  e=g['accessors'][k];b=g['bufferViews'][e['bufferView']]
  count=e['count'];channels={'VEC3':3,'SCALAR':1}[e['type']]
  dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[e['componentType']]
  assert 'byteStride' not in b
  return np.frombuffer(data,dtype=dtype,offset=b.get('byteOffset',0)+e.get('byteOffset',0),count=count*channels).reshape(count,channels)
 part={};positions=[];faces=[];k=0
 for node in g['nodes']:
  if 'mesh' not in node:continue
  assert not any(key in node for key in ('rotation','scale','matrix'))
  for mesh in g['meshes'][node['mesh']]['primitives']:
   pos=access(mesh['attributes']['POSITION'])+np.array(node.get('translation',[0,0,0]),np.float32)
   norm=access(mesh['attributes']['NORMAL'])
   tri=access(mesh['indices']).reshape(-1,3).astype(np.int32)
   name=g['materials'][mesh['material']]['name']
   assert name not in part
   part[name]=(pos,norm,tri)
   positions.append(pos);faces.append(tri+k);k+=len(pos)
 tree=BVHTree.FromPolygons(np.vstack(positions).tolist(),np.vstack(faces).tolist(),all_triangles=True)
 result={'sha256':sha,'vertices':k,'canales':list(part),'rayos':rays,'limite_m':.85,'metodo':'Local al modelo. Hemisferio coseno, giro áureo, sin luz direccional. Aproximación de material.'}
 vals=[]
 for key,(p,n,t) in part.items():
  cent=np.zeros_like(p)
  np.add.at(cent,t.ravel(),np.repeat(p[t].mean(axis=1),3,axis=0))
  cent/=np.maximum(np.bincount(t.ravel(),minlength=len(p))[:,None],1)
  diff=cent-p
  # Desplazar hacia el interior de la cara unos milímetros para reducir autooclusiones.
  start=p+n*.004+diff*np.minimum(.22,.015/np.maximum(np.linalg.norm(diff,axis=1)[:,None],.0001))
  factors=[]
  for origin,normal in zip(start.tolist(),n.tolist()):
   o=Vector(origin);w=Vector(normal).normalized()
   x=w.orthogonal().normalized();y=w.cross(x).normalized()
   occ=0.
   for i,j,z in base:
    _,_,_,distance=tree.ray_cast(o,x*i+y*j+w*z,.85)
    if distance is not None:occ+=max(0.,1-distance/.85)**1.4
   factors.append(round(255*min(1,max(.4,1-.66*occ/rays))))
  d[key]=base64.b64encode(bytes(factors)).decode();vals.extend(factors)
 result['transmision_p10_mediana_p90']=np.round(np.percentile(vals,[10,50,90])/255,4).tolist()
 m[f.stem]=result
 print(f.name,k,result['transmision_p10_mediana_p90'],round(time.monotonic()-inicio,1),flush=True)
from sys import path as dirs
dirs.insert(0,str(root))
from vigentes import mallas
files=mallas()
for path in files:procesar(path)
m={k:v for k,v in m.items() if k in [p.stem for p in files]}
d={k:d[k] for r in m.values() for k in r['canales']}
cache.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True))
manifest.write_text(json.dumps(m,indent=2,ensure_ascii=False,sort_keys=True))
