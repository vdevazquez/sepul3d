"""Copia Blender de la rasante ensayada. Todo queda en la carpeta del script."""
import bpy,bmesh,os,sys,json,hashlib,numpy as np,gzip,csv,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parent
S=Path(os.getenv('S',R.parent))
PL=S/'Planeamiento';PA=S/'Frentes/Bordes/Pavimento'
def leer(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def guardar(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n')
r=leer(R/'Visible.json');c=leer(R/'Prueba_visible.json');a=leer(R/'Respaldo.json')
p=leer(PL/'Perfil_2.json');q=leer(PA/'Texturas.json');e=leer(S/'medicion_desembarco.json')
assert c['sha256']==sha(R/'Visible.json')and c['partida']==sha(PL/'Perfil_2.json')and c['apoyos']==sha(R/'Respaldo.json')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.name='El Salvador · tabicas con apoyo parcial'
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
sc['observacion']=c['aviso'];sc['origen_EPSG25830']=[437250.,4572050.,900.]
sc['procedencia']=q['procedencia'];sc['referencia']=c['partida'];sc['prueba']=c['sha256']
def grupo(nombre,oculto=False):
    u=bpy.data.collections.new(nombre);sc.collection.children.link(u)
    u.hide_render=u.hide_viewport=oculto;return u
geo=grupo('01 · Óptica de prueba · caras documentadas')
old=grupo('02 · Referencia de marcha · ocultar 01 al comparar',True)
ecos=grupo('03 · Muestras de suelo utilizadas',True)
art=grupo('04 · Iluminación y cámaras')
def linear(ob):
    rgb=[i/255. for i in bytes.fromhex(ob)]
    return tuple(t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4 for t in rgb)+(1.,)
def mat(nombre,color):
    m=bpy.data.materials.new(nombre);m.diffuse_color=linear(color);m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.88
    return m,bs
firme,bs=mat('ES01 · textura métrica','916f52')
frente,bt=mat('Canto de prueba · continuidad sin comprobar','a89a85')
marcas,bc=mat('Apoyos · marcas de 19 mm','da5d31')
def imagen(campo):
    f=PA/q[campo]['archivo'];assert sha(f)==q[campo]['sha256']
    im=bpy.data.images.load(str(f));im.colorspace_settings.name='Non-Color'if campo=='altura'else'sRGB'
    im.pack();tex=firme.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=im;tex.location=(-590,90 if campo=='rgb'else -310)
    return tex.outputs['Color']
firme.node_tree.links.new(imagen('rgb'),bs.inputs['Base Color'])
bump=firme.node_tree.nodes.new('ShaderNodeBump');bump.location=(-235,-270);bump.inputs['Distance'].default_value=.001*q['altura']['escala_mm']
bump.inputs['Strength'].default_value=.78
firme.node_tree.links.new(imagen('altura'),bump.inputs['Height'])
firme.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
Q=np.array(q['uv_blender_desde_abajo'])
T=np.array(e['direccion_ascendente']);N=np.array(e['normal_positiva']);O=np.array(e['extremo']);L=e['longitud_eje_m']
def obj(name,v,f,g,mat):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
    for a in mat:m.materials.append(a)
    o=bpy.data.objects.new(name,m);g.objects.link(o)
    return o
def crear(z,g,name):
    o=obj(name,z['vertices'],[f[:3]for f in z['triangulos']],g,[firme,frente]);m=o.data
    uv=m.uv_layers.new(name='UVMap');n=0;err=0.
    for t,w in zip(m.polygons,z['triangulos']):
        t.material_index=w[3]
        vertical=t.material_index==1
        if vertical:n+=1
        for k in t.loop_indices:
            x,y,h=m.vertices[m.loops[k].vertex_index].co
            # En las caras de piedra la segunda coordenada mide la altura.
            if vertical: u=(float((np.array([x,y])-O)@N),float(h-100))
            else:u=Q@np.array([x,y,1.])
            uv.data[k].uv=u
            if not vertical:
                err=max(err,abs(float(u[0])-uv.data[k].uv.x)*q['ancho_px'],abs(float(u[1])-uv.data[k].uv.y)*q['alto_px'])
    m.update();bm=bmesh.new();bm.from_mesh(m)
    control=dict(vertices=len(m.vertices),caras=len(m.polygons),uv=len(uv.data),verticales=n,bordes=sum(v.is_boundary for v in bm.edges),
        defectos=sum(not v.is_manifold and not v.is_boundary for v in bm.edges),orientacion=sum(v.is_manifold and not v.is_contiguous for v in bm.edges),
        area_minima=float(min(f.calc_area()for f in bm.faces)),error_uv_px=float(err))
    assert control['defectos']==0 and control['orientacion']==0 and control['bordes']==70 and control['area_minima']>0.
    bm.free()
    return o,BVHTree.FromPolygons([v.co for v in m.vertices],[v.vertices for v in m.polygons],all_triangles=True),control
x,bvh,info=crear(r,geo,'Tabicas · prueba')
y,base,ref=crear(p,old,'Perfil 2 · referencia')
x['nota']='Caras ópticas parciales. Las transiciones en sus dos extremos son cierres numéricos.'
y['nota']='Altura actual del controlador. No representa el tamaño geométrico de una contrahuella.'
def apoyo(arb,xy):
    hit=arb.ray_cast(Vector((xy[0],xy[1],115.)),Vector((0.,0.,-1.)),20.)[0]
    return hit.z if hit is not None else None
with gzip.open(PL/'Suelo.csv.gz','rt',encoding='utf8')as f:
    v=np.loadtxt(f,delimiter=';')
sel=v[a['indice_estimacion'],:3]
ov=bpy.data.meshes.new('Marcas de apoyo de 2025')
bm=bmesh.new()
for pt in sel:
    k=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.019)
    bmesh.ops.translate(bm,verts=k['verts'],vec=Vector(pt))
bm.to_mesh(ov);bm.free()
oa=bpy.data.objects.new('Ecos C2 en el ajuste inicial',ov);ov.materials.append(marcas);ecos.objects.link(oa)
def comparar(arb):
    z=np.array([apoyo(arb,p)for p in sel],float);assert np.isfinite(z).sum()==111
    ok=np.isfinite(z);d=z[ok]-sel[ok,2]
    return dict(n=len(d),fuera=int((~ok).sum()),rms=float(np.mean(d*d)**.5),mediana=float(np.median(abs(d))),maximo=float(np.max(abs(d))))
info['muestras']=comparar(bvh);ref['muestras']=comparar(base)
def xy(s,d):return O+T*(s-L)+N*d
def enfocar(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def camara(ident,origen,objetivo,lente):
    ci=bpy.data.cameras.new(ident);ci.lens=lente;ci.sensor_width=36.;ci.clip_start=.02
    o=bpy.data.objects.new(ident,ci);art.objects.link(o);o.location=origen;enfocar(o,objetivo)
    return o
def eye(s,d,altura=1.65):
    p=xy(s,d);z=apoyo(base,p);assert z is not None,(s,d,p)
    return tuple([*p,z+altura])
cams=[]
for s,d,tar in [(77.64,1.34,80.75),(81.33,1.50,84.40),(87.40,1.35,84.35)]:
    ojo=eye(s,d);objeto=eye(tar,1.08,.0)
    cams.append(camara('S %.2f · ojo 1,65 m'%s,ojo,objeto,22.))
cams.append(camara('Oblicua general',tuple([*xy(79.,-4.4),107.6]),eye(82.52,1.15,.0),27.))
cams.append(camara('Detalle bajo',eye(77.69,1.78,.31),eye(79.24,1.14,.02),31.))
sc.camera=cams[-1]
world=bpy.data.worlds.new('Estudio de geometría');world.use_nodes=True;sc.world=world
world.node_tree.nodes['Background'].inputs['Color'].default_value=linear('e5eaf3')
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.88
sun=bpy.data.lights.new('Sol de lectura','SUN');sun.energy=3.1;sun.angle=math.radians(5)
l=bpy.data.objects.new('Luz lateral de prueba',sun);art.objects.link(l)
l.location=tuple([*xy(87.,-2.),111.]);enfocar(l,eye(82.,1.1,.0))
sc.render.engine='CYCLES';sc.render.resolution_x=1280;sc.render.resolution_y=740;sc.render.resolution_percentage=100
sc.render.threads_mode='FIXED';sc.render.threads=1;sc.cycles.samples=6;sc.cycles.use_denoising=False
txt=bpy.data.texts.new('Uso y referencias');txt.write(c['aviso']+'\n'+q['procedencia']+'\nLa textura se aplica al recorte para leer la forma. Su máscara de juego no se amplía. Las esquinas en d son límites de apoyo, ajenas al remate de los bordillos.\n01 es el ensayo. 02 es Perfil_2. Alternar solo una de esas colecciones. 03 muestra centros de los retornos del vuelo.')
out=R/'Tabicas.blend';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)
bpy.ops.object.select_all(action='DESELECT');x.select_set(True);bpy.context.view_layer.objects.active=x
# Mantener un GLB de estudio ligado al material, no se incluye la maqueta de marcha.
gu=R/'Tabicas.glb'
bpy.ops.export_scene.gltf(filepath=str(gu),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,
    export_lights=False,export_cameras=False,export_normals=True,export_texcoords=True,export_extras=True,
    export_copyright=q['procedencia'])
d=dict(blender=bpy.app.version_string,original=ref,ensayo=info,sha256_malla=c['sha256'],archivos={f.name:dict(sha256=sha(f),bytes=f.stat().st_size)for f in [out,gu]},
        camaras={t.name:dict(xyz=list(t.location),lente=t.data.lens)for t in cams},textura=sha(PA/'Texturas.json'))
guardar(R/'Control_blender.json',d)
print('Control de ensayo',info)
if os.getenv('DIBUJAR')=='1':
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    for i in [4,0,1,3]:
        for ver in ['ensayo','anterior']if i in (0,4)else ['ensayo']:
            geo.hide_render=ver=='anterior';old.hide_render=not geo.hide_render
            sc.camera=cams[i]
            sc.render.filepath=str(R/f'Camara{i+1}_{ver}.png')
            bpy.ops.render.render(write_still=True)
