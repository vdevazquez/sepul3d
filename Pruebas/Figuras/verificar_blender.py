"""Uso con Blender desde la raíz de Sepulveda.
blender -b --factory-startup --python-exit-code 1 --python Pruebas/Figuras/verificar_blender.py
Añadir -- --guardar para guardar una muestra editable local.
"""
from pathlib import Path
import bpy,json,struct,sys,math

D=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Banco de figuras · 1 m'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
registro={}
for n,path in enumerate(sorted((D/'GLB').glob('*.glb'))):
    blob=path.read_bytes()
    assert blob[:4]==b'glTF' and struct.unpack_from('<I',blob,4)[0]==2
    largo=struct.unpack_from('<I',blob,12)[0]
    doc=json.loads(blob[20:20+largo].decode('utf-8'))
    assert len(doc['nodes'])==len(doc['meshes'])==1
    assert bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)=={'FINISHED'}
    objetos=[o for o in bpy.context.selected_objects if o.type=='MESH']
    assert len(objetos)==1
    o=objetos[0];o.name=path.stem
    assert o.location.length<1e-6
    m=o.data
    assert len(m.color_attributes)>=1
    assert len(m.polygons)==doc['accessors'][3]['count']//3
    assert all(math.isfinite(x) for v in m.vertices for x in v.co)
    a=doc['accessors'][0]
    lo,hi=a['min'],a['max']
    esperado=[hi[0]-lo[0],hi[2]-lo[2],hi[1]-lo[1]]
    err=max(abs(p-q) for p,q in zip(o.dimensions,esperado))
    assert err<1e-5,(path,err)
    registro[path.stem]={'triangulos':len(m.polygons),'vertices':len(m.vertices),'atributosColor':[a.name for a in m.color_attributes],
        'dimensionesXYZ_m':[round(x,6) for x in o.dimensions],'errorMaxDimension_m':round(err,9),'pivoteLocalOrigen':True}
    o.location.x=(n%5-2)*4.1;o.location.y=(n//5-2)*3.1
    o['uso']='Figura provisional de ficción para prueba de recursos'
assert len(registro)==25
(D/'importacion_blender.json').write_text(json.dumps({'blender':bpy.app.version_string,'unidades':'metros','datos':registro},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if '--guardar' in sys.argv:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'Muestrario.blend'),compress=True)
print('Verificados',len(registro),'modelos GLB en Blender',bpy.app.version_string)
