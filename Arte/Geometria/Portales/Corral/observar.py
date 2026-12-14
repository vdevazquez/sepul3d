from pathlib import Path
import bpy,os,sys,json
from mathutils import Vector
sys.dont_write_bytecode=True
local=Path(__file__).resolve().parent
g=local.parents[1]
sys.path.insert(0,str(g))
from taller import camera
for tag,p in [('Antes',local/'Control/Alfonso_H05.blend'),('Apoyo',local/'Control/Alfonso_H06.blend')]:
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
    s=bpy.context.scene
    s.render.resolution_x=640
    s.render.resolution_y=560
    s.cycles.samples=6
    s.cycles.max_bounces=2
    s.render.threads=1
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.film_transparent=False
    eye=(13.77,74.58)
    suelo=next(o for o in s.objects if o.name.startswith('LiDAR'))
    z=suelo.ray_cast(Vector((*eye,180)),Vector((0,0,-1)),distance=220)[1].z
    camera(s,s.collection,(*eye,z+1.65),(15.655,77.474,76.74),33.)
    s.render.filepath=str(local/'Vistas'/('Reja_'+tag+'.png'))
    bpy.ops.render.render(write_still=True)
