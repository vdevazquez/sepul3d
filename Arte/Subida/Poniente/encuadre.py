"""Comparación de oclusión con proyección de detalle en la misma cámara de 2012."""
import bpy,bpy_extras,os,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
def leer(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=R/'Poniente_conjunto.blend'
assert sha(f)==leer(R/'Conjunto_poniente.json')['copia']
d=leer(R/'Cierre_poniente.json')
o,t,n=d['ejes']
def p(s,e,z):return Vector((o[0]+s*t[0]+e*n[0],o[1]+s*t[1]+e*n[1],z))
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
s=bpy.context.scene
g1=next(g for g in s.collection.children if g.name.startswith('10 · '))
g2=next(g for g in s.collection.children if g.name.startswith('11 · '))
cams={str(z['id']):z for z in s.objects if z.type=='CAMERA'and 'id'in z}
s.render.resolution_x=500;s.render.resolution_y=642;s.render.resolution_percentage=100
s.render.threads_mode='FIXED';s.render.threads=1;s.cycles.samples=5;s.cycles.max_bounces=1;s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
centro=p(d['s_centro'],d['e_jamba'],d['z_apoyo']+1.48)
def v(c):return bpy_extras.object_utils.world_to_camera_view(s,c,centro)
q=dict(escena=sha(f),criterio='Recorte óptico de detalle por focal y desplazamiento del sensor. Mantiene centro de cámara e inclinación del estudio de 2012, sin distorsión radial. Se desactiva una de las dos colecciones de fábrica en cada vista. Metal fijo en el plano A.',detalles={})
for ident in ['17','19']:
    cam=s.camera=cams[ident]
    x0=cam.data.lens;cam.data.sensor_fit='HORIZONTAL'
    cam.data.lens*=4.7 if ident=='17'else 3.7
    for k in range(3):
        w=v(cam);cam.data.shift_x+=w.x-.5;cam.data.shift_y+=(w.y-.5)*s.render.resolution_y/s.render.resolution_x
    assert abs(v(cam).x-.50)+abs(v(cam).y-.50)<.003,(ident,list(v(cam)),cam.data.shift_x)
    for tag in ['C','A']if ident=='17'else['C']:
        g1.hide_viewport=g1.hide_render=tag=='C';g2.hide_viewport=g2.hide_render=tag!='C'
        bpy.context.view_layer.update()
        dest=R/f'Poniente_{ident}_{tag}_detalle.png'
        s.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
        q['detalles'][dest.name]=dict(sha256=sha(dest),anterior=x0,focal=cam.data.lens,shift=[cam.data.shift_x,cam.data.shift_y])
        (R/'Encuadres.json').write_text(json.dumps(q,ensure_ascii=False,indent=1)+'\n')
