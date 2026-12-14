"""blender -b Estudio_Sepulveda.blend -P render.py -- 01 02 03 04 05 06"""
import bpy, sys, os
from pathlib import Path
root=Path(__file__).resolve().parent
(root/'Capturas').mkdir(exist_ok=True)
for T in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['01']):
    s=next(s for s in bpy.data.scenes if s.name.startswith('02' if T=='06' else '01'))
    bpy.context.window.scene=s
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(T+' ·'))
    s.render.filepath=str(root/'Capturas'/('Blender_'+T+'.png'))
    s.cycles.samples=int(os.getenv("MUESTRAS",48))
    s.render.resolution_percentage=int(os.getenv("PORCENTAJE",100))
    bpy.ops.render.render(write_still=True)
