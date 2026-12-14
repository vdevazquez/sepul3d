"""Dos vistas de medición sobre las escenas integradas, sin guardar cámaras auxiliares."""
import bpy,sys,json,hashlib,math
from mathutils import Vector
from pathlib import Path
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
entrada=G.parent/'Subida/Tabicas/Vistas_apoyo.json'
d=json.loads(entrada.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ficha={'blend':sha(Path(bpy.data.filepath)),'poses':sha(entrada),'vistas':{}}
for tag in ('03','04'):
    s=next(s for s in bpy.data.scenes if s.name.startswith(tag+' ·'))
    bpy.context.window.scene=s
    s.render.resolution_percentage=100
    s.render.resolution_x,s.render.resolution_y=d['resolucion']
    s.cycles.samples=5;s.cycles.max_bounces=3
    s.render.threads=1
    s.render.use_persistent_data=True
    s.render.use_compositing=True
    for label in ('Centro_9','Bota_9'):
        control=d['variantes']['Perfil']['imagenes'][label]
        assert control['camara']==d['variantes']['Prueba']['imagenes'][label]['camara']
        x,y,z,a,b=control['camara']
        cam=bpy.data.cameras.new('Medición de ensayo')
        cam.sensor_width=36
        cam.lens=(36.*s.render.resolution_y/s.render.resolution_x)/(2*math.tan(math.radians(control['fov'])*.5))
        cam.clip_start=.025;cam.clip_end=3200
        ojo=bpy.data.objects.new('Vista '+label,cam)
        s.collection.objects.link(ojo)
        ojo.location=(x,y,z)
        r=Vector((math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),-math.sin(b)))
        ojo.rotation_euler=r.to_track_quat('-Z','Y').to_euler()
        s.camera=ojo
        bpy.context.view_layer.update()
        ok,pt,n,i,o,t=s.ray_cast(bpy.context.evaluated_depsgraph_get(),ojo.location,r,distance=120)
        assert ok
        dest=aqui/('Suelo_'+label+'_'+tag+'.png')
        s.render.filepath=str(dest)
        bpy.ops.render.render(write_still=True)
        ficha['vistas'][dest.name]={'pose':control['camara'],'focal_mm':cam.lens,'formato':d['resolucion'],'impacto':o.name,'xyz':list(pt),'sha256':sha(dest)}
ficha['alcance']='En el montaje de Blender se repiten las dos poses del visor. Se conserva la iluminación de la maqueta y se omiten figuras. El empedrado está desplazado 4 mm por presentación.'
(aqui/'Vistas_04.json').write_text(json.dumps(ficha,ensure_ascii=False,indent=1)+'\n')
