"""Contraste de la propuesta sobre una copia local del montaje de Blender. No guarda la escena."""
from pathlib import Path
import json,math,os,sys,bpy
from mathutils import Matrix
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
def leer(p):return json.loads((base/p).read_text('utf8'))
ids=leer('Fachadas.json')['sustituye_visual']
claves=[f'Parte_{i:04d}'for i in ids]
archivados=[o for o in s.objects if o.get('clave') in claves]
for o in s.objects:
    if 'Ladera_ensayo' in o.name:o.hide_render=True
if not archivados:
    original=next(q for q in bpy.data.scenes if q.name.startswith('01 ·'))
    for o in original.objects:
        if o.get('clave') in claves:
            aux=o.copy();s.collection.objects.link(aux);archivados.append(aux)
assert len(archivados)==len(ids),[o.name for o in archivados]
with bpy.data.libraries.load(str(base/'Fachadas.blend'),link=False)as(a,b):
    b.objects=[o for o in a.objects if o.startswith('Fachadas · ')]
for o in b.objects:s.collection.objects.link(o)
nuevos=b.objects
assert len(nuevos)==6

# Actualizar exclusivamente en memoria el estado de la parcela del Trigo a la revisión del 14 XII.
for o in list(s.objects):
    if 'Oeste_ensayo' in o.name:o.hide_render=True
with bpy.data.libraries.load(str(base.parents[1]/'Trigo/Oeste_ensayo.blend'),link=False)as(a,b):
    b.objects=[o for o in a.objects if o.startswith('Oeste_ensayo · ')]
for o in b.objects:s.collection.objects.link(o)
assert len(b.objects)==7
bpy.context.view_layer.update()
def camara(k):
    d=leer('Camaras.json')[k]
    x,y,z,a,e,g=d['pose']
    R=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(g,3,'Y')@Matrix.Rotation(e,3,'X')
    lens=bpy.data.cameras.new('Los Fueros · '+k);cam=bpy.data.objects.new(lens.name,lens)
    s.collection.objects.link(cam);cam.location=(x,y,z)
    cam.rotation_euler=(R@Matrix.Rotation(math.pi/2,3,'X')).to_euler()
    w,h=d['tamano_px']
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.lens=36*d['focal_px']/w
    lens.clip_start=.025;lens.clip_end=3500
    s.camera=cam;s.render.resolution_x=w;s.render.resolution_y=h
s.render.threads_mode='FIXED';s.render.threads=1
s.cycles.samples=int(os.getenv('MUESTRAS','5'));s.cycles.use_denoising=False
if __name__=='__main__':
    for arg in sys.argv[sys.argv.index('--')+1:]:
        k=arg.split('+')[0]
        camara(k)
        s.render.resolution_percentage=int(os.getenv('PORCENTAJE','100'))
        for variante in (['Con'] if '+' in arg else ['Con','Base']):
            for o in nuevos:o.hide_render=variante=='Base'
            for o in archivados:o.hide_render=variante=='Con'
            bpy.context.view_layer.update()
            s.render.filepath=str(base/'Vistas'/(k+'_'+variante+os.environ.get('SUFIJO','')+'.png'))
            bpy.ops.render.render(write_still=True)
