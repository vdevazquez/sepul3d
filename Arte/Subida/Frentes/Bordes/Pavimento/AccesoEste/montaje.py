"""Reabre una copia en memoria del estudio de levante y sustituye solo la rasante de diagnóstico."""
import bpy,bmesh,numpy as np,json
from pathlib import Path
from hashlib import sha256
R=Path(__file__).resolve().parent
def leer(p):return json.loads((R/p).read_bytes())
def huella(p):return sha256((R/p).read_bytes()).hexdigest()
origen='../OpticaPuertas/Levante_seis.blend'
a=huella(origen)
bpy.ops.wm.open_mainfile(filepath=str((R/origen).resolve()),load_ui=False)
scene=bpy.context.scene
terreno=next(o for o in scene.objects if o.name.startswith('Terreno 2025'))
ob=next(o for o in scene.objects if o.name.startswith('Seis frentes de estudio'))
suelos=[leer(f)for f in ('Rasante_estudio.json','Encaje_estudio.json')]
celdas={tuple(ij)for o in suelos for ij in o['celdas']}
assert len(celdas)==sum(len(o['celdas'])for o in suelos)
P=np.array([terreno.matrix_world@v.co for v in terreno.data.vertices],float)
filas=np.array([list(f.vertices)for f in terreno.data.polygons])
px=P[filas].mean(axis=1)
quitar=np.array([(int(2*(152.5-y)),int(2*(152.5+x)))in celdas for x,y,z in px])
assert quitar.sum()==2*len(celdas)
V=[p for p in P];T=filas[~quitar].tolist();indice={tuple(p[:2]):i for i,p in enumerate(P)}
for parche in suelos:
    remap=[]
    for v in parche['vertices']:
        k=tuple(v[:2])
        if k not in indice:
            indice[k]=len(V);V.append(v)
        else:V[indice[k]]=v
        remap.append(indice[k])
    for i,j,k,_ in parche['triangulos']:T.append([remap[i],remap[j],remap[k]])
c=bpy.data.collections.new('05 · Rasante acotada · dos retales de prueba')
scene.collection.children.link(c)
m=bpy.data.meshes.new('Cuadrícula 2025 · encuentro de levante')
m.from_pydata((np.asarray(V)-np.array(terreno.location)).tolist(),[],T)
m.update();assert not m.validate()
bm=bmesh.new();bm.from_mesh(m)
assert all(f.normal.z>0 for f in bm.faces)
borde=[e for e in bm.edges if e.is_boundary]
assert all(e.is_manifold or e.is_boundary for e in bm.edges)
assert len(borde)==2*(164+124)
bm.free()
m.materials.append(terreno.data.materials[0])
new=bpy.data.objects.new('Explanada 2025 · rasante y encuentro de primera huella',m);new.location=terreno.location;c.objects.link(new)
new['función']='Celdas compartidas del juego y dos hipótesis. Sin activación en la partida.'
new['retales']=' '.join(huella(t)for t in ('Rasante_estudio.json','Encaje_estudio.json'))
for co in terreno.users_collection:co.hide_render=co.hide_viewport=True
bpy.ops.object.select_all(action='DESELECT')
mesh=ob.data
assert len(mesh.vertices)==40 and len(mesh.uv_layers)==1
colors=[list(m.diffuse_color)for m in mesh.materials]
capa=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
for f in mesh.polygons:
    for k in f.loop_indices:capa.data[k].color=colors[f.material_index]
mesh.color_attributes.active_color=capa
for j,m in enumerate(mesh.materials):
    m.name='Piedra · Levante 0396 · prueba '+str(j)
    m.diffuse_color=(1,1,1,1)
    nd=m.node_tree.nodes
    nodo=nd.new('ShaderNodeVertexColor');nodo.layer_name=capa.name
    m.node_tree.links.new(nodo.outputs['Color'],nd.get('Principled BSDF').inputs['Base Color'])
ob.select_set(True);bpy.context.view_layer.objects.active=ob
ob['crédito']=leer('../OpticaPuertas/Geometria.json')['creditos']
scene['fuente_blend']=a;scene['advertencia']='Lectura de seis tabicas observables. Los planos azules son cierres de ensayo. La galería sigue fuera de la marcha.'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Apoyo_levante.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(R/'Apoyo_levante.glb'),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='ACTIVE',export_normals=True,export_texcoords=True,export_copyright=ob['crédito']+' · Medidas adaptadas CC BY-SA 4.0, ver ../OpticaPuertas/LICENCIAS.md.')
assert huella(origen)==a
b=(R/'Apoyo_levante.glb').read_bytes();g=json.loads(b[20:20+int.from_bytes(b[12:16],'little')])
assert len(g['meshes'])==1
prims=g['meshes'][0]['primitives']
assert all(set(['POSITION','TEXCOORD_0','COLOR_0','NORMAL']).issubset(k['attributes']) for k in prims)
tratado=dict(original=a,fuentes={f:huella(f)for f in ('Rasante_estudio.json','Encaje_estudio.json','Prismas_estudio.json','Reserva_estudio.json','Apoyo_levante.blend','Apoyo_levante.glb')},terreno=dict(antes=len(filas),despues=len(T),celdas=len(celdas),perimetro=len(borde)),blender=bpy.app.version_string,vertices=len(mesh.vertices),triangulos=sum(g['accessors'][k['indices']]['count']//3 for k in prims),primitivas=len(prims))
(R/'Montaje.json').write_text(json.dumps(tratado,indent=1,ensure_ascii=False)+'\n')
print(tratado)
