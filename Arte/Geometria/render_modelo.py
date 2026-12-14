"""Renderizar un estudio individual ya exportado sin volver a crear sus mallas."""
from pathlib import Path
import bpy,os
root=Path(__file__).parent.resolve()
s=bpy.context.scene
stem=Path(bpy.data.filepath).stem
assert stem.endswith('_ensayo')
(root/'Capturas').mkdir(exist_ok=True)
s.cycles.samples=int(os.getenv("MUESTRAS",20))
s.render.resolution_percentage=int(os.getenv("PORCENTAJE",80))
s.render.filepath=str(root/'Capturas'/(stem+'.png'))
bpy.ops.render.render(write_still=True)
