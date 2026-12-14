"""Cámara frontal de contraste sobre la escena 03, sin cambios en los ficheros de la escena."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
P=Path(__file__).resolve().parent;G=P.parents[1];A=G.parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
esc=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=esc
esc.render.threads_mode='FIXED'
esc.render.threads=2;esc.render.use_persistent_data=True
esc.render.resolution_x=960;esc.render.resolution_y=780;esc.render.resolution_percentage=100
esc.cycles.samples=7
cam=bpy.data.objects.new('Control de apoyos',bpy.data.cameras.new('Óptica de la Bajada'))
esc.collection.objects.link(cam);esc.camera=cam
cam.location=(-22.139,-43.766,79.818);cam.data.lens=37
cam.rotation_euler=(Vector((-26.43,-38.585,81.53))-cam.location).to_track_quat('-Z','Y').to_euler()
def importar(f,n):
    with bpy.data.libraries.load(str(f),link=False) as (data,fuera):
        fuera.objects=[o for o in data.objects if o.startswith(n+' · ')]
    for o in fuera.objects:esc.collection.objects.link(o)
    assert fuera.objects,n
f=A/'Referencias/Ladera_ensayo.blend'
if not any('Ladera_ensayo' in o.name for o in esc.objects):
    for o in esc.objects:
        if any(f'0{k}' in o.name for k in [488,489,490]):o.hide_render=True
    importar(f,'Ladera_ensayo')
for o in list(esc.objects):
    if 'Bajada_ensayo' in o.name:o.hide_render=True
control=dict(ladera=sha(f),blend_actual=sha(P/'Herrajes_B.blend'),blend_previo=sha(P/'Herrajes_A.blend'),tomas=[])
for nombre in ('A','B'):
    if nombre=='A':importar(P/'Herrajes_A.blend','Bajada_ensayo')
    if nombre=='B':
        for o in esc.objects:
            if 'Bajada_ensayo' in o.name:o.hide_render=True
        importar(P/'Herrajes_B.blend','Herrajes_B')
    esc.render.filepath=str(P/f'Bajada_{nombre}.png')
    bpy.ops.render.render(write_still=True)
    control['tomas'].append(dict(nombre=nombre,archivo=Path(esc.render.filepath).name,pos=list(cam.location),rotation=list(cam.rotation_euler),mm=cam.data.lens,sha256=sha(Path(esc.render.filepath))))
(P/'Encuadre.json').write_text(json.dumps(control,indent=1,ensure_ascii=False)+'\n')
