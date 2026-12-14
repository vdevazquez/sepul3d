"""Activa los dos estados en una copia de 03 sin escribir en el .blend del conjunto."""
from pathlib import Path
import json,bpy
base=Path(__file__).resolve().parent
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
leer=lambda p:json.loads(p.read_text('utf-8'))
ids=leer(base/'Cubiertas.json')['sustituye_visual']
archivados=[o for o in s.objects if o.get('clave') in {f'Parte_{i:04d}'for i in ids}]
def incorporar(archivo,prefijo):
    with bpy.data.libraries.load(str(archivo),link=False)as(a,b):
        b.objects=[o for o in a.objects if o.startswith(prefijo)]
    for o in b.objects:s.collection.objects.link(o)
    return b.objects
for o in s.objects:
    if 'Trigo_ensayo' in o.name or 'Fondo_ensayo' in o.name:o.hide_render=True
assert len(incorporar(base.parents[1]/'Trigo_ensayo.blend','Trigo_ensayo · '))==7
if not archivados:
    # Si la integración ha ocultado ya estas partes, se recuperan sólo en memoria.
    masas=next(q for q in bpy.data.scenes if q.name.startswith('01 ·'))
    for o in masas.objects:
        if o.get('clave') in {f'Parte_{i:04d}'for i in ids}:
            aux=o.copy();s.collection.objects.link(aux);archivados.append(aux)
assert len(archivados)==len(ids),[o.name for o in archivados]
nuevos=incorporar(base/'Cubiertas.blend','Cubiertas · ')
assert len(nuevos)==2
def estado(nuevo):
    for o in archivados:o.hide_render=nuevo
    for o in nuevos:o.hide_render=not nuevo
    bpy.context.view_layer.update()
estado(True)
