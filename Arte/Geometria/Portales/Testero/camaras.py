"""Vistas con los centros y ópticas de la simulación. Escena estática del estudio en Blender."""
from pathlib import Path
from math import cos,sin,tan,radians
import bpy,json,hashlib
from mathutils import Vector
P=Path(__file__).resolve().parent
G=P.parents[1]
out=P/'Vistas'
out.mkdir(exist_ok=True)
leer=lambda f:json.loads((P/f).read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
s.render.resolution_percentage=100
s.render.resolution_x=960;s.render.resolution_y=540
s.cycles.samples=5
s.render.threads_mode='FIXED';s.render.threads=2
s.render.use_persistent_data=True
s.render.use_compositing=True
s.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('Testero de Trigo 2',bpy.data.cameras.new('Óptica FOV 56°'))
s.collection.objects.link(cam);s.camera=cam
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24
cam.data.lens=12/tan(radians(28));cam.data.clip_start=.052
import csv,sys
estado='A'
if '--' in sys.argv:
    ruta,nombre=sys.argv[sys.argv.index('--')+1:][:2]
    assert nombre!='A' and nombre.isalnum()
    estado=nombre
    with bpy.data.libraries.load(ruta,link=False) as (data,fuera):
        fuera.objects=[o for o in data.objects if o.startswith('Terraza_T2')]
    for o in fuera.objects:s.collection.objects.link(o)
    assert len(fuera.objects)>0
base=G/'Presencia/Sectores_camaras.csv'
prueba={'sha256_montaje':sha(G/'control_glb.json'),'sha256_opticas':sha(base),'ancho':960,'alto':540,'FOV_vertical':56,'tomas':[]}
for q in csv.DictReader(base.read_text(encoding='utf-8-sig').splitlines(),delimiter=';'):
    if q['vista']not in ('EV098','EV114'):continue
    x,y,z,yaw,pitch=[float(q[k])for k in ['x','y','z','rumbo_rad_desde_norte','elevacion_rad']]
    d=Vector((sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)))
    cam.location=(x,y,z);cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(out/(q['vista']+'_'+estado+'.png'))
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    prueba['tomas'].append(dict(archivo=Path(s.render.filepath).name,posicion=[x,y,z],frente=list(d),sha256=sha(Path(s.render.filepath))))
(P/('Encuadres_'+estado+'.json')).write_text(json.dumps(prueba,indent=2,ensure_ascii=False)+'\n')
