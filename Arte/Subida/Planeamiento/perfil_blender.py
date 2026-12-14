"""Escena ortográfica, inspección de la malla, GLB y render de control a escala de proyecto.
PERFIL=2 blender -b --factory-startup --python-exit-code 1 --python perfil_blender.py
"""
from pathlib import Path
import bpy, math, sys, os, json, hashlib, csv, gzip, mathutils
from mathutils import Vector
from mathutils.bvhtree import BVHTree

R=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text('utf8'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

n=int(os.getenv('PERFIL','2'))
base=f'Perfil_{n}'
src=R/(base+'.json')
orig=read(R.parent.parent/'Nube/suelo2025.json')
info=read(R.parent/'medicion_desembarco.json')
ctrl=read(R/'Control_perfiles.json')
ajuste=read(R/'Tramo_alto.json')
patch=read(src)
medida=next(u for u in ctrl['propuestas']if u.get('archivo')==src.name)
assert medida['sha256']==sha(src)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Subida El Salvador · prueba de rasante'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
sc['aviso']='Candidato de comprobación. El firme conserva las pendientes medidas. No se asignan tabicas.'
sc['origen_EPSG_25830_m']=[437250,4572050,900]
sc['creditos']=ctrl['credito']+' · Eje © colaboradores de OpenStreetMap · ODbL 1.0'
sc['sha256_malla']=sha(src)
bpy.data.texts.new('Licencia DejaVu').write((R/'Licencia_DejaVu.txt').read_text('utf8'))
def grupo(nombre):
    g=bpy.data.collections.new(nombre)
    sc.collection.children.link(g)
    return g
geo=grupo('01 · Candidato de rasante')
referencia=grupo('02 · Cuadrícula de partida · superponer en alambre')
datos=grupo('03 · PNOA · centros de los retornos')
marcas=grupo('04 · Lámina de lectura')
luz=grupo('05 · Cámara y luz')

def color(h):
    x=bytes.fromhex(h)
    return tuple((v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4)for v in x)
def mat(name,h,emite=False):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color(h),1.)
    m.use_nodes=True
    nd=m.node_tree.nodes
    if emite:
        nd.clear()
        e=nd.new('ShaderNodeEmission')
        e.inputs[0].default_value=m.diffuse_color
        o=nd.new('ShaderNodeOutputMaterial')
        m.node_tree.links.new(e.outputs[0],o.inputs['Surface'])
    else:
        bs=nd.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=m.diffuse_color
        bs.inputs['Roughness'].default_value=.84
    return m

def malla(name, vertices, faces, grupo, mats, indices=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces)
    for m in mats:data.materials.append(m)
    if indices is not None:
        for f,j in zip(data.polygons,indices):
            f.material_index=j
    assert not data.validate(verbose=True)
    data.update()
    o=bpy.data.objects.new(name,data)
    grupo.objects.link(o)
    return o

def anterior(x,y):
    i=(152.5-y)*2
    j=(152.5+x)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    return orig[a][b]*(1-u-v)+orig[a][b+1]*v+orig[a+1][b]*u if u+v<=1 else (
        orig[a+1][b+1]*(u+v-1)+orig[a][b+1]*(1-u)+orig[a+1][b]*(1-v))

vertices=patch['vertices']
caras=[t[:3]for t in patch['triangulos']]
v0=[(x,y,anterior(x,y))for x,y,z in vertices]
delta=[a[2]-b[2]for a,b in zip(vertices,v0)]
paleta=['18598D','3187AD','72B2C7','B6CAC9','E5C078','E68E45','BA5527']
mats=[mat('Diferencia de cota '+str(i-3),h)for i,h in enumerate(paleta)]
colores=[min(6,max(0,3+round(sum(delta[i]for i in f)/.03)))for f in caras]
prop=malla('Rasante de prueba · '+str(n),vertices,caras,geo,mats,colores)
prop['uso']='Archivo de inspección. El terreno del motor usa los vértices del JSON.'
prop['origen']='Tramo alto · 112 ecos simples · 13/09/2025'
prop['codigo_CRS']='ETRS89 / UTM 30N'
prop['estudio']='Los colores expresan diferencia vertical por triángulo respecto de la cuadrícula de 50 cm.'
ref=malla('Regular · 50 cm · misma teselación para comparar',v0,caras,referencia,[mats[3]])
ref.display_type='WIRE'
ref.hide_render=True
ref.hide_set(True)
assert all(f.normal.z>.001 for f in prop.data.polygons)
t=BVHTree.FromPolygons(vertices,caras,all_triangles=True)
xx=Vector(info['direccion_ascendente'])
yy=Vector(info['normal_positiva'])
p0=Vector(info['extremo'])
L=info['longitud_eje_m']
def pt(s,e):
    return p0+(s-L)*xx+e*yy
