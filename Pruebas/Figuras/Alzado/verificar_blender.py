"""Verifica pivote local, ejes, color y normales tras importar las dos mallas."""
from pathlib import Path
import bpy,hashlib,json,math,struct
D=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Alzados · escenario local'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
registro={}
for nombre in ['Copas','Vehiculos']:
    path=D/(nombre+'.glb')
    blob=path.read_bytes()
    assert blob[:4]==b'glTF' and struct.unpack_from('<I',blob,4)[0]==2
    largo=struct.unpack_from('<I',blob,12)[0]
    doc=json.loads(blob[20:20+largo].decode('utf-8'))
    assert len(doc['nodes'])==len(doc['meshes'])==1
    assert len(doc['materials'])==1 and doc['materials'][0]['doubleSided']
    assert doc['accessors'][3]['count']<=300000
    def filas(indice):
        a=doc['accessors'][indice]
        b=doc['bufferViews'][a['bufferView']]
        addr=28+largo+b.get('byteOffset',0)
        tipo={5123:'H',5125:'I',5126:'f'}[a['componentType']]
        n={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        return struct.iter_unpack('<'+tipo*n,blob[addr:addr+b['byteLength']])
    desvio=max(abs(math.hypot(*v)-1) for v in filas(1))
    assert desvio<.00001
    assert all(0<=x<=1 for v in filas(2) for x in v)
    assert all(0<=i<doc['accessors'][0]['count'] for (i,) in filas(3))
    assert bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)=={'FINISHED'}
    objetos=[o for o in bpy.context.selected_objects if o.type=='MESH']
    assert len(objetos)==1
    o=objetos[0];m=o.data
    assert o.location.length<1e-6
    assert len(m.color_attributes)>=1
    assert len(m.polygons)==doc['accessors'][3]['count']//3
    assert len(m.vertices)==doc['accessors'][0]['count']
    assert all(math.isfinite(x) for v in m.vertices for x in v.co)
    err=max(max(abs(p-q) for p,q in zip(v.co,(x,-z,y))) for v,(x,y,z) in zip(m.vertices,filas(0)))
    assert err<1e-5,(path,err)
    registro[nombre]={'sha256':hashlib.sha256(blob).hexdigest(),'triangulos':len(m.polygons),
        'vertices':len(m.vertices),'atributosColor':[a.name for a in m.color_attributes],
        'dimensionesXYZ_m':[round(x,6) for x in o.dimensions],'errorMaxPosicion_m':round(err,9),
        'desvioNormalMaximo':desvio,'pivoteLocalOrigen':True}
(D/'importacion_blender.json').write_text(json.dumps({'blender':bpy.app.version_string,'unidades':'metros','datos':registro},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Verificados',len(registro),'modelos GLB en Blender',bpy.app.version_string)
