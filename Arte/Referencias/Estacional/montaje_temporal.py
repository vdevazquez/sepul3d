"""Comparación en memoria. Nunca se guarda la escena principal con esta capa."""
from pathlib import Path
import bpy,sys,os
from mathutils import Vector
aqui=Path(__file__).parent.resolve()
sys.path.insert(0,str(aqui.parent))
from render_moviles import s,agregar,leer,vista
def incorporar():
    agregar()
    with bpy.data.libraries.load(str(aqui/'Terraza_2025.blend'),link=False)as(A,B):
        B.objects=[n for n in A.objects if n.startswith(('Lonas_2025','Apoyos_hipotesis'))]
    for ob in B.objects:s.collection.objects.link(ob)
    bpy.context.view_layer.update()
    assert len(B.objects)==8
    return list(B.objects)
def camara():
    lens=bpy.data.cameras.new('Desde el centro de la plaza')
    cam=bpy.data.objects.new(lens.name,lens);s.collection.objects.link(cam)
    cam.location=(68.1,-26.44,80.99)
    cam.rotation_euler=(Vector((72.64,-15.99,82.64))-cam.location).to_track_quat('-Z','Y').to_euler()
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.lens=25
    lens.clip_start=.025;lens.clip_end=3500
    return cam
if __name__=='__main__':
    estudio=incorporar()
    s.camera=camara()
    s.render.resolution_x=1440;s.render.resolution_y=900
    for visible,nombre in [(True,'Septiembre'),(False,'Sin_lonas')]:
        for ob in estudio:ob.hide_render=not visible
        bpy.context.view_layer.update()
        s.render.filepath=str(aqui/(nombre+'.png'))
        bpy.ops.render.render(write_still=True)
