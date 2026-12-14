"""Contraste reproducible de la silueta y capturas desde el alzado. Blender 4.3."""
from pathlib import Path
import bpy,json,os,math,sys
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
import numpy as np
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
poses=read(root/'control_camaras.json')['camaras']
conjunto=any(s.name.startswith('03 · Ensayo arquitectónico')for s in bpy.data.scenes)
if conjunto:bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('03 · Ensayo arquitectónico'))
scene=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
def camera(idx):
    setup=poses[idx];a=setup['pose_foco_descentrado']
    w,h=setup['ancho'],setup['alto']
    scene.render.resolution_y=h;scene.render.resolution_x=w
    X,Y,Z,pan,pitch,roll,focal,dx,dy=a
    R=Matrix.Rotation(pan,3,'Z')@Matrix.Rotation(roll,3,'Y')@Matrix.Rotation(pitch,3,'X')
    lens=bpy.data.cameras.new('Plaza · contraste '+str([2016,2018,2025][idx]))
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.lens=36*focal/w
    lens.shift_x=-dx/w;lens.shift_y=dy/w
    lens.clip_start=.025;lens.clip_end=3500
    cam=bpy.data.objects.new(lens.name,lens)
    scene.collection.objects.link(cam);cam.location=(X,Y,Z)
    cam.rotation_euler=(R@Matrix.Rotation(math.pi/2,3,'X')).to_euler()
    scene.camera=cam
    bpy.context.view_layer.update()
    uv=world_to_camera_view(scene,cam,cam.matrix_world@Vector((0,0,-12.)))
    assert abs(uv.x*w-w*.5-dx)<.001 and abs((1-uv.y)*h-h*.5-dy)<.001
    return cam
def context():
    if not any(o.name.startswith('Parte_0539') for o in scene.objects):
        with bpy.data.libraries.load(str(root.parent/'Copia.blend'),link=False) as (ref,use):
            use.objects=[n for n in ref.objects if n.startswith(('Parte_0539','Parte_0542'))]
        for o in use.objects:scene.collection.objects.link(o)
def sun():
    for o in scene.objects:
        if o.type=='LIGHT':
            # Hipótesis de luz solar a las 10.36 h solares de febrero.
            lat,dec,ang=map(math.radians,[41.297,-12.1,-21.0])
            cx=math.cos(dec);sx=math.sin(dec);ca=math.cos(ang)
            v=Vector((-cx*math.sin(ang),math.cos(lat)*sx-math.sin(lat)*cx*ca,math.sin(lat)*sx+math.cos(lat)*cx*ca))
            o.location=v*90;o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
            o.data.angle=math.radians(.793);o.data.energy=4.2
    scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.438
    scene.view_settings.look='AgX - High Contrast'
def render():
    if not conjunto:context()
    sun()
    scene.cycles.samples=int(os.getenv("MUESTRAS",7))
    scene.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
    scene.render.threads=int(os.getenv("HILOS",1))
    out=root.parent/'Capturas'
    for i in [int(k) for k in os.getenv('VISTAS','2' if conjunto else '2 0 1').split()]:
        camera(i)
        scene.render.filepath=str(out/('Castillo_'+os.getenv("CASO","Conjunto" if conjunto else "Ensayo")+'_'+str([2016,2018,2025][i])+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':render()
