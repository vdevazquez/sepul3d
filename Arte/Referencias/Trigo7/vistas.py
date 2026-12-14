"""Prueba Blender sobre la escena de estudio en memoria. Nunca guarda el .blend de partida."""
from pathlib import Path
import bpy,sys,os,json,math
from mathutils import Vector,Matrix
aqui=Path(__file__).parent.resolve()
sys.path.insert(0,str(aqui.parent))
from render_moviles import s,agregar,leer,vista
def incorporar():
    agregar()
    # Las escenas posteriores a la publicación ya contienen la copia de producción.
    for ob in s.objects:
        if any(n+'_ensayo' in ob.name for n in ('Encuentro','Carcel','Castillo')):ob.hide_render=True
    for nombre in ('Carcel','Castillo'):
        with bpy.data.libraries.load(str(aqui.parents[1]/'Geometria/Planeamiento/Control'/(nombre+'.blend')),link=False)as(A,B):
            B.objects=[n for n in A.objects if n.startswith(nombre)]
        assert len(B.objects)>0
        for ob in B.objects:s.collection.objects.link(ob)
    with bpy.data.libraries.load(str(aqui/'Encuentro_Trigo7.blend'),link=False)as(A,B):
        B.objects=[n for n in A.objects if n.startswith(('Encuentro_Trigo7','Portal_Trigo7'))]
    for ob in B.objects:s.collection.objects.link(ob)
    bpy.context.view_layer.update()
    assert any(o.name.startswith('Portal_') for o in B.objects)
    return list(B.objects)
def agregar_pretil():
    with bpy.data.libraries.load(str(aqui/'Pretil_Trigo8.blend'),link=False)as(A,B):
        B.objects=[n for n in A.objects if n.startswith('Pretil_Trigo8')]
    for ob in B.objects:s.collection.objects.link(ob)
    bpy.context.view_layer.update()
    assert len(B.objects)==1
    return list(B.objects)
def camara(k):
    if k=='Foto':return vista('Trigo')
    lens=bpy.data.cameras.new('Prueba '+k)
    cam=bpy.data.objects.new(lens.name,lens);s.collection.objects.link(cam)
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.clip_start=.025;lens.clip_end=3500
    if k in ['Calle','Calle_sin','Calle_con']:
        # FOV vertical 56°, mismo encuadre que la toma Calle en el laboratorio web W.
        cam.location=(37.94,-37.32,79.1772)
        cam.rotation_euler=(Matrix.Rotation(-.66,3,'Z')@Matrix.Rotation(math.pi/2+.264,3,'X')).to_euler()
        lens.lens=18.*(810/1440)/math.tan(math.radians(28))
        return cam,1440,810
    if k=='Testero':
        o,m,f=(38.872,-38.766,79.127),(45.03,-35.87,81.272),23.8
    if k=='Bajo':
        o,m,f=(44.579,-37.417,77.223),(43.618,-35.303,79.492),15.579
    if k=='Cresta':
        o,m,f=(40.643,-38.766,78.588),(42.445,-35.622,77.765),20.579
    if k in ['Vuelta','Vuelta_con']:
        o,m,f=(44.128,-29.489,79.61),(37.179,-30.451,80.329),22.377
    if k in ['Paño','Paño_con']:
        o,m,f=(41.902,-35.995,79.193),(37.1,-30.145,81.723),21.483
    cam.location=o;cam.rotation_euler=(Vector(m)-Vector(o)).to_track_quat('-Z','Y').to_euler()
    lens.lens=f
    return cam,1120,980
if __name__=='__main__':
    estudio=incorporar()
    pretil=agregar_pretil()
    dest=Path(os.getenv('SALIDA',str(aqui/'Pruebas'))).resolve();dest.mkdir(exist_ok=True,parents=True)
    s.render.resolution_percentage=int(os.getenv('PORCENTAJE',100))
    s.render.threads_mode='FIXED'
    for k in sys.argv[sys.argv.index('--')+1:]:
        s.camera,s.render.resolution_x,s.render.resolution_y=camara(k.removesuffix('_peto'))
        for o in pretil:o.hide_render=not k.endswith('_peto')
        for o in estudio:o.hide_render=k.endswith('_sin')or(o.name.startswith('Portal_')and not (k.endswith('_con') or k=='Foto'))
        bpy.context.view_layer.update()
        s.render.filepath=str(dest/(k+'.png'))
        bpy.ops.render.render(write_still=True)
