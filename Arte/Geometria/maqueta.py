"""Escenas de trabajo separadas. Abrir la copia exacta de Sepulveda.blend. Pasar -- CARPETA_ORIGINAL."""
import bpy, math, sys, json, os, collections
from pathlib import Path
from mathutils import Vector
from math import sin,cos,asin,radians,degrees
root=Path(__file__).resolve().parent
base=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else root.parents[1]/'BaseOriginal'
def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
ref=bpy.context.scene
ref.name='00 · Referencia original'
ref.use_fake_user=True
mdt=read(base/'Base_Sepulveda/MDT05.json')
roads={r[-1]:r[2] for r in read(base/'Base_Sepulveda/Calles_OSM.json')}
path=roads['292739224']+roads['32451203'][1:]+roads['32451172'][1:]+roads['31729919'][1:6]
up=roads['292662915'][::-1]
def height(x,y):
    i,j=[min(298.9999,max(0,t)) for t in ((747.5-y)/5,(747.5+x)/5)]
    a,b=int(i),int(j)
    u,v=i-a,j-b
    return (1-u)*((1-v)*mdt[a][b]+v*mdt[a][b+1])+u*((1-v)*mdt[a+1][b]+v*mdt[a+1][b+1])-900
def collection(s,n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
def new_object(c,n,d):
    o=bpy.data.objects.new(n,d); c.objects.link(o);return o
def mat(n,col,emm=0):
    m=bpy.data.materials.new(n)
    m.diffuse_color=(*col,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Roughness'].default_value=.84
    if emm:
        p.inputs['Emission Color'].default_value=(*col,1)
        p.inputs['Emission Strength'].default_value=emm
    return m
def setmat(o,m):
    o.data.materials.clear();o.data.materials.append(m)
ground=mat('Arcilla gris · MDT05',(.34,.355,.34))
clay=mat('Escayola · sin verificar',(.77,.71,.61))
gate=mat('Conflicto · comprobar paso',(.68,.24,.14))
course=mat('Eje · Trigo a Museo',(.02,.26,.31),.2)
ascent=mat('Eje · Subida',(.82,.225,.06),.35)
wire=mat('Cota de ensayo',(.92,.56,.04),.2)
shade=mat('Escala de comprobación',(.07,.105,.116))
world=bpy.data.worlds.new('Bóveda de estudio')
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.73,.84,1,1)
bg.inputs['Strength'].default_value=.79
def scene(n):
    s=bpy.data.scenes.new(n)
    s.use_fake_user=True
    s.unit_settings.system='METRIC'
    s.unit_settings.scale_length=1
    s['origen_E_N_Z']=ref['origen_E_N_Z']
    s['creditos']=ref['creditos']+' · Derivado PNOA MA 2023 CC BY 4.0 scne.es'
    s['advertencia']='Estudio de masas. Ninguna fachada se ha dado por terminada.'
    s.world=world
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=48
    s.cycles.use_denoising=False
    s.cycles.max_bounces=3
    s.cycles.diffuse_bounces=2
    s.render.threads_mode='FIXED'
    s.render.threads=1
    s.render.resolution_x=1440;s.render.resolution_y=1000;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    bpy.context.window.scene=s
    return s
def sun(c,h):
    # 15 octubre aprox., hora solar aparente local.
    phi=radians(41.297); d=radians(-9.45); H=radians((h-12)*15)
    vec=Vector((-cos(d)*sin(H),cos(phi)*sin(d)-sin(phi)*cos(d)*cos(H),sin(phi)*sin(d)+cos(phi)*cos(d)*cos(H)))
    d=bpy.data.lights.new(f'Sol · 15 octubre · {h} h solares','SUN')
    d.energy=3.45;d.color=(1,.873,.68);d.angle=radians(1.7)
    o=new_object(c,d.name,d)
    o.location=vec*600
    o.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
    o['altura_solar_grados']=degrees(asin(vec.z))
    return o
def cam(c,n,eye,target,size=0,lens=35):
    d=bpy.data.cameras.new(n)
    d.lens=lens; d.sensor_width=36;d.clip_start=.025;d.clip_end=3500
    if size: d.type='ORTHO';d.ortho_scale=size
    o=new_object(c,n,d);o.location=eye
    o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return o
def line(c,n,points,material,r=.13):
    d=bpy.data.curves.new(n,'CURVE')
    d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;d.use_fill_caps=True
    sp=d.splines.new('POLY')
    sp.points.add(len(points)-1)
    for p,q in zip(sp.points,points):p.co=(*q,1)
    o=new_object(c,n,d)
    setmat(o,material)
    o.visible_shadow=False
    return o
def track(c,n,pts,material):
    P=[]
    for a,b in zip(pts,pts[1:]):
        nn=max(1,math.ceil(math.dist(a,b)/.8))
        for i in range(nn):
            x,y=[u+(v-u)*i/nn for u,v in zip(a,b)]
            P.append((x,y,height(x,y)+.41))
    x,y=pts[-1]
    P.append((x,y,height(x,y)+.41))
    return line(c,n,P,material,.29)
def metricuv(o):
    mesh=o.data
    uv=mesh.uv_layers.new(name='Metros · 1 repetición por m')
    for f in mesh.polygons:
        n=f.normal
        axis=Vector((-n.y,n.x,0)).normalized()
        for i in f.loop_indices:
            p=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=p.xy if abs(n.z)>.8 else (axis.dot(p),p.z)
study=scene('01 · Estudio de masas')
terrain=collection(study,'A · Relieve neutro')
blocks=collection(study,'B · Volúmenes para revisión')
axis=collection(study,'C · Ejes de análisis, sin vía construida')
views=collection(study,'D · Cámaras y luz')
corr=collection(study,'E · Correcciones verificadas (vacía)')
for o in sorted(ref.objects,key=lambda o:o.name):
    if o.type!='MESH':continue
    tile='plantas' not in o
    q=new_object(terrain if tile else blocks, 'Estudio_'+o.name[:10],o.data.copy())
    q.matrix_world=o.matrix_world.copy()
    q['referencia']=o.name
    if tile:setmat(q,ground);continue
    q['plantas_estimadas']=o['plantas']
    q['validacion']='Solo huella · sin levantamiento'
    q['clave']=o.name[:10]
    setmat(q,gate if q['clave']=='Parte_0591' else clay)
    metricuv(q)
track(axis,'Ruta blanca del visor · 187 m aprox.',path,course)
track(axis,'OSM 292662915 · solo eje',up,ascent)
sun(views,10.15)
overview=cam(views,'01 · Cruce de ejes', (224,-199,452),(13,19,83),212)
north=cam(views,'02 · Norte UTM', (10,22,400),(10,22,80),237)
detail=cam(views,'03 · Azogue · conflicto original', (66,70,146),(0,75,81),48)
stairs=cam(views,'04 · Subida · eje sin peldañeado', (-56,-90,300),(-21,20,95),126)
trigo=cam(views,'05 · Trigo y Plaza de España', (106,-108,183),(42,-27,80),104)
study.camera=overview
# Escena de laboratorio. No se toca ninguna parte catastral de las otras escenas.
lab=scene('02 · Laboratorio separado')
lab['advertencia']='Recorte RECTANGULAR sin valor arquitectónico. Solo para colisión.'
L=collection(lab,'Laboratorio · sección provisional')
sun(L,9.5)
r=read(root/'azogue_tri.json')
points={tuple(p):i for i,p in enumerate(dict.fromkeys(tuple(p) for t in r for p in t))}
m=bpy.data.meshes.new('Abertura para ensayo')
pivot=Vector((.33,75.5,read(root/'volumenes.json')[591][0]))
m.from_pydata([Vector(p)-pivot for p in points],[],[[points[tuple(p)] for p in t] for t in r]);m.update()
g=new_object(L,'Lab_0591 · gálibo de ensayo',m)
g.location=pivot
g['ancho_provisional_m']=2.1;g['z_dintel_local_m']=80.48;g['desplazamiento_sobre_normal_osm_m']=1.13
g['verificacion']='Pendiente de medida. No integrar en réplica.'
setmat(g,clay);metricuv(g)
# Recorte exactamente sobre nodos de MDT05, superficie original sin nivelación.
def crop(c,n,x0,x1,y0,y1,material):
    vx=[a*5-747.5 for a in range(300) if x0<=a*5-747.5<=x1]
    vy=[747.5-a*5 for a in range(300) if y0<=747.5-a*5<=y1]
    pts=[(x,y,height(x,y)) for y in vy for x in vx]
    N=len(vx)
    mesh=bpy.data.meshes.new(n)
    mesh.from_pydata(pts,[],[(k,k+N,k+N+1,k+1) for k in range(len(pts)-N) if k%N!=N-1]);mesh.update()
    o=new_object(c,n,mesh);setmat(o,material);metricuv(o)
    return o
floor=crop(L,'MDT · muestra original',-10,10,66,85,ground)
a,b=map(Vector,roads['31729919'][1:3])
d=(b-a).normalized()
u=Vector((-d.y,d.x))
off=Vector((.33,75.5))
origin=a+d*(off-a).dot(d)
cpt=origin-d*3.48+u*1.13
v=Vector((*cpt,height(*cpt)))
# Escala 1,65 m abstracta, sin pretensiones de anatomía final.
def refpiece(n,p,r,mat):
    import bmesh
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
    for q in bm.verts:q.co=Vector([a*b for a,b in zip(q.co,r)])
    mesh=bpy.data.meshes.new(n)
    bm.to_mesh(mesh);bm.free()
    o=new_object(L,n,mesh);o.location=p;setmat(o,mat)
    return o
for name,h,r in [('Cabeza',1.535,(.095,.095,.115)),('Tronco',1.089,(.164,.229,.355))]:
    refpiece(name,v+Vector((0,0,h)),r,shade)
for i in [-1,1]:
    refpiece('Pierna',v+Vector((0,i*.099,.425)),(.072,.083,.425),shade)
    refpiece('Brazo',v+Vector((0,i*.234,1.08)),(.061,.061,.291),shade)
p=v+Vector((0,-.55,0))
line(L,'Escala de 1,65 m',[p,p+Vector((0,0,1.65))],wire,.021)
for h in (0,1.65):line(L,'Cota de escala',[p+Vector((0,a,h)) for a in (-.12,.12)],wire,.022)
lab.camera=cam(L,'06 · Abertura técnica', (14,69,84.6),(.6,74.4,81.7),17)
bpy.context.window.scene=study
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.clip_end=10000;v.region_3d.view_distance=148
            v.region_3d.view_location=(14,20,82);v.shading.color_type='MATERIAL'
            v.region_3d.view_rotation=overview.rotation_euler.to_quaternion()
            v.overlay.show_floor=False;v.overlay.show_extras=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/os.environ.get('SEPULVEDA_ESTUDIO','Estudio_Sepulveda.blend')),compress=True)
