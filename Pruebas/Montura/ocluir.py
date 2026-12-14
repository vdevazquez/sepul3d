"""Luz indirecta local sobre Castaña. No recibe sombras de manos ni riendas en reposo."""
import bpy
import base64, json, math, subprocess, hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
pruebas=Path(__file__).resolve().parent
arte=pruebas.parents[1]/'Arte/Montura'
codigo="""
 import {crearCaballo} from './caballo.mjs'
 const g=crearCaballo(false).objeto.geometry
 const leer=n=>Array.from(g.attributes[n].array)
 process.stdout.write(JSON.stringify({lotes:g.userData.lotes,pos:leer('position'),normal:leer('normal'),tri:Array.from(g.index.array)}))
"""
bruto=subprocess.check_output(['node','--input-type=module','-e',codigo],cwd=arte)
datos=json.loads(bruto)
def filas(campo):
 it=iter(datos[campo])
 return list(zip(it,it,it))
puntos=filas('pos');normales=filas('normal');caras=filas('tri')
lotes=datos['lotes']+[['fin',len(puntos),len(caras)]]
# Aristas de la testera, crin y cabezada se hornean juntas. La cola, el
# tronco y la guarnición tienen distintos recorridos. No se imprime sobre la
# grupa una sombra de la cola que luego se quedaría inmóvil durante el trote.
familias={
 'tronco':([0,1,13]+list(range(15,34)),.137),
 'cabeza':(list(range(2,13))+list(range(34,39)),.068),
 'cola':([14],.053)
}
radios={0:.205,1:.136,5:.046,9:.046,7:.039,11:.039,13:.083,15:.05,17:.05,
        19:.048,21:.048,23:.136,24:.091,25:.117,26:.058,27:.092,28:.058,
        29:.092,30:.065,31:.052,32:.065,33:.052}
n=64
rayos=[]
for i in range(n):
 f=(i+.5)/n;phi=i*math.pi*(3-math.sqrt(5))
 rayos.append((math.sqrt(f)*math.cos(phi),math.sqrt(f)*math.sin(phi),math.sqrt(1-f)))
registro={'blender':bpy.app.version_string,'sha256':hashlib.sha256(bruto).hexdigest(),
 'vertices':len(puntos),'triangulos':len(caras),'muestras':n,'familias':{}}
resultado=bytearray(len(puntos))
for id,(indices,radio) in familias.items():
 elementos=[]
 for i in indices:elementos.extend(caras[lotes[i][2]:lotes[i+1][2]])
 arbol=BVHTree.FromPolygons(puntos,elementos,all_triangles=True,epsilon=0.)
 grupos={}
 for i in indices:
  for j in range(lotes[i][1],lotes[i+1][1]):
   key=(i,tuple(round(x,6)for x in puntos[j]))
   grupos.setdefault(key,[]).append(j)
 intensidades=[]
 for (i,key),lista in grupos.items():
  origen=Vector(puntos[lista[0]])
  eje=sum((Vector(normales[j])for j in lista),Vector((0,0,0)))
  if eje.length<.00001:eje=Vector(normales[lista[0]])
  eje.normalize()
  u=eje.orthogonal().normalized();v=eje.cross(u)
  p=origen+eje*.00125
  r=radios.get(i,radio)
  obstruccion=0
  for x,y,z in rayos:
   distancia=arbol.ray_cast(p,u*x+v*y+eje*z,r)[3]
   if distancia is not None:obstruccion+=(1-distancia/r)**1.39
  valor=round(min(.87,obstruccion/n)*255)
  for j in lista:resultado[j]=valor
  intensidades.append(valor)
 registro['familias'][id]={'lotes':indices,'puntos':len(grupos),'radio_m':radio,'rayos':n*len(grupos),
   'media':sum(intensidades)/(255*len(intensidades)),'maximo':max(intensidades)/255}
 print(id,len(grupos),flush=True)
registro['ajuste_radio_m']=radios
(arte/'Tono.json').write_text(json.dumps({'oclusion':base64.b64encode(resultado).decode()})+'\n')
(pruebas/'Oclusion.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
