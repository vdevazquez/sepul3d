"""Generador autónomo de la edición H06. La galería conserva su interior esquemático.
No sobreescribe los modelos de referencia ni la primera prueba de las puertas."""
from pathlib import Path
import bpy,bmesh,os,sys,hashlib,json,struct
from mathutils.kdtree import KDTree
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parent
ART=R.parents[1];REF=ART/'Referencias'
def cargar(f):return json.loads(f.read_bytes())
def escribir(f,d):f.write_text(json.dumps(d,indent=1,ensure_ascii=False)+'\n')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
v=R/'Poniente_conjunto.blend';a=cargar(R/'Conjunto_poniente.json')
assert a['copia']==sha(v)
fuente=REF/'Salvador_ensayo.glb';d=cargar(fuente.with_suffix('.json'))
assert sha(fuente)=='59187d3a4c4b2b86ecc898c200239bd4c0508b2b70f95e7dceff0efc220e8956'
p=REF/d['mobiliario']
assert sha(p)=='18abe33cf214ec88d5b3a66b99fd95a38872d0eb67fa3a74a4ec73469540c79a'
bpy.ops.wm.open_mainfile(filepath=str(v),load_ui=False)
s=bpy.context.scene
nombres=['Templo de referencia · '+i for i in ['Piedra','Metal','Madera','Teja']]+[
 'C · Fábrica junto al vano de poniente','A Poniente · lectura del hierro · Metal']
lote=[bpy.data.objects[k]for k in nombres]
grupos={g.name[:2]:g for g in s.collection.children}
nota=cargar(R/'Cierre_poniente.json')['creditos']
def vertices(o):return [o.matrix_world@v.co for v in o.data.vertices]
def medir(o):
    m=o.data;m.calc_loop_triangles()
    return dict(vertices=len(m.vertices),triangulos=len(m.loop_triangles),canal_uv=len(m.uv_layers),
       color=len(m.color_attributes),area_minima=min(f.area for f in m.loop_triangles))
ref={o.name:dict(vertices=vertices(o),datos=medir(o)) for o in lote}
# La losa del estudio y las marcas de lectura inferiores quedan en el archivo de contraste.
for obj in list(s.objects):
    if obj.type in ('LIGHT','CAMERA')or obj.name in nombres:continue
    bpy.data.objects.remove(obj,do_unlink=True)
for g in list(s.collection.children):
    if not len(g.objects) and not len(g.children):bpy.data.collections.remove(g)
for t in list(bpy.data.texts):bpy.data.texts.remove(t)
s.name='El Salvador · poniente y galería · H06'
s['solo_estudio']=False;s['seleccion']='C · reposición del paramento y de la verja, sin las tres franjas bajas de lectura dudosa'
s['creditos']=nota;s['base']=sha(fuente);s['contraste']=sha(v)
for ob in lote:
    ob.hide_viewport=False;ob.hide_render=False
    for g in ob.users_collection:g.hide_viewport=g.hide_render=False
    ob['uso']='H06 · recurso visual. La colisión sigue la planta original y la reserva del pilar.'
s.cycles.use_denoising=False
s.camera=next(t for t in s.objects if t.type=='CAMERA'and str(t.get('id'))=='17')
s.render.resolution_y=720;s.render.resolution_x=960
s.camera.data.name='Óptica 17 · portada en diagonal'
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
for ob in lote:ob.select_set(True)
bpy.context.view_layer.objects.active=lote[0]
assert {o.name for o in bpy.context.selected_objects}==set(nombres)
g=R/'Salvador_H06.glb';b=g.with_suffix('.blend')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(b),compress=True,check_existing=False)
bpy.ops.export_scene.gltf(filepath=str(g),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,
       export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='ACTIVE',export_normals=True,export_texcoords=True,
       export_copyright=nota)
def inspeccionar(f):
    data=f.read_bytes()
    magic,version,largo,n,code=struct.unpack('<4sIII4s',data[:20]);assert magic==b'glTF'and version==2 and largo==len(data)and code==b'JSON'
    js=json.loads(data[20:20+n]);ps=[p for m in js['meshes']for p in m['primitives']]
    assert len(ps)==6
    for z in ps:
        assert {'POSITION','NORMAL','COLOR_0','TEXCOORD_0'}<=set(z['attributes'])
        assert z.get('mode',4)==4
    return dict(bytes=largo,primitivas=len(ps),triangulos=sum(js['accessors'][p['indices']]['count']//3 for p in ps),
        vertices=sum(js['accessors'][p['attributes']['POSITION']]['count']for p in ps))
d0=d.pop('malla');d['malla']=inspeccionar(g)
d['referencia']+=' · Poniente H06. '+nota
d['mobiliario']='../../Referencias/'+p.name
assert sha(R/d['mobiliario'])==sha(p)
d['limites']='Restitución parcial de poniente. La verja y su cabeza horizontal se basan en dos fotografías y el control de profundidad del muro en el vuelo de 2025. Permanecen sin medir la cara interior, el apoyo exacto, los anclajes y el estado actual de los herrajes. La escalera de levante y sus reservas se cargan como recurso independiente.'
d['sha256']=sha(g)
escribir(g.with_suffix('.json'),d)
def maxdist(A,B):
    t=KDTree(len(B))
    for i,y in enumerate(B):t.insert(y,i)
    t.balance()
    return max(t.find(v)[2]for v in A)
def control():
    x={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
    assert set(x)==set(nombres),list(x)
    out={}
    for k,o in x.items():
        u=ref[k]['vertices'];w=vertices(o);m=medir(o);anterior=ref[k]['datos']
        err=max(maxdist(u,w),maxdist(w,u))
        assert err<=.000025 and m['canal_uv']==m['color']==1 and m['triangulos']==anterior['triangulos']and m['area_minima']>0
        out[k]=dict(malla=m,error_maximo_m=err)
    return out
bpy.ops.wm.open_mainfile(filepath=str(b),load_ui=False)
final=control()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(g),merge_vertices=False)
bpy.context.view_layer.update()
prueba=control()
assert sum(x['malla']['triangulos']for x in prueba.values())==d['malla']['triangulos']
escribir(R/'Entrega_H06.json',dict(nombre='Salvador_H06',sha256=sha(g),sha256_blend=sha(b),sha256_original=sha(fuente),
    sha256_ensayo=sha(v),sha256_pilar=sha(p),version=bpy.app.version_string,antes=d0,ahora=d['malla'],lectura=final,reimportacion=prueba,
    nota='Excluye el metal anterior, los testigos de las señales inferiores, la losa de comparación y el suelo recortado. Galería sin acceso. La piedra de levante se carga fuera de este GLB.'))
print('H06',sha(g),d['malla'])
