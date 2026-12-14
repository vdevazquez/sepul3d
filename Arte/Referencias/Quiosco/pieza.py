"""Blender 4.3. Segmento de estudio previo al anuncio de obra. Sin catálogo ni colisión."""
import bpy,bmesh,math,json,hashlib
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
A=json.loads((base/'Ajuste.json').read_text(encoding='utf-8'))
prueba=json.loads((base/'Marcha.json').read_text(encoding='utf-8'))
terreno=base.parents[1]/'Nube'/'suelo2025.json'
def sha(ruta):return hashlib.sha256(ruta.read_bytes()).hexdigest()
assert sha(terreno)==A['sha256']['suelo2025']
assert prueba['datos_sha256']==sha(base/'Ajuste.json') and prueba['error_lectura_terreno_m']<.000005
Z=json.loads(terreno.read_text(encoding='utf-8'))
D=A['alternativas'][0]
u0,v0,w,h,d,m,z0,diag=D['escalera']
O=A['origen_xy_m'];T=A['t'];N=A['n']
U0,U1=A['secciones'][0]['u'],A['secciones'][-1]['u']
V0,V1=A['cara_exterior_m'],5.65
fondo=78.06
def xyz(u,v,z):return tuple(O[j]+T[j]*u+N[j]*v for j in (0,1))+(z,)
def uv(x,y,z):return tuple((x-O[0])*a[0]+(y-O[1])*a[1]for a in [T,N])+(z,)
def top(u):return z0+m*(u-u0)
def V(u):return v0+d*(u-u0)
def terreno_abajo(u):return top(u)-4*h
def cota(u,v):
    x,y,_=xyz(u,v,0.)
    a=(152.5-y)*2;b=(152.5+x)*2
    i=int(a);j=int(b);t=a-i;n=b-j
    if t+n<=1:return Z[i][j]*(1-t-n)+Z[i+1][j]*t+Z[i][j+1]*n
    return Z[i+1][j+1]*(t+n-1)+Z[i][j+1]*(1-t)+Z[i+1][j]*(1-n)
def plano(u,v):
    a,b,c=A['laser']['abc']
    return a*u+b*(v-4)+c

bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='España 5 · Hipótesis · Sin medición posterior'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
s.render.engine='CYCLES'
s.cycles.samples=22;s.cycles.use_denoising=False;s.cycles.max_bounces=4
s.render.resolution_x=1260;s.render.resolution_y=816;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_file_extension=True;s.render.threads_mode='FIXED';s.render.threads=2
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Estudio sin HDRI');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.15,.208,.255,1)
bg.inputs['Strength'].default_value=.44
s['alcance']='Corte u=1,2 a 6,2 m. Planos inferior y superior esquemáticos. Las dos testas son cortes gráficos.'
s['CRS']='ETRS89 UTM 30 N. Sumar [437250,4572050,900] m a las coordenadas locales.'
s['derechos']='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Dirección General del Catastro. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.'
s['referencia']=A['foto']['credito']+' '+A['foto']['url']
s['limites']='Ajuste.json y LEEME.md. Modelo de estudio. No incorporar al juego.'
s['alta_toma_m']=round(4*h,4)
def grupo(n):
    col=bpy.data.collections.new(n);s.collection.children.link(col)
    return col
g=grupo('01 · Peldaños probables · Anteriores al anuncio')
j=grupo('02 · Malla de juego · Corte exacto')
k=grupo('03 · Cota del juego en las tres secciones')
o=grupo('04 · Envolvente de pilar y encuadres')
def mat(name,hex,tinte=0):
    M=bpy.data.materials.new(name)
    M.use_nodes=True
    rgb=tuple((v/255)**2.2 for v in bytes.fromhex(hex))+(1.,)
    M.diffuse_color=rgb
    p=M.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgb
    p.inputs['Roughness'].default_value=.79
    if tinte:
        p.inputs['Emission Color'].default_value=rgb
        p.inputs['Emission Strength'].default_value=tinte
    return M
piedra=mat('Cantos de piedra · Color orientativo','e6b574')
losa=mat('Piso inferior · Losas claras sin despiece','dfc8a2')
alto=mat('Piso superior · Capa oscura sin despiece','767068')
lateral=mat('Plano de sección · Base convencional','674737')
corona=mat('Malla 2025 · Perfil','55e5ea',.88)
tapa=mat('Malla 2025 · Superior','507a89')
canto=mat('Malla 2025 · Sección','253e49')
apoyo=mat('Envolvente de obstáculo · Volumen recortado','958976')
def malla(nombre,col,vertices,caras,materiales,ids,radio=0,revisar=True):
    datos=bpy.data.meshes.new(nombre)
    datos.from_pydata(vertices,[],caras)
    datos.update()
    ob=bpy.data.objects.new(nombre,datos);col.objects.link(ob)
    for q in materiales:datos.materials.append(q)
    for i,f in enumerate(datos.polygons):f.material_index=ids[i]
    b=bmesh.new();b.from_mesh(datos)
    bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
    if revisar:
        assert all(e.is_manifold for e in b.edges),nombre
        assert b.calc_volume()>.00001
    b.to_mesh(datos);b.free()
    if radio:
        mod=ob.modifiers.new('Aristas suavizadas para lectura','BEVEL')
        mod.width=radio;mod.segments=3;mod.limit_method='ANGLE'
    return ob
