"""Escena de contraste. El fondo 0539 y 0542 se añade solo a la fuente Blender."""
from pathlib import Path
import bpy,sys,math,os
from mathutils import Vector
from math import *
root=Path(__file__).parent.resolve()
s=bpy.context.scene
if not any(o.name.startswith('Parte_0539') for o in s.objects):
    c=bpy.data.collections.new("03 · Contexto DGC 0539 y 0542 · no exportar")
    s.collection.children.link(c)
    with bpy.data.libraries.load(str(root/'Copia.blend'),link=False) as (ref,use):
        use.objects=[n for n in ref.objects if n.startswith(('Parte_0539','Parte_0542'))]
    for o in use.objects:c.objects.link(o)
for o in s.objects:
    if o.type=='LIGHT':
        solar=radians(1.05);lat=radians(41.297);dec=radians(-9.45)
        vec=Vector((-cos(dec)*sin(solar),cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(solar),sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(solar)))
        o.location=vec*90;o.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
        o.name='15 octubre · 12.07 h solares'
        o.data.angle=radians(1.34);o.data.energy=4.2
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.55
s.camera.data.lens=34.7
s.camera.location=(73.9,-27.2,80.65)
s.camera.rotation_euler=(Vector((47.2,-17.84,89.87))-s.camera.location).to_track_quat('-Z','Y').to_euler()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Castillo_ensayo.blend'),compress=True)
s.cycles.samples=int(os.getenv("MUESTRAS",4))
s.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
s.render.filepath=str(root/'Capturas/Castillo_ensayo.png')
bpy.ops.render.render(write_still=True)
s.camera.location=(73.99,-26.44,81.25)
s.camera.rotation_euler=(Vector((49.01,-16.1,84.6))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.lens=61.1
s.render.resolution_x=1190;s.render.resolution_y=1180
s.render.filepath=str(root/'Capturas/Castillo_detalle.png')
bpy.ops.render.render(write_still=True)
