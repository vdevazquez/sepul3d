"""Dos estados bajo iluminación y cámara iguales. La escena se modifica solo en memoria."""
from pathlib import Path
import bpy,sys,os,json,math
from mathutils import Matrix
base=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(base.parent))
from render_moviles import s,agregar,leer
agregar()
# Usar exactamente el estado anterior aunque el montaje ya contenga el modelo revisado.
for ob in s.objects:
    if 'Trigo_ensayo' in ob.name:ob.hide_render=True
with bpy.data.libraries.load(str(base/'Anterior/Trigo.blend'),link=False) as (a,previos):
    previos.objects=[o for o in a.objects if o.startswith('Trigo_ensayo')]
assert len(previos.objects)==7
for o in previos.objects:s.collection.objects.link(o)
s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('HILOS','1'))
s.cycles.use_denoising=False
s.cycles.samples=int(os.environ.get('MUESTRAS','6'))
s.render.resolution_percentage=100
with bpy.data.libraries.load(str(base/'Sobre0551.blend'),link=False) as (a,b):
    b.objects=[v for v in a.objects if v.startswith('Sobre0551')]
assert len(b.objects)==2
for o in b.objects:s.collection.objects.link(o)
bpy.context.view_layer.update()
def vista(k):
    d=leer(base/'Camaras.json')[k]
    X,Y,Z,a,e,g=d['pose']
    R=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(g,3,'Y')@Matrix.Rotation(e,3,'X')
    lens=bpy.data.cameras.new('Cubierta 0551 '+k);cam=bpy.data.objects.new(lens.name,lens)
    s.collection.objects.link(cam);cam.location=(X,Y,Z)
    cam.rotation_euler=(R@Matrix.Rotation(math.pi/2,3,'X')).to_euler()
    w,h=d['tamano_px']
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.lens=36*d['focal_px']/w
    lens.clip_start=.025;lens.clip_end=3500
    s.camera=cam
    s.render.resolution_x=w*(2 if k=='Septiembre' else 1)
    s.render.resolution_y=h*(2 if k=='Septiembre' else 1)
for k in sys.argv[sys.argv.index('--')+1:]:
    vista(k)
    for estado in ['Con','Base']:
        for o in b.objects:o.hide_render=estado=='Base'
        bpy.context.view_layer.update()
        s.render.filepath=str(base/'Vistas'/(k+'_'+estado+'.png'))
        bpy.ops.render.render(write_still=True)