def contorno(u):
    v=V(u);z=top(u)
    # Recortes horizontales. Platea esquemática hasta volver al plano LiDAR.
    vers=[(V0,fondo),(V0,z-4*h)]
    for i in [3,2,1,0]:
        vers.extend([(v-i*w,z-(i+1)*h),(v-i*w,z-i*h)])
    vers.extend([(v+.19,z),(V1,plano(u,V1)),(V1,fondo)])
    return [xyz(u,v,z)for v,z in vers]
pol=contorno(U0)+contorno(U1)
L=len(pol)//2
caras=[list(range(L)),list(range(L,2*L))]
caras.extend([[i,(i+1)%L,(i+1)%L+L,i+L]for i in range(L)])
pieza=malla('Cuatro contrahuellas · Muestra 5 m',g,pol,caras,
        [piedra,losa,alto,lateral],[3,3]+[3,1,0,0,0,0,0,0,0,0,2,3,3],.008)
pieza['hipotesis']='P26p bajo 0540 y bancos E1–E4. Huella y contrahuella comunes.'
pieza['ancho_m']=round(w,6);pieza['contrahuella_m']=round(h,6)
# Intersección de los triángulos reales de suelo2025 con el rectángulo de observación.
def cortar(q,e,lim,sign):
    if not q:return []
    res=[]
    for a,b in zip(q[-1:]+q[:-1],q):
        dentro_a=(a[e]-lim)*sign>=0;dentro_b=(b[e]-lim)*sign>=0
        if dentro_a!=dentro_b:
            k=(lim-a[e])/(b[e]-a[e])
            res.append(tuple(c+(d-c)*k for c,d in zip(a,b)))
        if dentro_b:res.append(b)
    return res
puntos={};planos=[];bordes={}
def ident(p):
    id=tuple(round(t,8)for t in p)
    return puntos.setdefault(id,len(puntos))
xmin,ymin=map(min,zip(*[xyz(u,v,0)[:2]for u in [U0,U1]for v in [V0,V1]]))
xmax,ymax=map(max,zip(*[xyz(u,v,0)[:2]for u in [U0,U1]for v in [V0,V1]]))
def vert(i,j):return uv(-152.5+j*.5,152.5-i*.5,Z[i][j])
for i in range(int((152.5-ymax)*2),1+int((152.5-ymin)*2)):
    for col in range(int((152.5+xmin)*2),1+int((152.5+xmax)*2)):
        a,b,c,e=[vert(i+di,col+dj)for di,dj in [(0,0),(1,0),(0,1),(1,1)]]
        for q in [[a,b,c],[e,c,b]]:
            for lado,borde,signo in [(0,U0,1),(0,U1,-1),(1,V0,1),(1,V1,-1)]:
                q=cortar(q,lado,borde,signo)
            if len(q)<3:continue
            ids=list(dict.fromkeys(ident(p) for p in q))
            if len(ids)<3:continue
            planos.append(ids)
            for l,r in zip(ids[-1:]+ids[:-1],ids):
                lado=(min(l,r),max(l,r))
                bordes[lado]=bordes.get(lado,0)+1
N0=len(puntos)
datos=[xyz(*p)for p in puntos]
datos.extend([xyz(u,v,fondo)for u,v,_ in puntos])
f=planos+[[i+N0 for i in p]for p in planos]+[[i,l,l+N0,i+N0]for (i,l),c in bordes.items()if c==1]
ob=malla('Juego · Triángulos de septiembre de 2025',j,datos,f,[tapa,canto],[0]*len(planos)+[1]*(len(f)-len(planos)))
area=sum(p.area*abs(p.normal[2])for p in ob.data.polygons if p.material_index==0)
assert abs(area-(U1-U0)*(V1-V0))<.001
maximo=max(abs(cota(u,v)-z)for u,v,z in puntos)
assert maximo<.00001
def linea(nombre,coordenadas):
    buf=bpy.data.curves.new(nombre,'CURVE');buf.dimensions='3D';buf.resolution_u=1
    buf.bevel_depth=.010;buf.bevel_resolution=2
    l=buf.splines.new('POLY');l.points.add(len(coordenadas)-1)
    for i,p in enumerate(coordenadas):l.points[i].co=(*p,1)
    objeto=bpy.data.objects.new(nombre,buf);k.objects.link(objeto)
    objeto.data.materials.append(corona)
    return objeto
for U in [U0,3.7,U1]:
    vectores=[xyz(U,v,cota(U,v))for v in [V0+(V1-V0)*r/200 for r in range(201)]]
    linea('Malla azul · u %.2f m'%U,vectores)
