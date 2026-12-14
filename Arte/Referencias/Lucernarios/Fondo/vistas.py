"""Dos estados bajo iluminación y cámara iguales. La escena se modifica solo en memoria."""
from pathlib import Path
import bpy,sys,os,json,math
from mathutils import Matrix
base=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(base))
from montaje import s,leer,estado
s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('HILOS','1'))
s.cycles.use_denoising=False
s.cycles.samples=int(os.environ.get('MUESTRAS','6'))
s.render.resolution_percentage=100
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

for arg in sys.argv[sys.argv.index('--')+1:]:
    k=arg.split('+')[0]
    vista(k)
    s.render.resolution_percentage=100 if k in ['Torre','Aerea','C29','EV114','IV326'] else int(os.getenv('PORCENTAJE','65'))
    for etapa in (['Con'] if '+' in arg else ['Con','Base']):
        estado(etapa=='Con')
        s.render.filepath=str(base/'Vistas'/(k+'_'+etapa+'.png'))
        bpy.ops.render.render(write_still=True)