def se(x,y):
    d=Vector((x,y))-p0
    return L+xx.dot(d),yy.dot(d)
def rayo(x,y):
    q,_,_,_=t.ray_cast(Vector((x,y,125.0)),Vector((0,0,-1)),30.)
    if q is None:return anterior(x,y)
    return q.z
with gzip.open(R/'Suelo.csv.gz','rt',encoding='utf8')as f:
    rows=[list(map(float,r))for r in list(csv.reader(f,delimiter=';'))[1:]]
ix=set(ajuste['indices_cero_en_Suelo'])
otros=set(ajuste['multiples_fuera_del_ajuste']['indices'])
mediciones=[]
for indices,k in [(ix,'ventana_112'),(otros,'multiples')]:
    res=[rayo(*rows[i][:2])-rows[i][2]for i in sorted(indices)]
    rms=math.sqrt(sum(r*r for r in res)/len(res))
    dif=abs(rms-medida['comparaciones'][k]['candidato']['rmse_m'])
    assert dif<5.e-6
    mediciones.append(dict(grupo=k,n=len(indices),rmse_m=rms,diferencia_con_python_m=dif))
# Se exporta solamente la geometría georreferenciada del firme. Los rótulos viajan en la escena.
bpy.context.view_layer.objects.active=prop
prop.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(R/(base+'.glb')),export_format='GLB',use_selection=True,
    export_yup=True,export_extras=True,export_normals=True,export_materials='EXPORT')
prop.select_set(False)
# Representación de las muestras con pequeños octaedros centrados en XYZ, sin elevarlas.
simple=mat('Único','164A4B')
multiple=mat('Múltiple','A84259')
for indices,m,r,nombre in [(ix,simple,.036,'112 ecos únicos'),(otros,multiple,.052,'5 ecos múltiples')]:
    vv=[]
    ff=[]
    for i in sorted(indices):
        a,b,c=rows[i][:3]
        j=len(vv)
        vv.extend([(a+r,b,c),(a,b+r,c),(a-r,b,c),(a,b-r,c),(a,b,c+r),(a,b,c-r)])
        ff.extend([(j+4,j+k,j+(k+1)%4)for k in range(4)])
        ff.extend([(j+5,j+(k+1)%4,j+k)for k in range(4)])
    obj=malla(nombre,vv,ff,datos,[m])
    obj['aviso']='El centro de cada marcador es el punto medido. Las muestras que caen por debajo del plano quedan parcial o totalmente ocultas.'

def addobj(name,data,g):
    o=bpy.data.objects.new(name,data)
    g.objects.link(o)
    return o
def vec2(v,z=0.):
    return Vector((v[0],v[1],z))

# Ortográfica a escala uniforme, con el ascenso hacia la derecha.
cen=pt(82.65,1.15)
centro=vec2(cen,rayo(*cen))
angulo=math.radians(31.)
fwd=vec2(yy)*math.cos(angulo)-Vector((0.,0.,1.))*math.sin(angulo)
cam=addobj('Lectura del perfil',bpy.data.cameras.new('Ortográfica'),luz)
cam.location=centro-19*fwd
cam.rotation_euler=fwd.to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=14.85
sc.camera=cam
bpy.context.view_layer.update()
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        for s in a.spaces:
            if s.type=='VIEW_3D':
                s.region_3d.view_distance=9.
                s.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
                s.region_3d.view_location=centro
                s.overlay.show_floor=False
                s.overlay.show_extras=False
                s.shading.color_type='MATERIAL'
nd=cam.matrix_world.copy()
inv=nd.inverted()
papel=mat('Papel','F4F1E9',True)
tinta=mat('Texto','122E35',True)
gris=mat('Anotación','385D61',True)
acento=mat('Línea','AE4524',True)
azul=mat('Leyenda bajo','1E769F',True)
verde=mat('Leyenda simple','164A4B',True)
rojo=mat('Leyenda múltiple','A84259',True)
def rect(x0,y0,x1,y1,m,z=-7.55):
    o=malla('Línea de lectura',[tuple(nd@Vector((x,y,z)))for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],
             [(0,1,2),(0,2,3)],marcas,[m])
    o.visible_shadow=False
    o.visible_diffuse=False
    o.visible_glossy=False
    return o
ff=Path('/usr/share/fonts/truetype/dejavu')
fonts=[]
for nfont in ('DejaVuSans.ttf','DejaVuSans-Bold.ttf'):
    if (ff/nfont).is_file():
        f=bpy.data.fonts.load(str(ff/nfont))
        f.pack()
    else:f=bpy.data.fonts[0]
    fonts.append(f)
