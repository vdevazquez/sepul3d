"""Comparar dos soportes sobre el mismo suelo de la parte 0543 en Blender 4.3.
Se abre un archivo de propuesta con el montaje urbano ya ajustado. Se trae
del segundo fichero solo la malla de los ecos e idéntico origen. No se guarda.
"""
import bpy,json,math,sys,os
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
raiz=Path(args[0]);raiz.mkdir(parents=True,exist_ok=True)
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
s.render.resolution_percentage=100
s.render.resolution_x,s.render.resolution_y=896,560
s.render.use_persistent_data=True
s.cycles.samples=int(os.getenv("MUESTRAS",3))
s.render.threads=1
s.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('Control sobre Trigo 5',bpy.data.cameras.new('Cámara de comparación'))
s.collection.objects.link(cam);s.camera=cam
cam.data.sensor_width=36.;cam.data.sensor_fit='HORIZONTAL'
cam.data.clip_start=.05
vistas=[
 ('perfil',[20.51641139499587,-44.20999854591924,78.95645649082223],[19,-43,78.45000091552734],42),
 ('frente',[10.132,-46.112,79.087],[10.025,-40.46,78.365],39),
 ('llegada',[16.12226146,-47.71969177,79.53257765],[9.20,-41.25,77.94],44)]
activos=[o for o in s.objects if 'Residuo de altura' in o.name and 'Oeste' in o.name]
assert len(activos)==1,[o.name for o in s.objects if 'Oeste' in o.name]
original=activos[0]
print('SOLO CAMBIA',original.name,original.location,flush=True)
lotes={'A':original.data}
for i,src in enumerate(args[1:]):
 with bpy.data.libraries.load(str(Path(src).resolve()))as(a,b):
  b.objects=[q for q in a.objects if 'Residuo de altura' in q and 'Oeste' in q]
 o,=b.objects
 assert (o.location-original.location).length<.001
 lotes[chr(i+66)]=o.data
mediciones=[]
for nombre,origen,destino,angulo in vistas:
 cam.location=Vector(origen)
 cam.rotation_euler=(Vector(destino)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=18./(math.tan(math.radians(angulo/2))*1.6)
 for k,modelo in lotes.items():
  if k not in os.getenv('CAPAS','ABCDEFGHI'):continue
  if nombre not in os.getenv('VISTAS','perfil,frente,llegada').split(','):continue
  original.data=modelo
  bpy.context.view_layer.update()
  s.render.filepath=str(raiz/(nombre+'_'+k+'.png'))
  print('Comparar',s.render.filepath,flush=True)
  bpy.ops.render.render(write_still=True)
  mediciones.append(dict(vista=nombre,soporte=k,vert=len(modelo.vertices),fov_vertical_deg=angulo,
   origen=origen,objetivo=destino,modelo=modelo.name))
(raiz/'control.json').write_text(json.dumps(mediciones,ensure_ascii=False,indent=2)+'\n')
