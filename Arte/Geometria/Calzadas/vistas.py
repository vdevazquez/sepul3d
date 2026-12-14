"""Repite el ensayo de losas y adoquín en RAM. No guarda la escena.

blender -b <estudio> -t 1 --python-exit-code 4 -P Calzadas/vistas.py -- --zona T02 --salida <carpeta>
Repítase con --zona BA01. Con --solo-control se omite Cycles.
"""
import argparse,sys,math,json,hashlib
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

D=Path(__file__).resolve().parent
G=D.parent
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
import pavimento as p
from losas_carcel import losas_carcel,comprobar_t02
from verificar_losas import comprobar_tono

def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def firma(m):
    xyz=np.array([p.co[:]for p in m.vertices])
    f=np.array([p.vertices[:]for p in m.polygons])
    t=m.color_attributes.get('Tinte')
    return dict(malla=hashlib.sha256(xyz.tobytes()+f.tobytes()).hexdigest(),
        tinte=hashlib.sha256(np.array([a.color[:]for a in t.data]).tobytes()).hexdigest()if t else None)

parser=argparse.ArgumentParser()
parser.add_argument('--zona',choices=['T02','BA01'],required=True)
parser.add_argument('--solo-control',action='store_true')
parser.add_argument('--salida',type=Path,required=True)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
zona=args.zona
salida=args.salida.resolve()
salida.mkdir(parents=True,exist_ok=True)
original=sha(bpy.data.filepath)
base=(D/'Base.sha256').read_text(encoding='utf-8').split()[0]
anterior=base==original
if not anterior and salida in [D,D/'Vistas']:
    raise ValueError('Conserva el ensayo histórico y utiliza otra carpeta de salida.')
s=next(q for q in bpy.data.scenes if q.name.startswith('03 ·'))
bpy.context.window.scene=s
land=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
camaras=p.read(G/'Opticas.json')
pruebas={}
for label,x,y,tx,ty,tz in p.read(G/'Miradas_calzada.json'):
    k=label.split(' ')[0]
    ok,h,_,_=land.ray_cast(Vector((x,y,180)),Vector((0,0,-1)),distance=220)
    assert ok
    pos=Vector((x,y,h.z+1.65))
    giro=(Vector((tx,ty,tz))-pos).to_track_quat('-Z','Y').to_euler()
    if anterior:
        d=bpy.data.cameras.new(label);d.lens=19.042355;d.sensor_width=36;d.clip_start=.042;d.clip_end=3500
        o=bpy.data.objects.new(label,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=giro
        o['formato']='1440 × 810'
    else:o=s.objects[camaras[k]['nombre']]
    bpy.context.view_layer.update()
    assert math.dist(o.location,pos)<.00001
    assert abs(o.data.lens-19.042355)<1.e-6 and o.data.sensor_width==36
    assert o['formato']=='1440 × 810'
    frente=o.matrix_world.to_3x3()@Vector((0.,0.,-1.))
    assert math.dist(camaras[k]['xyz'],o.location)<1.e-5
    assert math.dist(camaras[k]['frente'],frente)<1.e-6
    pruebas[k]=dict(xyz=list(o.location),frente=list(frente),focal=o.data.lens)
print('Escena de referencia',anterior,flush=True)
lotes={i:next(o.data for o in s.objects if o.name.startswith('Apariencia · '+i+' ·'))for i in ('T02','BA01')}
huellas={i:firma(m)for i,m in lotes.items()}
salida_ensayo={'escena':original,'base':base,'mallas':huellas,'camaras':pruebas,'imagenes':{}}

def asignar(m,mat,uv):
    for lado in m.loops:m.uv_layers.active.data[lado.index].uv=uv[lado.vertex_index]
    m.materials[0]=mat
    m.update()
def proyectar(m,func):return [func(*v.co[:2])for v in m.vertices]
def toma(k,modo):
    s.camera=next(c for c in s.objects if c.name.startswith(k+' ·'))
    s.render.resolution_percentage=65
    s.cycles.samples=8
    s.render.threads=1
    s.render.use_persistent_data=True
    s.render.resolution_x,s.render.resolution_y=1440,810
    f=salida/(k+'_'+modo+'.png')
    s.render.filepath=str(f)
    if not args.solo_control:
        bpy.ops.render.render(write_still=True)
        salida_ensayo['imagenes'][f.name]=sha(f)
def previo(i,m):
    """Recupera el aspecto anterior en una copia de la escena actual."""
    if i=='T02':
        mat=p.calzada(bpy,'losa_clara')
        rumbo=next(q['azimut']for q in p.read(G/'firmes.json')if q['id']==i)
        co=math.cos(math.radians(rumbo));si=math.sin(math.radians(rumbo));periodo=mat['periodo_m']
        return mat,proyectar(m,lambda x,y:((x*si+y*co)/periodo,(x*co-y*si)/periodo))
    carpeta=p.tonos[i].parent
    meta=p.read(carpeta/'Texturas.json')
    mat=m.materials[0].copy()
    mat.name='Control anterior · BA01'
    mat['periodo_m']=meta['ancho_m']
    for node in mat.node_tree.nodes:
        if node.type=='BUMP':node.inputs['Distance'].default_value=meta['altura_m']
        if node.type!='TEX_IMAGE':continue
        clave=node.image.name.split(' · ')[-1]
        f=carpeta/(clave+'.png')
        assert sha(f)==meta[clave.lower()]
        im=bpy.data.images.load(str(f),check_existing=False)
        im.name='Control · BA01 · '+clave
        im.colorspace_settings.name='sRGB'if clave=='Color'else'Non-Color'
        im.pack()
        node.image=im
    return mat,proyectar(m,lambda x,y:(x/meta['ancho_m'],y/meta['fondo_m']))
def variante(i,m):
    if i=='T02':
        mat,func=losas_carcel(bpy)
        return mat,proyectar(m,func)
    for im in list(bpy.data.images):
        if im.name.startswith('BA01 · '):im.name='Control · '+im.name
    mat,_=p.tono_lateral(bpy,i)
    return mat,np.load(p.atlas,allow_pickle=False)['bandaBA01']

pares={}
for i,m in lotes.items():
    real=(m.materials[0],proyectar(m,lambda x,y:(0.,0.)))
    for lado in m.loops:real[1][lado.vertex_index]=tuple(m.uv_layers.active.data[lado.index].uv)
    pares[i]=(real,variante(i,m))if anterior and i==zona else (real,None)if anterior else (previo(i,m),real)
    if i!=zona and not anterior:asignar(m,*pares[i][0])
asignar(lotes[zona],*pares[zona][1])
salida_ensayo['control']=comprobar_t02(s)if zona=='T02'else comprobar_tono(s,zona)
if zona=='T02':
    toma('C110','B')
    asignar(lotes[zona],*pares[zona][0])
    for k in ('C110','C111','C112','C113'):toma(k,'A')
else:
    for k in ('C112','C113','C111'):toma(k,'B')
for i,m in lotes.items():assert firma(m)==huellas[i]
(salida/('Control_'+zona+'.json')).write_text(json.dumps(salida_ensayo,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Comprobado',zona,anterior,len(salida_ensayo['imagenes']),'imágenes',flush=True)
