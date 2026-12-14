"""Vistas del módulo de España 18. Abrir con Blender en segundo plano e indicar -- y la carpeta de salida."""
from pathlib import Path
import bpy,sys
D=Path(__file__).resolve().parent
R=D.parent
bpy.ops.wm.open_mainfile(filepath=str(R/'Sur18_ensayo.blend'))
s=bpy.context.scene
d=Path(sys.argv[sys.argv.index('--')+1]).resolve()
d.mkdir(exist_ok=True,parents=True)
s.render.threads_mode='FIXED'
s.render.threads=1
s.render.resolution_percentage=65
s.render.use_persistent_data=True
s.cycles.samples=4
camaras=[s.camera]+[next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith(k))for k in ('Desde el cruce','Bajo la cornisa')]
for nombre,c in zip(['ensayo','vista1','vista2'],camaras):
    s.camera=c
    print(nombre,c.name,flush=True)
    s.render.filepath=str(d/f'Sur18_{nombre}.png')
    bpy.ops.render.render(write_still=True)
