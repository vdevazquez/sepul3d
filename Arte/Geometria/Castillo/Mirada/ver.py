"""Vista desde las tres XY reales, con Z sobre la malla del estudio. No modifica la escena de trabajo."""
import sys,json,os,hashlib,math
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix,Vector
from pathlib import Path
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=next(s for s in bpy.data.scenes if s.name.startswith('03 ·'))
bpy.context.window.scene=s
bpy.context.view_layer.update()
doc=leer(aqui/'Proyeccion.json')
control=leer(aqui/'Anterior/Montaje_G.json')['Castillo']
assert control['sha256_glb']==doc['archivos']['glb']==sha(aqui/'Anterior/Castillo_G.glb')
if os.environ.get('MALLA_RELOJ','G')=='G' and leer(G/'control_glb.json')['Castillo']['sha256_glb']!=control['sha256_glb']:
    # Conservar las vistas del control G en repeticiones posteriores al cambio.
    tags=('Metal','Piedra','Madera')
    previos={t:next(o for o in s.objects if o.name=='Ensayo · Castillo_ensayo · '+t)for t in tags}
    with bpy.data.libraries.load(str(aqui/'Anterior/Castillo_G.blend'),link=False)as(lista,datos):
        datos.objects=['Castillo_ensayo · '+t for t in tags]
    for t,o in zip(tags,datos.objects):previos[t].data=o.data
    bpy.context.view_layer.update()
destino=Path(os.environ.get('VISTAS_RELOJ',aqui/'Vistas'))
destino.mkdir(parents=True,exist_ok=True)
s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.render.threads=int(os.environ.get('HILOS','1'))
s.cycles.samples=int(os.environ.get('MUESTRAS','6'));s.cycles.max_bounces=3
s.render.use_compositing=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
def toma(fecha,modo):
    close=modo=='detalle'
    r=doc['mediciones'][fecha]['lecturas']['elevar' if close else modo]
    x,y,z,a,b,w,f,dx,dy=r['pose']
    ancho=r['ancho'];alto=r['alto'];zfactor=1
    cx,cy=ancho*.5,alto*.5
    if close:
        # La focal angular y los márgenes se calculan antes de lanzar los rayos.
        # Esta vista amplía el modelo sin procesar los píxeles de ninguna foto.
        a1,b1=r['marcas']['punta_cruz']['xy_uv']
        a2,b2=r['marcas']['campana_baja']['xy_uv']
        cx,cy=(a1+a2)*.5,(b1+b2)*.5
        ancho=568;alto=704
        zfactor=540/(b2-b1)
    s.render.resolution_x=ancho;s.render.resolution_y=alto
    geo=bpy.data.cameras.new('Ojo en la plaza · '+str(fecha)+' · '+modo)
    geo.sensor_fit='HORIZONTAL';geo.sensor_width=36;geo.lens=f*zfactor*36/ancho
    geo.shift_x=-(r['ancho']*.5+dx-cx)*zfactor/ancho
    geo.shift_y=(r['alto']*.5+dy-cy)*zfactor/ancho
    geo.clip_start=.025;geo.clip_end=2500
    cam=bpy.data.objects.new(geo.name,geo)
    s.collection.objects.link(cam)
    cam.location=(x,y,z)
    R=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(w,3,'Y')@Matrix.Rotation(b,3,'X')
    cam.rotation_euler=(R@Matrix.Rotation(math.pi/2,3,'X')).to_euler()
    s.camera=cam
    bpy.context.view_layer.update()
    errores=[]
    datos={}
    deps=bpy.context.evaluated_depsgraph_get()
    for k,q in doc['control_xyz_local'].items():
        pixel=world_to_camera_view(s,cam,Vector(q))
        u,v=r['marcas'][k]['xy_uv']
        delta=math.hypot((pixel.x-.5)*ancho/zfactor+cx-u,(.5-pixel.y)*alto/zfactor+cy-v)
        errores.append(delta)
        assert delta<.005,(fecha,modo,k,delta)
        tray=Vector(q)-cam.location
        ok,impacto,_,_,obj,_=s.ray_cast(deps,cam.location,tray.normalized(),distance=120)
        datos[k]=dict(ref_m=q,primera_pieza=obj.name if ok else None,
             diferencia_m=(impacto-cam.location).length-tray.length if ok else None,error_px=delta)
    name=str(fecha)+'_'+modo
    p=destino/(name+'.png')
    s.render.filepath=str(p)
    bpy.ops.render.render(write_still=True)
    control=dict(archivo=p.name,sha256=sha(p),dimensiones=[ancho,alto],control_camara_modo=modo,
       focal_mm=geo.lens,factor=zfactor,origen_recorte_uv=[cx,cy],error_maximo_px=max(errores),marcas=datos)
    (destino/(name+'.json')).write_text(json.dumps(control,ensure_ascii=False,indent=1)+'\n')
for modo in os.environ.get('MODOS','detalle elevar giro').split():
    for fecha in os.environ.get('FECHAS','2025 2016 2018').split():toma(fecha,modo)
