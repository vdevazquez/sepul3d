"""Abre el exportado, comprueba los 11 clips y deja un taller de edición en Blender."""
from pathlib import Path
import math, json, hashlib, bpy
from mathutils import Vector
pruebas=Path(__file__).resolve().parent
arte=pruebas.parents[1]/'Arte/Montura'
glb=arte/'Castana.glb'
control=json.loads((pruebas/'Control_GLB.json').read_text())
assert hashlib.sha256(glb.read_bytes()).hexdigest()==control['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True)
escena=bpy.context.scene
escena.name='Castaña y Elvira'
escena.render.fps=30
escena.render.fps_base=1.
escena.unit_settings.system='METRIC'
escena.unit_settings.scale_length=1.
bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False,import_shading='NORMALS')
arm=next(o for o in escena.objects if o.type=='ARMATURE')
malla=next(o for o in escena.objects if o.type=='MESH' and o.parent==arm)
ad=arm.animation_data
for t in ad.nla_tracks:
 t.mute=True
acciones={k.name.split('_Esqueleto_de_montura')[0]:k for k in bpy.data.actions}
assert len(acciones)==len(control['clips'])
assert len(arm.pose.bones)==control['articulaciones']
assert len(malla.data.vertices)==control['vertices']
assert len(malla.data.polygons)==control['triangulos']
assert len(malla.data.color_attributes)==1 and len(malla.data.uv_layers)==2
registro={'origen':glb.name,'sha256':control['sha256'],'blender':bpy.app.version_string,
 'huesos':len(arm.pose.bones),'vertices':len(malla.data.vertices),'caras':len(malla.data.polygons),
 'uv':len(malla.data.uv_layers),'color':[k.name for k in malla.data.color_attributes],
 'controles':[]}
def diferencia(caja):
 t=caja['t']
 f=t*30
 escena.frame_set(math.floor(f),subframe=f%1)
 real=malla.evaluated_get(bpy.context.evaluated_depsgraph_get())
 posiciones=[real.matrix_world@v.co for v in real.data.vertices]
 # Invertir el cambio de base de glTF (+Y arriba) a Blender (+Z arriba).
 minimo=[min(p.x for p in posiciones),min(p.z for p in posiciones),-max(p.y for p in posiciones)]
 maximo=[max(p.x for p in posiciones),max(p.z for p in posiciones),-min(p.y for p in posiciones)]
 err=max(abs(a-b)for a,b in zip(minimo+maximo,caja['min']+caja['max']))
 return {'t':t,'error_m':err}
for clip in control['clips']:
 k=acciones[clip['nombre']]
 k.name=clip['nombre']
 k.use_fake_user=True
 ad.action=k
 duracion=(k.frame_range[1]-k.frame_range[0])/30
 assert abs(duracion-clip['duracion'])<.0005
 assert len(clip['cajas'])==5
 # Los canales constantes que no aparecen en una acción deben recobrar la
 # pose de enlace. Blender conserva los valores de la acción anterior.
 ad.action=None
 for p in arm.pose.bones:
  p.matrix_basis.identity()
 ad.action=k
 cajas=[diferencia(caja)for caja in clip['cajas']]
 registro['controles'].append({'accion':k.name,'curvas':len(k.fcurves),'duracion':duracion,'cajas':cajas})
 print(k.name,max(q['error_m'] for q in cajas),flush=True)
errores=[q['error_m'] for r in registro['controles'] for q in r['cajas']]
registro['maximo_m']=max(errores)
(pruebas/'Blender.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
assert max(errores)<.001,'Diferencia entre Blender y Three.js'
# Cámara y focos del taller. El movimiento de la calle corresponde al motor.
ad.action=None
for p in arm.pose.bones:p.matrix_basis.identity()
ad.action=acciones['Subir']
escena.frame_start=0;escena.frame_end=126
escena.frame_set(82)
for n,f in [('Al costado',0),('Recoger',28),('Peso en estribo',50),('Pasar la grupa',88),('En la silla',110)]:
 escena.timeline_markers.new(n,frame=f)
arm.data.display_type='STICK';arm.show_in_front=False
arm.name='Montura'
malla.name='Castaña y Elvira'
malla.data.name='Montura · 33 482 triángulos'
malla.data.uv_layers[0].name='Proyección métrica'
malla.data.uv_layers[1].name='Piel y oficio'
def orientar(o,p):
 o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
coleccion=bpy.data.collections.new('Luz de taller')
escena.collection.children.link(coleccion)
def incorporar(nombre,datos,p):
 o=bpy.data.objects.new(nombre,datos)
 coleccion.objects.link(o)
 o.location=p
 orientar(o,(0,.07,1.14))
 return o
cam=incorporar('Perfil',bpy.data.cameras.new('Perfil'),(-5.41,.84,1.72))
cam.data.lens=52
escena.camera=cam
for n,p,e,color,tam in [('Ventana',(-3,4,5),610,(1,.82,.67),3.7),('Reflejo',(-2,-3,2),105,(.68,.78,1),2.3),('Contraluz',(3,-1,3),446,(1,.91,.72),2.4)]:
 d=bpy.data.lights.new(n,'AREA')
 d.energy=e;d.color=color;d.shape='DISK';d.size=tam
 incorporar(n,d,p)
escena.render.resolution_x=1440;escena.render.resolution_y=900;escena.render.resolution_percentage=100
escena.world=bpy.data.worlds.new('Fondo neutro')
escena.world.color=(.167,.182,.193)
escena.render.engine='CYCLES';escena.cycles.samples=48
texto=bpy.data.texts.new('LEEME')
texto.write('SEPÚLVEDA · EL PESO DEL AGUA\n\n')
texto.write('Muestra de montura para capítulos posteriores. Animaciones en el sitio. El avance y las anclas están en Poses.json.\n')
texto.write('La acción Subir está activa. El resto de acciones se conserva por nombre. Usa el editor de acciones de Montura para cambiar de secuencia.\n')
texto.write('La vista empieza en el fotograma 82. Las marcas corresponden a Subir. La unidad de escena es el metro.\n')
texto.write('La malla tiene color de vértice, un mapa métrico y una segunda capa UV de oficios. Se conservan 84 articulaciones y dos ramas bajo una misma raíz.\n')
texto.write('En Acudir la referencia es Castaña. Activa el avance separado para inmovilizar a Elvira en el espacio de juego.\n')
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  espacio=area.spaces.active
  espacio.region_3d.view_perspective='CAMERA'
  espacio.overlay.show_overlays=False
  espacio.shading.type='SOLID';espacio.shading.color_type='VERTEX'
  espacio.shading.light='STUDIO'
  espacio.shading.show_cavity=True;espacio.shading.cavity_type='WORLD'
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(arte/'Taller_Castana.blend'),compress=True,check_existing=False)