# Único pilar enteramente frente al corte. Altura recortada para ver el rellano.
i=1
q=A['pilares_uv'][i]
col=[xyz(u,v,fondo)for u,v in q]+[xyz(u,v,terreno_abajo(u))for u,v in q]+[xyz(u,v,terreno_abajo(u)+.72)for u,v in q]
malla('Apoyo 2 de España 5 · Envolvente recortada',o,col,
    [[0,1,2,3],[8,9,10,11]]+[[i+a,i+(a+1)%4,i+4+(a+1)%4,i+4+a]for i in (0,4)for a in range(4)],[apoyo,lateral],[1,0]+[1]*4+[0]*4,.007)
def camara(nom,co,dest,ortho=0):
    lente=bpy.data.cameras.new(nom)
    cam=bpy.data.objects.new(nom,lente);o.objects.link(cam)
    cam.location=co;cam.rotation_euler=(Vector(dest)-Vector(co)).to_track_quat('-Z','Y').to_euler()
    if ortho:lente.type='ORTHO';lente.ortho_scale=ortho
    lente.sensor_fit='HORIZONTAL';lente.sensor_width=36;lente.clip_start=.01;lente.clip_end=100.
    return cam
iso=camara('A · Sección axonométrica',xyz(10.6,-2.9,84.23),xyz(3.68,3.79,78.73),7.3)
ver=camara('B · Sección transversal',xyz(11,3.9,78.76),xyz(3.5,3.9,78.76),5.3)
x,y,z,az,el,bank,focal=D['camara']
opt=camara('C · Proyección P26p · 601 por 300', (x,y,z),xyz(0,3.4,79))
R=Matrix.Rotation(az,3,'Z')@Matrix.Rotation(bank,3,'Y')@Matrix.Rotation(el,3,'X')
opt.rotation_euler=(R@Matrix.Rotation(math.pi/2,3,'X')).to_euler()
opt.data.lens=focal*36/601
def luz(titulo,coord,potencia,color,tam):
    light=bpy.data.lights.new(titulo,'AREA');light.energy=potencia;light.color=color;light.shape='DISK';light.size=tam
    ob=bpy.data.objects.new(titulo,light);o.objects.link(ob)
    ob.location=coord;ob.rotation_euler=(Vector(xyz(3.7,3.9,78.6))-Vector(coord)).to_track_quat('-Z','Y').to_euler()
luz('Ventana',xyz(0.,1.,84.),770,(1,.94,.82),5.)
luz('Luz de lectura',xyz(8.5,5.8,83.),490,(.79,.87,1.),4.)
luz('Relleno',xyz(6.5,-2.1,80.),245,(1.,.95,.9),2.7)
bpy.context.view_layer.update()
def estado(variante,cam):
    s.camera=cam
    s.render.resolution_x,s.render.resolution_y=(1202,600)if cam==opt else(1260,816)
    for gr,visible in [(g,variante!='Juego'),(j,variante=='Juego'),(k,variante=='Cotejo')]:
        gr.hide_render=gr.hide_viewport=not visible
    bpy.context.view_layer.update()
def render(nombre,variante,cam):
    estado(variante,cam)
    s.render.filepath='//'+nombre+'.png'
    bpy.ops.render.render(write_still=True)
estado('Escalones',iso)
for area_ui in bpy.context.screen.areas:
    if area_ui.type=='VIEW_3D':
        area_ui.spaces.active.region_3d.view_perspective='CAMERA'
        area_ui.spaces.active.overlay.show_overlays=False
        area_ui.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//Escalones.png'
bpy.ops.wm.save_as_mainfile(filepath=str(base/'Seccion.blend'),compress=True)
estado('Escalones',opt)
control=[]
for u in [U0,3.7,5.,U1]:
    for i in range(4):
        q=xyz(u,V(u)-i*w,top(u)-i*h)
        a=world_to_camera_view(s,opt,Vector(q))
        ctrl=R.inverted()@(Vector(q)-opt.location)
        esperado=(300.5+focal*ctrl.x/ctrl.y,150-focal*ctrl.z/ctrl.y)
        control.append(math.dist((a.x*601,(1-a.y)*300),esperado))
assert max(control)<.025
ficha=dict(estado='Estudio sin integrar',blender=bpy.app.version_string,sha256_Ajuste=sha(base/'Ajuste.json'),
    sha256_suelo=sha(terreno),area_m2=round(area,6),control_malla_juego_nodos=N0,
    maximo_terreno_m=maximo,controles_camara=len(control),maximo_camara_px=max(control),
    huella_m=w,contrahuella_m=h,escalones=4,base_corte_grafico=fondo)
(base/'Comprobacion.json').write_text(json.dumps(ficha,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(ficha)
if '--vistas'in sys.argv:
    for cambio in ['Escalones','Cotejo','Juego']:
        render(cambio,cambio,iso)
    render('P26p','Escalones',opt)
