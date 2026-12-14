"""Material y geometría de copa compartidos con el cierre del tramo anterior.
Blender 4.3.2 usa el detalle del motor y calado de 14 nervios en el GLB para Unreal.
"""
from pathlib import Path
import bpy,sys,os,struct,json
import numpy as np
R=Path(__file__).resolve().parent
tmp=Path(os.environ['LADERA_TMP'])
destino=Path(os.environ.get('SALIDA',R)).resolve()
destino.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(R.parent/'Frentes/Bordes/Copas/Curva'))
import intercambio as taller
taller.R=R
datos=taller.leer(tmp/'Follaje.tmp.json')
assert datos['rama']=='Ladera'
arch=taller.leer(R/'Ramaje.json')
def preparar():
    co=taller.nueva()
    co.name='Ramaje Margen'
    co['datos']=taller.sha(R/'Ramaje.json')
    co['modulo']=taller.sha(R/'ramaje.js')
    co['creditos']=arch['credito']
    co['nota']=arch['nota']
    taller.tallo(datos,co)
    return co
def nombres():
    for catalogo in [bpy.data.objects,bpy.data.meshes,bpy.data.materials,bpy.data.images]:
        for ob in catalogo:
            if ob.name.startswith('Ramaje · '):ob.name=ob.name.replace('Ramaje · ','Ramaje Margen · ')
co=preparar()
tx=taller.detalle(datos,co)
nombres()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(destino/'Ramaje.blend'),compress=True)
co=preparar()
metrica=taller.calado(datos,tx,co)
# Suavizar las dos caras de cada limbo comparte la diagonal. Las hojas
# independientes mantienen normales y color propios. No se suelda vegetación.
for ob in co.objects:
    m=ob.data
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=np.bool_))
    m.update()
nombres()
glb=destino/'RamajeMargen_UE.glb'
bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',export_yup=True,export_animations=False,
        export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='ACTIVE',export_normals=True,export_texcoords=True,
        export_copyright=arch['credito'])
d=glb.read_bytes()
g=json.loads(d[20:20+struct.unpack_from('<I',d,12)[0]])
prim=[p for m in g['meshes']for p in m['primitives']]
malla=dict(vertices=sum(g['accessors'][p['attributes']['POSITION']]['count']for p in prim),triangulos=sum(g['accessors'][p['indices']]['count']//3 for p in prim),primitivas=len(prim),bytes=len(d))
info=dict(malla=malla,proyecto='Subida de El Salvador · Copas del último tramo',sustituye_visual=[],sobre_parte=[],colision=False,escala_m=1.,color_lineal=True,
        limites='El GLB de intercambio usa frondas caladas por geometría con doble cara. Conserva los 14 nervios principales de cada ramilla. Volumen interpretado sin especie ni número de troncos certificados.',
        control=metrica,datos_sha256=taller.sha(R/'Ramaje.json'),modulo_sha256=taller.sha(R/'ramaje.js'),credito=arch['credito'])
(destino/'RamajeMargen_UE.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
print(malla,metrica)
