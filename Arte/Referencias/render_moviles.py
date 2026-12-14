"""Abrir Estudio_Sepulveda.blend con Blender. Solo cambia la escena en memoria."""
from pathlib import Path
from mathutils import Vector,Matrix
from math import pi
import bpy,json,os,sys
raiz=Path(__file__).parent.resolve()
leer=lambda r:json.loads(r.read_text(encoding="utf-8"))
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
s.render.resolution_percentage=100
s.cycles.samples=int(os.getenv("MUESTRAS",10))
s.render.threads=int(os.getenv("HILOS",1))
s.render.use_compositing=True
def agregar():
    if not any('Moviles_ensayo' in o.name for o in s.objects):
        with bpy.data.libraries.load(str(raiz/'Moviles_ensayo.blend'),link=False)as(A,B):
            B.objects=[n for n in A.objects if n.startswith('Moviles_ensayo')]
        for ob in B.objects:s.collection.objects.link(ob)
    bpy.context.view_layer.update()
    assert len([o for o in s.objects if 'Moviles_ensayo' in o.name])==3
def vista(k):
    if k=='Trigo':
        pos=leer(raiz.parent/'Geometria/control_carcel.json')['variantes'][1]
        w,h=1280,960
    elif k=='suelo':
        pos=leer(raiz/'Ajuste_P04.json')['contraste_2012']['variantes'][1]
        w,h=960,720
    elif k=='museo':
        pos=leer(raiz/'Acceso_museo.json')['camaras'][1]
        w,h=960,720
    else:
        pos=leer(raiz/'Camaras_moviles.json')[k][0]
        assert not pos['dentro_DGC']
        w,h=(960,720)if k=='norte'else(960,1242)
    X,Y,Z,a,b,r=pos['pose']
    R=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(r,3,'Y')@Matrix.Rotation(b,3,'X')
    lens=bpy.data.cameras.new('Estudio '+k);cam=bpy.data.objects.new(lens.name,lens)
    s.collection.objects.link(cam);cam.location=(X,Y,Z)
    cam.rotation_euler=(R@Matrix.Rotation(pi/2,3,'X')).to_euler()
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.lens=36*pos['focal_px']/w
    lens.clip_start=.025;lens.clip_end=3500
    return cam,w,h
if __name__=='__main__':
    agregar()
    for nombre in sys.argv[sys.argv.index('--')+1:]:
        s.camera,s.render.resolution_x,s.render.resolution_y=vista(nombre)
        bpy.context.view_layer.update()
        s.render.filepath=str(raiz/'Capturas'/('Contexto_'+nombre+'.png'))
        bpy.ops.render.render(write_still=True)
