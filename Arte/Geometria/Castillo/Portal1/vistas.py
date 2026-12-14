"""Por parejas en el mismo estudio aislado. La cámara no cambia entre G+E y la corrección."""
from pathlib import Path
import math,sys,hashlib,json,os
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[1]
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
from taller import camera
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
nube=G.parent/'Nube/suelo2025.json'
suelo=leer(nube)
def rasante(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    if u+v<=1:return (1-u-v)*suelo[a][b]+u*suelo[a+1][b]+v*suelo[a][b+1]
    return (u+v-1)*suelo[a+1][b+1]+(1-u)*suelo[a][b+1]+(1-v)*suelo[a+1][b]
P=Vector((47.35,-20.64));T=Vector((3.34,9.36)).normalized()
N=Vector((T.y,-T.x));A=Vector((39.53,-28.32));t=(P-A).normalized();normal=Vector((t.y,-t.x))
caras={
    'Uno':(P+T*4.52+N*3.86,Vector((*(P+4.314*T+.027*N),82.124)),171,540,435),
    'Calle':(A+t*9.88+normal*3.12,Vector((*(A+t*10.629+normal*.148),82.0934)),153,432,540),
    'Inscripcion':(P+T*3.43+N*3.23,Vector((*(P+T*3.889+N*.033),80.907)),108,540,432),
    'Horas':(P+T*5.72+N*11.05,Vector((*(P+T*5.5105-N*.019),88.853)),278,590,520),
    'Portada':(P+T*5.31+N*5.78,Vector((*(P+T*5.518),80.936)),31,824,640)}
salida={'suelo':sha(nube),'comprobacion':'Rasante de ensayo a 1,65 m bajo el ojo. Longitudes focales amplias para que puedan leerse las mediciones de detalle. Solo la Casa del Regidor y su lateral, sin los demás lotes ni personas.',
        'lotes':{}}
(D/'Vistas').mkdir(exist_ok=True)
def acabado():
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
    rl.location=(-600,200);mix.location=(-300,-80);blur.location=(0,200);co.location=(260,200)
    mix.label='Color base y normales';blur.label='Filtro de ruido de muestreo'
for variante,ruta in [('B',D/'Casa_del_Regidor.blend'),('A',G/'Castillo/Mirada/Corona/Reloj_E.blend')]:
    bpy.ops.wm.open_mainfile(filepath=str(ruta))
    s=bpy.context.scene
    acabado()
    s.render.resolution_percentage=100
    s.cycles.samples=int(os.getenv('MUESTRAS',6));s.cycles.max_bounces=2
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.use_persistent_data=True;s.render.threads=1
    datos={'modelo':sha(ruta),'vistas':{}}
    salida['lotes'][variante]=datos
    for nombre,(origen,meta,lente,w,h)in caras.items():
        ojo=Vector((*origen,rasante(*origen)+1.65))
        cam=camera(s,s.collection,ojo,meta,lente)
        bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        ok,p,_,_,o,_=s.ray_cast(deps,ojo,(meta-ojo).normalized(),distance=200)
        assert ok and o.name.startswith('Castillo_ensayo · '),(nombre,o)
        s.render.resolution_x=w;s.render.resolution_y=h
        imagen=D/'Vistas'/(nombre+'_'+variante+'.png')
        s.render.filepath=str(imagen)
        bpy.ops.render.render(write_still=True)
        datos['vistas'][nombre]=dict(xyz=list(ojo),mira=list(meta),focal_mm=cam.data.lens,
           giro=list(cam.rotation_euler),tamano_px=[w,h],objeto=o.name,primer_impacto=list(p),
           diferencia_centro_m=round((p-meta).length,6),captura=imagen.name,sha256=sha(imagen))
for k,vs in salida['lotes']['A']['vistas'].items():
    assert all(vs[q]==salida['lotes']['B']['vistas'][k][q]for q in ('xyz','mira','focal_mm','giro','tamano_px'))
(D/'Vistas.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
