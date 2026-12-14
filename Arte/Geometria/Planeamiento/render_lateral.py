"""Compara el lateral /29 y la bajante de /31 en el montaje real. Sin guardar cambios en el estudio."""
from pathlib import Path
import math,sys,os,json,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

sys.dont_write_bytecode=True
out=Path(__file__).parent.resolve()
geom=out.parent
refs=geom.parent/'Referencias'
sys.path.insert(0,str(geom/'Castillo'))
import contrastar as c
s=c.scene
bpy.context.window.scene=s
def agregar(path,tag):
    with bpy.data.libraries.load(str(path),link=False)as(orig,local):
        local.objects=[n for n in orig.objects if n.startswith(tag)]
    for o in local.objects:s.collection.objects.link(o)
    bpy.context.view_layer.update()
    assert len(local.objects)>0,(tag,path)
    return list(local.objects)
def optica(codigo):
    if codigo in ('2016','2018','2025'):
        cam=c.camera([2016,2018,2025].index(int(codigo)))
        return cam
    if codigo=='Pano':
        a=Vector((39.53,-28.32));b=Vector((47.35,-20.64));v=(b-a).normalized()
        xy=(a+b)*.5+5.15*Vector((v.y,-v.x))
        destino=Vector((*(.5*(a+b)),82.693))
        lente=13.45
        w,h=1000,880
    elif codigo=='Bajante':
        xy=Vector((30.42,-34.86))
        destino=Vector((27.405,-28.582,81.29))
        lente=39.
        w,h=832,670
    elif codigo=='Cable':
        xy=Vector((41.902,-35.995))
        destino=Vector((39.101,-28.811,85.119))
        lente=37.
        w,h=720,850
    else:raise KeyError(codigo)
    ground=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
    ok,p,_,_=ground.ray_cast(Vector((*xy,125)),Vector((0,0,-1)),distance=100)
    assert ok
    origen=Vector((*xy,p.z+1.65))
    lens=bpy.data.cameras.new('Control de calle · '+codigo)
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36;lens.lens=lente
    lens.clip_start=.025;lens.clip_end=3500
    cam=bpy.data.objects.new(lens.name,lens)
    s.collection.objects.link(cam);cam.location=origen
    cam.rotation_euler=(destino-origen).to_track_quat('-Z','Y').to_euler()
    s.camera=cam
    s.render.resolution_y=h;s.render.resolution_x=w
    bpy.context.view_layer.update()
    return cam
def correr():
    # Una parte de la cubierta se sitúa sobre la volumetría neutra de apoyo.
    # No se retira la huella ni se abren las entradas en prueba alguna.
    prev=[o for o in s.objects if any(tag+'_ensayo' in o.name for tag in ['Carcel','Castillo','Encuentro'])]
    assert len(prev)in (20,21,22,23),[o.name for o in prev]
    for o in prev:bpy.data.objects.remove(o,do_unlink=True)
    conjuntos={}
    for mode,cubierta in [('C','Esquina_cubierta'),('D','Esquina_caliza'),('E','Esquina_caliza'),('F','Esquina_clara'),('G','Esquina_clara')]:
        if not any(k.endswith('_'+mode)for k in sys.argv):continue
        modelo='D' if mode=='E' else mode
        piezas=agregar(out/f'Castillo29{modelo}.blend','Castillo_ensayo · ')
        carcel='F' if mode=='G' else mode
        piezas+=agregar(out/f'Carcel31{carcel}.blend','Carcel_ensayo · ')
        piezas+=agregar(refs/'EsquinaCarcel'/(cubierta+'.blend'),cubierta+' · ')
        assert len(piezas)==20+('CDEF'.index(carcel))
        conjuntos[mode]=piezas
    c.sun()
    s.cycles.samples=int(os.getenv('MUESTRAS',9))
    s.cycles.seed=542
    s.render.threads_mode='FIXED'
    s.render.threads=int(os.getenv('HILOS',2))
    s.render.use_compositing=True
    s.render.use_persistent_data=True
    s.render.resolution_percentage=int(os.getenv('PORCENTAJE',100))
    todo={}
    for k in sys.argv[sys.argv.index('--')+1:]:
        titulo,mod=k.split('_')
        for lote,piezas in conjuntos.items():
            for o in piezas:
                o.hide_render=mod!=lote
                o.hide_set(mod!=lote)
        cam=optica(titulo)
        bpy.context.view_layer.update()
        ok,hit,_,_,obj,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),cam.location,
                          cam.rotation_euler.to_quaternion()@Vector((0,0,-1)),distance=150)
        assert ok
        if titulo=='Cable':assert 'Esquina_clara' in obj.name,(titulo,obj.name)
        if titulo in ['Pano','Bajante']:assert ('Castillo_' if titulo=='Pano' else 'Carcel_') in obj.name,(titulo,obj.name)
        s.render.filepath=str(out/'Capturas'/('Lateral_'+k+'.png'))
        todo[k]=dict(xyz=list(cam.location),focal_mm=cam.data.lens,giro_XYZ=list(cam.rotation_euler),descentrado=[cam.data.shift_x,cam.data.shift_y],
                     tamano_nativo_px=[s.render.resolution_x,s.render.resolution_y],porcentaje=s.render.resolution_percentage,
                     impacto_central=obj.name,punto=list(hit))
        print('CONTROL LATERAL',k,todo[k],flush=True)
        if os.getenv('SOLO_CAMARAS','0')!='1':
            bpy.ops.render.render(write_still=True)
    if os.getenv('SOLO_CAMARAS','0')=='1':
        path=out/'Camaras_laterales.json'
        prev=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
        prev.update(todo)
        path.write_text(json.dumps(prev,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':correr()
