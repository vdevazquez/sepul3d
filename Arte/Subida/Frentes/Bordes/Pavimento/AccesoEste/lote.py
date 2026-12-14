"""Activa el cuerpo exterior sin tocar la verja ni prolongar la escalera."""
from pathlib import Path
from hashlib import sha256
import json,bpy,bmesh,numpy as np
from mathutils.kdtree import KDTree
import sys
R=Path(__file__).resolve().parent
D=R.parents[3]if '--activar'in sys.argv else R
name='Levante_ensayo'if '--activar'in sys.argv else 'Levante_estudio'
F=D/name
def leer(f):return json.loads(Path(f).read_bytes())
def firma(f):return sha256(Path(f).read_bytes()).hexdigest()
def color(h,a=1.):return tuple(a*(int(h[i:i+2],16)/255.)**2.2 for i in (0,2,4))+(1.,)
def escribir(path,obj):Path(path).write_text(json.dumps(obj,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
ref=R/'Apoyo_levante.blend'
control=leer(R/'Montaje.json')
assert all(firma(R/f)==h for f,h in control['fuentes'].items())
bpy.ops.wm.open_mainfile(filepath=str(ref),load_ui=False)
s=bpy.context.scene
ob=next(o for o in s.objects if o.name.startswith('Seis frentes de estudio'))
m=ob.data
assert len(m.vertices)==40 and len(m.uv_layers)==1
cs=list(ob.users_collection)
assert len(cs)==1
cs[0].name='04 · Levante · seis frentes de piedra'
m.name=ob.name=name+' · Piedra'
if 'solo_estudio'in ob:del ob['solo_estudio']
ob['origen_E_N_Z']='437250, 4572050, 900 m · EPSG:25830'
ob['estado']='Seis tabicas visibles y cierres de estudio. No prolongar el último apoyo. Fragmento exterior no transitable.'
ob['referencia']='OpticaPuertas/Geometria.json, AccesoEste/Control_levante.json y Vistas_ambos.json'
s.name='El Salvador · acceso oriental · ensayo de rasante'
s['advertencia']='La geometría de sombra y los apoyos posteriores son provisionales. El estudio azul se conserva por separado. La galería queda cerrada.'
for attr in list(m.color_attributes):m.color_attributes.remove(attr)
att=m.color_attributes.new(name='Cal',type='FLOAT_COLOR',domain='CORNER')
faces={0:[],1:[],2:[]}
for p in m.polygons:
    id=p.material_index
    faces[id].append(p.index)
    # Paleta del modelo de El Salvador, solo piedra. Frente en tono del paramento,
    # coronación algo más clara y retorno del tono de la costra del arranque.
    hexa=['ac957a','b99c82','887c6c'][id]
    c=color(hexa)
    for j in p.loop_indices:att.data[j].color=c
m.color_attributes.active_color=att
ob['indices_de_caras']=json.dumps(faces)
m.materials.clear()
mat=bpy.data.materials.new('Piedra · '+name);mat.use_nodes=True;mat.diffuse_color=color('ac957a')
bs=mat.node_tree.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.9;bs.inputs['Metallic'].default_value=0.
vc=mat.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Cal'
mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
m.materials.append(mat)
for p in m.polygons:p.material_index=0
m.update()
bm=bmesh.new();bm.from_mesh(m)
assert all(k.is_manifold for k in bm.edges) and bm.calc_volume(signed=True)>0.
bm.free()
bpy.ops.object.select_all(action='DESELECT')
ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(F.with_suffix('.blend')),compress=True)
creditos='Adaptación de medidas de Rowanwindwhistler 2012, Wamba Wambez 2010 y Borjaanimal 2017, Commons, CC BY-SA 4.0. DGC Edificios 40227. LiDAR-PNOA-cob3 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Ver Arte/Subida/Frentes/Bordes/Pavimento/OpticaPuertas/LICENCIAS.md.'
stage=R/'Piedra_levante.glb'
bpy.ops.export_scene.gltf(filepath=str(stage),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='ACTIVE',export_normals=True,export_texcoords=True,export_copyright=creditos)
b=stage.read_bytes();doc=json.loads(b[20:20+int.from_bytes(b[12:16],'little')])
assert len(doc['nodes'])==len(doc['meshes'])==len(doc['materials'])==1
prim=doc['meshes'][0]['primitives'];assert len(prim)==1
P=prim[0]
assert {'POSITION','NORMAL','TEXCOORD_0','COLOR_0'}<=P['attributes'].keys()
nv=doc['accessors'][P['attributes']['POSITION']]['count']
nt=doc['accessors'][P['indices']]['count']//3
assert nt==76
tree=KDTree(len(m.vertices))
for i,v in enumerate(m.vertices):tree.insert(ob.matrix_world@v.co,i)
tree.balance()
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.import_scene.gltf(filepath=str(stage))
[obj]=bpy.context.selected_objects
assert len(obj.data.uv_layers)==1 and len(obj.data.color_attributes)==1
desv=max(tree.find(obj.matrix_world@v.co)[2] for v in obj.data.vertices)
assert desv<.00005
rgb=np.array([d.color[:3]for d in obj.data.color_attributes[0].data])
assert np.all(rgb[:,0]>=rgb[:,1])and np.all(rgb[:,1]>=rgb[:,2])
rel='Frentes/Bordes/Pavimento/'
registro=dict(proyecto='SEPÚLVEDA · El Salvador · seis frentes del acceso oriental',
  sustituye_visual=[],sobre_parte=[394,396],mobiliario=rel+'AccesoEste/Prismas_estudio.json',
  reserva_guardado=rel+'AccesoEste/Reserva_estudio.json',escala_m=1.,altura_camara_m=1.65,
  geometria=rel+'OpticaPuertas/Geometria.json',control=rel+'AccesoEste/Control_levante.json',
  superficies=[rel+'AccesoEste/'+p for p in ['Rasante_estudio.json','Encaje_estudio.json']],
  limites='Seis tabicas observables. Profundidades, laterales, piedra y color provisionales. Se conserva el cierre del pórtico. Última sombra a 23,1 cm del muro. No se prolonga el apoyo hasta la reja.',
  credito=creditos,sha256_glb=firma(stage),version_blender=bpy.app.version_string,
  malla=dict(vertices=nv,vertices_blender=len(m.vertices),triangulos=nt,primitivas=1,bytes=len(b)),
  desviacion_reimportada_m=desv,estudio_azul=rel+'AccesoEste/Apoyo_levante.blend')
escribir(F.with_suffix('.json'),registro)
stage.replace(F.with_suffix('.glb'))
print(F,registro['sha256_glb'],registro['malla'],desv)
