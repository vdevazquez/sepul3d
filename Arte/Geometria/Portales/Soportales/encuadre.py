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
cam=bpy.data.objects.new('Control de salida · 19',bpy.data.cameras.new('Óptica FOV 56°'))
s.collection.objects.link(cam);s.camera=cam
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24
cam.data.lens=12/tan(radians(28));cam.data.clip_start=.052
prueba={'sha256_montaje':sha(G/'control_glb.json'),'ancho':960,'alto':540,'FOV_vertical':56,'muestra':'Salida andando a 60 Hz de las bocas de España 19, cuadro 29. Antes y después del cambio de la trayectoria de cámara. La geometría, la rasante y la luz son idénticas en la comparación. El render emplea el entorno del estudio sin Elvira, vecinos o accesorios de juego.','tomas':[]}
for f,estado in [('Pasos.json','Antes'),('Pasos19.json','Actual')]:
    for r in leer(f)['traza']:
        if not r.get('muestras_camara'):continue
        eye,p,z,(yaw,pitch,shoulder)=r['muestras_camara']['29']
        d=Vector((sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),-sin(pitch)))
        cam.location=p;cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(out/(estado+'_'+r['boca']+'.png'))
        bpy.context.view_layer.update()
        ok,pt,n,i,obj,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(p),d,distance=200)
        bpy.ops.render.render(write_still=True)
        prueba['tomas'].append(dict(archivo=Path(s.render.filepath).name,posicion=p,frente=list(d),ojo=eye,
             primer_impacto=obj.name if ok else '',distancia_m=round((pt-Vector(p)).length,5)if ok else None,
             sha256=sha(Path(s.render.filepath))))
(P/'Encuadres.json').write_text(json.dumps(prueba,indent=2,ensure_ascii=False)+'\n')
