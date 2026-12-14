"""Cuatro lecturas ortogonales y dos miradas de peatón. Misma luz en A y B."""
from pathlib import Path
import math,sys,hashlib,json,os
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[1]
salida=Path(os.getenv('FABRICA',D)).resolve()
sys.path[:0]=[str(D),str(G)]
sys.dont_write_bytecode=True
from taller import camera
from paño import leer,sha
P=Vector((47.35,-20.64));T=Vector((3.34,9.36)).normalized()
N=Vector((T.y,-T.x))
torres=leer(G/'Castillo_ensayo.json')['torreones']
opticas=leer(G/'Opticas.json')
archivo=salida/'Vistas.json'
datos={'metodo':'Cuatro cortes ortográficos de 100 píxeles por metro y vistas C108 y C100 a las mismas coordenadas y abertura del Estudio. Escena aislada. Conserva el sol y la luz ambiente de la base y el mismo filtro de ruido. No estima el cielo ni la respuesta del sensor fotográfico.',
       'sha256':{'Castillo/Materiales/vistas.py':sha(Path(__file__))},
       'opticas':{k:opticas[k]for k in ('C108','C100')},'lotes':{}}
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
    for k,p,z,w,h in (
        ('Baja',P+T*4.97,81.13,1020,356),
        ('Altas',P+T*4.97,85.68,1020,404),
        ('Central',Vector(torres[1]['XY_centro']),92.4,610,478),
        ('Derecho',Vector(torres[2]['XY_centro']),91.4,610,434)):
        yield k,Vector((*(p+15.*N),z)),Vector((*p,z)),None,w,h
    for k in ('C108','C100'):
        ref=opticas[k]
        ojo=Vector(ref['xyz'])
        yield k,ojo,ojo+Vector(ref['frente'])*12,ref['focal_mm'],960,round(960*ref['alto_px']/ref['ancho_px'])
reutilizar=os.getenv('REUTILIZAR_A')
if reutilizar:datos['lotes']['A']=leer(archivo)['lotes']['A']
for variante,ruta in [('B',salida/'Fabrica.blend'),('A',D.parent/'Portal1/Casa_del_Regidor.blend')]:
    if variante=='A' and reutilizar:continue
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
    datos['lotes'][variante]=t
    for nombre,ojo,meta,lente,w,h in planos():
        cam=camera(s,s.collection,ojo,meta,lente or 35)
        cam.data.sensor_fit='HORIZONTAL'
        if not lente:
            cam.data.type='ORTHO'
            cam.data.ortho_scale=w/100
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
assert a['modelo']==sha(D.parent/'Portal1/Casa_del_Regidor.blend') and b['modelo']==sha(salida/'Fabrica.blend')
assert a['entorno']==b['entorno'] and a['muestras']==b['muestras'] and a['semilla']==b['semilla']
for k,vs in a['vistas'].items():
    assert all(vs[q]==b['vistas'][k][q]for q in ('xyz','mira','focal_mm','ancho_m','giro','tamano_px'))
    assert sha(salida/'Vistas'/vs['captura'])==vs['sha256']
archivo.write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
