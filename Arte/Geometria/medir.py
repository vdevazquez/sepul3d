"""Ejecutar sobre Copia.blend con Blender 4.3.2."""
from pathlib import Path
import bpy, json
root = Path(__file__).parent
partes = sorted((o for o in bpy.context.scene.objects if o.name.startswith('Parte_')),key=lambda o:o.name)
assert len(partes)==1123
medidas=[]
for i,o in enumerate(partes):
    assert o.name.startswith('Parte_%04d '%i)
    z=[(o.matrix_world@v.co).z for v in o.data.vertices]
    medidas.append([round(min(z),5),round(max(z),5)])
(root/'volumenes.json').write_text(json.dumps(medidas,separators=(',',':')))
