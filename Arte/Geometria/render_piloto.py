"""Render en la cuarta escena. Argumentos tras -- como C01 C03 C07 C11 C17 C18."""
from pathlib import Path
from mathutils import Vector
import bpy,sys,os
root=Path(__file__).parent.resolve()
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
s.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
s.cycles.samples=int(os.getenv("MUESTRAS",4))
s.render.threads=max(1,int(os.getenv("HILOS",1)))
s.render.use_persistent_data=len(sys.argv[sys.argv.index('--')+1:])>1
s.render.use_compositing=os.getenv("SUAVIZAR","1")!="0" 
for label in sys.argv[sys.argv.index('--')+1:]:
    s.camera=next(c for c in s.objects if c.name.startswith(label+' ·'))
    s.render.resolution_x,s.render.resolution_y=tuple(map(int,s.camera.get('formato','1440 × 900').split(' × ')))
    s.render.filepath=str(root/'Capturas'/('Piloto_'+label+'.png'))
    bpy.ops.render.render(write_still=True)
