"""Dos alzados y C108 con la misma luz. Reutiliza los encuadres del estudio anterior."""
from pathlib import Path
import math,sys,hashlib,json,os
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[1]
salida=D
sys.path[:0]=[str(G/'Castillo/Materiales'),str(G)]
sys.dont_write_bytecode=True
from taller import camera
from paño import leer,sha
P=Vector((47.35,-20.64));T=Vector((3.34,9.36)).normalized()
N=Vector((T.y,-T.x))
base=G/'Castillo/Materiales'
opticas=leer(G/'Opticas.json')
archivo=salida/'Vistas.json'
datos={'metodo':'Dos alzados de 100 y 165 píxeles por metro y una vista C108 a las mismas coordenadas y abertura del Estudio. Escena aislada. Solo en el detalle ortogonal del zócalo se desactiva la visibilidad primaria del terreno gris para ver la piedra hasta su entrega. Conserva el sol y la luz ambiente de la base y el mismo filtro de ruido. No estima el cielo ni la respuesta del sensor fotográfico.',
       'sha256':{'vistas.py':sha(Path(__file__))},
       'opticas':{k:opticas[k]for k in ('C108',)},'lotes':{}}
(salida/'Vistas').mkdir(exist_ok=True)
def acabado(s):
    s.view_layers[0].use_pass_diffuse_color=True
    s.view_layers[0].use_pass_normal=True
    s.use_nodes=True
    nodes=s.node_tree.nodes;links=s.node_tree.links
    rl=next(n for n in nodes if n.type=='R_LAYERS')
    co=next(n for n in nodes if n.type=='COMPOSITE')
    mix=nodes.new('CompositorNodeMixRGB');mix.blend_type='ADD';mix.inputs[0].default_value=.32
    blur=nodes.new('CompositorNodeBilateralblur');blur.iterations=1;blur.sigma_color=.067;blur.sigma_space=2.1
    links.new(rl.outputs['DiffCol'],mix.inputs[1]);links.new(rl.outputs['Normal'],mix.inputs[2])
    links.new(rl.outputs['Image'],blur.inputs[0]);links.new(mix.outputs[0],blur.inputs[1])
    links.new(blur.outputs[0],co.inputs[0])
def planos():
    p=P+T*4.97
    yield 'Zocalo',Vector((*(p+15.*N),79.32)),Vector((*p,79.32)),None,1683,180
    yield 'Baja',Vector((*(p+15.*N),81.13)),Vector((*p,81.13)),None,1020,356
    for k in ('C108',):
        ref=opticas[k]
        ojo=Vector(ref['xyz'])
        yield k,ojo,ojo+Vector(ref['frente'])*12,ref['focal_mm'],960,round(960*ref['alto_px']/ref['ancho_px'])
esta=leer(base/'Vistas.json')['lotes']['B']
esta['vistas']={k:v for k,v in esta['vistas'].items()if k in ('Baja','C108')}
for k,v in esta['vistas'].items():
    archivo_vista=base/'Vistas'/v['captura']
    assert sha(archivo_vista)==v['sha256']
    v['captura']='../../Materiales/Vistas/'+archivo_vista.name
datos['lotes']['A']=esta
for variante,ruta in [('A',base/'Fabrica.blend'),('B',salida/'Portada.blend')]:
    bpy.ops.wm.open_mainfile(filepath=str(ruta))
    s=bpy.context.scene
    acabado(s)
    s.render.resolution_percentage=100
    s.cycles.samples=int(os.getenv('MUESTRAS',8));s.cycles.max_bounces=2
    s.cycles.seed=540
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.use_persistent_data=True;s.render.threads=1
    luces=[dict(nombre=o.name,direccion=list(o.rotation_euler),energia=o.data.energy,
           color=list(o.data.color),apertura=o.data.angle)for o in s.objects if o.type=='LIGHT']
    ambiente=s.world.node_tree.nodes.get('Background')
    sol={'lamparas':luces,'fondo':list(ambiente.inputs['Color'].default_value),
         'fuerza':ambiente.inputs['Strength'].default_value,'exposicion':s.view_settings.exposure,
         'vista':s.view_settings.view_transform,'aspecto':s.view_settings.look}
    t={'modelo':sha(ruta),'vistas':{},'muestras':s.cycles.samples,'semilla':s.cycles.seed,'entorno':sol}
    if variante=='A':
        assert all(t[x]==esta[x]for x in ('entorno','modelo','muestras','semilla'))
        t=esta
    elif os.getenv('SOLO_ZOCALO'):
        previo=leer(archivo)['lotes']['B']
        assert all(t[x]==previo[x]for x in ('entorno','modelo','muestras','semilla'))
        for k in ('Baja','C108'):
            q=previo['vistas'][k]
            assert sha(salida/'Vistas'/q['captura'])==q['sha256']
            t['vistas'][k]=q
    datos['lotes'][variante]=t
    for nombre,ojo,meta,lente,w,h in planos():
        if nombre in t['vistas']:continue
        s.objects['LiDAR 2025 · interpolación en malla de 50 cm'].visible_camera=(nombre!='Zocalo')
        cam=camera(s,s.collection,ojo,meta,lente or 35)
        cam.data.sensor_fit='HORIZONTAL'
        if not lente:
            cam.data.type='ORTHO'
            cam.data.ortho_scale=w/(165 if nombre=='Zocalo' else 100)
        else:
            assert (cam.rotation_euler.to_matrix()@Vector((0,1,0))-Vector(opticas[nombre]['arriba'])).length<.000001
        bpy.context.view_layer.update()
        s.render.resolution_x=w;s.render.resolution_y=h
        imagen=salida/'Vistas'/(nombre+'_'+variante+'.png')
        s.render.filepath=str(imagen)
        bpy.ops.render.render(write_still=True)
        t['vistas'][nombre]=dict(xyz=list(ojo),mira=list(meta),focal_mm=lente,
           ancho_m=None if lente else cam.data.ortho_scale,giro=list(cam.rotation_euler),
           tamano_px=[w,h],captura=imagen.name,sha256=sha(imagen))
a,b=datos['lotes']['A'],datos['lotes']['B']
assert a['modelo']==sha(base/'Fabrica.blend') and b['modelo']==sha(salida/'Portada.blend')
assert a['entorno']==b['entorno'] and a['muestras']==b['muestras'] and a['semilla']==b['semilla']
for k,vs in a['vistas'].items():
    assert all(vs[q]==b['vistas'][k][q]for q in ('xyz','mira','focal_mm','ancho_m','giro','tamano_px'))
    assert sha(salida/'Vistas'/vs['captura'])==vs['sha256']
archivo.write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
