"""Comprobación de las variantes. Alterna visibilidad sin guardar el montaje de partida."""
from pathlib import Path
import math,sys,os,json,bpy
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
carpeta=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(carpeta.parent))
from render_moviles import s,leer,agregar
dest=Path(os.getenv('SALIDA',str(carpeta/'Vistas'))).resolve()
dest.mkdir(exist_ok=True,parents=True)
geom=carpeta.parents[1]/'Geometria'
def anadir(path,prefijo):
    with bpy.data.libraries.load(str(path),link=False)as(A,B):
        B.objects=[n for n in A.objects if n.startswith(prefijo)]
    for o in B.objects:s.collection.objects.link(o)
    bpy.context.view_layer.update()
    assert len(B.objects)>0,(prefijo,path)
    return list(B.objects)
def camara(k):
    lens=bpy.data.cameras.new('Contraste '+k)
    cam=bpy.data.objects.new(lens.name,lens);s.collection.objects.link(cam)
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.clip_start=.025;lens.clip_end=3500
    if k=='Oblicua':
        pose=[34.49884402446379,-46.58764959129467,93.58962620332285,.04139247214953029,-.5429239830777397,-.006289315118881916]
        X,Y,Z,a,b,r=pose
        cam.location=(X,Y,Z)
        R=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(r,3,'Y')@Matrix.Rotation(b,3,'X')
        cam.rotation_euler=(R@Matrix.Rotation(math.pi/2,3,'X')).to_euler()
        lens.lens=36*443.3665833110199/600
        return cam,1200,602
    if k=='Cenital':
        cam.location=(31.98,-28.50,139.)
        cam.rotation_euler=(0.,0.,0.)
        lens.type='ORTHO';lens.ortho_scale=37.
        return cam,1184,644
    if k=='Calle':
        cam.location=(37.94,-37.32,79.1772)
        cam.rotation_euler=(Matrix.Rotation(-.66,3,'Z')@Matrix.Rotation(math.pi/2+.264,3,'X')).to_euler()
        lens.lens=18.*(810/1440)/math.tan(math.radians(28))
        return cam,1120,630
    if k=='Carcel':
        pose=leer(geom/'control_carcel.json')['variantes'][1]
        X,Y,Z,a,b,r=pose['pose']
        cam.location=(X,Y,Z)
        R=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(r,3,'Y')@Matrix.Rotation(b,3,'X')
        cam.rotation_euler=(R@Matrix.Rotation(math.pi/2,3,'X')).to_euler()
        lens.lens=36*pose['focal_px']/1280
        return cam,1280,960
    loc,centro,mm,W,H={
        'Reloj':((33.152,-34.497,85.809),(33.976,-32.675,85.89),44,890,720),
        'Lateral':((41.902,-35.995,79.193),(37.1,-30.145,81.723),21.483,940,824),
        'Junta':((41.14,-31.49,88.923),(39.51,-28.50,87.596),35.71,860,550),
        'Esquina':((31.82,-37.362,78.941),(34.274,-32.59,83.079),20.31,740,1060),
    }[k]
    cam.location=loc
    cam.rotation_euler=(Vector(centro)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    lens.lens=mm
    return cam,W,H
if __name__=='__main__':
    agregar()
    previo=[o for o in s.objects if 'Encuentro_ensayo' in o.name or 'Castillo_ensayo' in o.name]
    carcel=[o for o in s.objects if 'Carcel_ensayo' in o.name]
    archivos=[carpeta/'Anterior/Encuentro.blend',geom/'Planeamiento/Control/Castillo.blend',geom/'Planeamiento/Control/Carcel.blend']
    if all(p.is_file() for p in archivos):
        for o in previo+carcel:o.hide_render=True
        previo=anadir(archivos[0],'Encuentro_ensayo')+anadir(archivos[1],'Castillo')
        carcel=anadir(archivos[2],'Carcel')
    print('Retirar antes de añadir',len(previo),[o.name for o in previo])
    assert len(previo)==13
    aux=anadir(carpeta/'Esquina_actual.blend','Esquina_actual')+anadir(geom/'Planeamiento/Castillo29.blend','Castillo')
    assert len(aux)==len(previo)
    assert len(carcel)==7
    lotes={'A':previo+carcel,'B':aux+carcel}
    for codigo,nombre in [('C','Esquina_cubierta'),('D','Esquina_caliza'),('E','Esquina_caliza'),('F','Esquina_clara'),('G','Esquina_clara')]:
        if not any(n.endswith('_'+codigo) for n in sys.argv):continue
        auxiliar=os.getenv('LATERALES',codigo)
        p=geom/'Planeamiento'
        conjunto=anadir(carpeta/(nombre+'.blend'),nombre)
        conjunto+=anadir(p/('Castillo29'+('D'if auxiliar=='E'else auxiliar)+'.blend'),'Castillo')
        conjunto+=anadir(p/('Carcel31'+('F'if auxiliar=='G'else auxiliar)+'.blend'),'Carcel')
        assert len(conjunto)==20+(codigo in 'DEFG')+(auxiliar in 'EFG')+(auxiliar in 'FG'),[o.name for o in conjunto]
        lotes[codigo]=conjunto
    if any(n.endswith('_H') for n in sys.argv):
        lotes['H']=anadir(carpeta.parent/'Encuentro_ensayo.blend','Encuentro')
        for nombre in ['Castillo','Carcel']:lotes['H']+=anadir(geom/(nombre+'_ensayo.blend'),nombre)
        assert len(lotes['H'])==23
        variantes=[o.data.materials[0]['textura'] for o in lotes['H'] if 'Mampostería clara'in o.name]
        assert len(variantes)==3 and all(k.startswith('172fda3b7') for k in variantes),variantes
        print('Enrasada en las tres piezas',variantes)
    universo=set(o for lista in lotes.values() for o in lista)
    s.render.threads_mode='FIXED'
    s.render.resolution_percentage=int(os.getenv('PORCENTAJE',100))
    for k in sys.argv[sys.argv.index('--')+1:]:
        titulo,mod=k.split('_')
        for o in universo:o.hide_render=o not in lotes[mod]
        assert sum(not o.hide_render for o in universo)==len(lotes[mod])
        s.camera,s.render.resolution_x,s.render.resolution_y=camara(titulo)
        bpy.context.view_layer.update()
        if titulo=='Oblicua':
            c=world_to_camera_view(s,s.camera,Vector((33.98,-32.56,85.86)))
            assert abs(c[0]*600-300.37266)<.02 and abs((1-c[1])*301-132.94961)<.02
        s.render.filepath=str(dest/(k+'.png'))
        bpy.ops.render.render(write_still=True)