def texto(x,y,t,size,m,bold=False,cent=False):
    d=bpy.data.curves.new(t,'FONT')
    d.body=t
    d.font=fonts[int(bold)]
    d.size=size
    d.align_y='CENTER'
    d.align_x='CENTER' if cent else 'LEFT'
    o=addobj(t,d,marcas)
    o.location=nd@Vector((x,y,-7.5))
    o.rotation_euler=cam.rotation_euler.copy()
    d.materials.append(m)
    o.visible_shadow=False
    o.visible_diffuse=False
    o.visible_glossy=False
    return o
rect(-8,-5,8,5,papel,-30.)
texto(-6.87,3.72,'SEPÚLVEDA    /    EL PESO DEL AGUA                                        ESTUDIO DE TERRENO     ·     292662915',.225,acento,True)
texto(-6.87,3.20,'Subida El Salvador',.555,tinta,True)
texto(-6.87,2.77,'Cinco cambios de pendiente bajo el ábside. Superficie continua de prueba a escala real.',.255,gris)
rect(-6.87,2.535,6.87,2.548,tinta)
for t0 in ajuste['modelo']['centros_m']:
    dest=pt(t0,1.15)
    p=inv@vec2(dest,rayo(*dest))
    x=p.x
    texto(x,2.265,('%.2f m'%t0).replace('.',','),.238,tinta,True,True)
    y=p.y+.74
    rect(x-.008,y,x+.008,2.112,gris)
    rect(x-.057,y-.05,x+.057,y+.025,acento)
# Escala alineada con el ancho real del plano.
rect(-6.84,-2.116,-5.84,-2.09,tinta)
for i in [0,.5,1.]:
    rect(-6.84+i-.012,-2.155,-6.84+i+.012,-2.045,tinta)
texto(-5.71,-2.095,'1 m',.20,tinta,True)
texto(1.48,-2.095,'Distancias acumuladas desde el Teatro Bretón',.203,gris)
rect(-6.87,-2.396,6.87,-2.383,tinta)
for x,m,txt in [(-6.83,azul,'Baja la cota'),(-4.4,acento,'Sube la cota'),(-1.88,verde,'112 ecos simples'),(1.2,rojo,'5 ecos múltiples')]:
    rect(x,-2.802,x+.18,-2.642,m)
    texto(x+.256,-2.72,txt,.231,tinta,True)
texto(-6.83,-3.115,'El color compara cada triángulo con el terreno de 50 cm. La forma exacta de cada canto sigue pendiente de medición.',.212,gris)
texto(-6.83,-3.53,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es   ·   © Junta de Castilla y León · ITACyL   ·   Eje © OpenStreetMap ODbL 1.0',.185,gris)
texto(-6.83,-3.82,'Vuelo del 13/09/2025     /     Estudio del 14/12/2026     /     Blender     /     Perfil '+str(n)+'     /     Cantos pendientes de medición',.188,gris)
world=bpy.data.worlds.new('Luz de estudio')
sc.world=world
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.82,.91,1.,1.)
world.node_tree.nodes.get('Background').inputs[1].default_value=.64
sol=bpy.data.lights.new('Luz rasante','SUN')
sol.energy=2.35
sol.angle=math.radians(5.)
sun=addobj('Luz rasante',sol,luz)
sun.rotation_euler=(vec2(xx,.89)+vec2(yy)*.4).to_track_quat('Z','Y').to_euler()
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.getenv('MUESTRAS','22'))
sc.cycles.use_denoising=False
sc.cycles.max_bounces=2
sc.cycles.use_adaptive_sampling=False
sc.view_settings.view_transform='Standard'
sc.render.resolution_x=1800
sc.render.resolution_y=1012
sc.render.resolution_percentage=int(os.getenv('PORCENTAJE','100'))
sc.render.image_settings.file_format='PNG'
sc.render.filepath='//'+base+'.png'
sc.render.threads_mode='FIXED'
sc.render.threads=3
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/(base+'.blend')),compress=True)
if not os.getenv('SIN_RENDER'):
    bpy.ops.render.render(write_still=True)
(R/('Blender_'+str(n)+'.json')).write_text(json.dumps(dict(blender=bpy.app.version_string,unidad_m=1.,origen=[437250,4572050,900],
    datos=src.name,json_sha256=sha(src),glb_sha256=sha(R/(base+'.glb')),blend_sha256=sha(R/(base+'.blend')),
    vertices=len(vertices),triangulos=len(caras),normales_positivas=True,mediciones=mediciones,
    imagen=base+'.png',credito=sc['creditos']),ensure_ascii=False,indent=1)+'\n','utf8')
