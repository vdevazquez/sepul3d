"""Útiles de taller para siluetas de ensayo. Blender 4.3.2, EPSG:25830 trasladado. Sin texturas externas."""
from pathlib import Path
import bpy,bmesh,json,random,math,sys,os
from math import cos,sin,pi,tau,sqrt,radians
from mathutils import Vector
root=Path(__file__).resolve().parent
src=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else root.parents[1]/'BaseOriginal'
def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
parts=read(src/'Base_Sepulveda/Volumenes_Catastro.json')
mdt=read(src/'Base_Sepulveda/MDT05.json')
def ground(x,y):
    i,j=(747.5-y)/5,(747.5+x)/5
    a,b=int(i),int(j)
    u,v=i-a,j-b
    return (1-u)*((1-v)*mdt[a][b]+v*mdt[a][b+1])+u*((1-v)*mdt[a+1][b]+v*mdt[a+1][b+1])-900
def col(hex,modifier=1.):
    return tuple(min(1,v*modifier) for v in tuple((int(hex[i:i+2],16)/255.)**2.2 for i in [0,2,4]))+(1,)
def scale(c,f):return tuple(min(1,x*f) for x in c[:3])+(1,)
class Model:
    def __init__(self,name,center,ref):
        self.name=name
        self.center=Vector(center)
        self.mesh={}
        self.reference=ref
        self.r=random.Random(1027)
        self.objs=[]
        self.map=lambda v:Vector(v)
    def prism(self,P,Q,color,tag='Piedra',mapper=None):
        """Dos contornos homólogos en cualquier orientación. Se recalculan normales tras cerrar."""
        trans=mapper or self.map
        verts,faces,colors=self.mesh.setdefault(tag,([],[],[]))
        start=len(verts);L=len(P)
        assert len(Q)==L and L>2
        verts.extend([Vector(trans(p))-self.center for p in list(P)+list(Q)])
        faces.append(list(range(start,start+L))[::-1])
        faces.append(list(range(start+L,start+2*L)))
        for k in range(L):
            a=start+k;b=start+(k+1)%L
            faces.append([a,b,b+L,a+L])
        colors.extend([color]*(2*L))
    def envelope(self,data,lower,wall,tile):
        # Los dos sólidos cerrados se mantienen separados para que las aristas
        # de alero puedan editarse y asignarse a materiales distintos.
        for top,tag,tint in [(False,'Piedra',wall),(True,'Teja',tile)]:
            verts,faces,colors=self.mesh.setdefault(tag,([],[],[]))
            n=len(data['puntos']);start=len(verts)
            for hi in [False,True]:
                for x,y,z in data['puntos']:
                    h=(z if hi else z-.09) if top else (z-.09 if hi else lower)
                    verts.append(Vector((x,y,h))-self.center)
                    colors.append(tint)
            for f in data['tri']:
                faces.append([start+i for i in reversed(f)])
                faces.append([start+i+n for i in f])
            for a,b in data['limite']:
                faces.append([start+i for i in (a,b,b+n,a+n)])
    def plate(self,poly,y0,y1,color,tag='Piedra',mapper=None):
        self.prism([(x,y0,z) for x,z in poly],[(x,y1,z) for x,z in poly],color,tag,mapper)
    def box(self,x0,x1,y0,y1,z0,z1,color,tag='Piedra',mapper=None):
        assert min(abs(x1-x0),abs(y1-y0),abs(z1-z0))>1.e-6
        self.plate([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,color,tag,mapper)
    def cyl(self,a,b,r,color,tag='Metal',res=8,r2=None,mapper=None):
        trans=mapper or self.map
        a,b=Vector(trans(a)),Vector(trans(b))
        d=(b-a).normalized()
        u=d.orthogonal().normalized()
        v=d.cross(u)
        ring=[u*cos(tau*i/res)+v*sin(tau*i/res) for i in range(res)]
        self.prism([a+r*q for q in ring],[b+(r if r2 is None else r2)*q for q in ring],color,tag,Vector)
    def pipe(self,path,r,color,tag='Metal',res=8,mapper=None):
        for a,b in zip(path,path[1:]):self.cyl(a,b,r,color,tag,res,mapper=mapper)
    def sphere(self,center,r,color,tag='Piedra',n=10,k=6,mapper=None):
        origin=Vector((mapper or self.map)(center))
        def ring(j):
            a=pi*(j/k-.5)
            return [origin+Vector((cos(tau*i/n)*r*max(.007,cos(a)),sin(tau*i/n)*r*max(.007,cos(a)),r*sin(a))) for i in range(n)]
        for j in range(k):self.prism(ring(j),ring(j+1),color,tag,Vector)
    def finish(self,c):
        for name,(verts,faces,colors) in self.mesh.items():
            mesh=bpy.data.meshes.new(self.name+' · '+name)
            mesh.from_pydata(verts,[],faces);mesh.update()
            bm=bmesh.new();bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            assert all(e.is_manifold for e in bm.edges)
            assert all(f.calc_area()>1.e-10 for f in bm.faces)
            bm.to_mesh(mesh)
            bm.free()
            att=mesh.color_attributes.new(name='Cal',type='FLOAT_COLOR',domain='POINT')
            for i,v in enumerate(colors):att.data[i].color=v
            mesh.color_attributes.active_color=att
            uv=mesh.uv_layers.new(name='Escala métrica')
            for f in mesh.polygons:
                n=f.normal
                u=Vector((1,0,0)) if abs(n.z)>.999 else Vector((-n.y,n.x,0)).normalized()
                v=n.cross(u)
                for j in f.loop_indices:
                    p=mesh.vertices[mesh.loops[j].vertex_index].co
                    uv.data[j].uv=(u.dot(p),v.dot(p))
            m=bpy.data.materials.new(name+' · '+self.name)
            m.use_nodes=True;m.diffuse_color=colors[0]
            bs=m.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Roughness'].default_value={'Metal':.45,'Cristal':.2,'Madera':.76}.get(name,.9)
            bs.inputs['Metallic'].default_value=.55 if name=='Metal' else 0
            attr=m.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='Cal'
            m.node_tree.links.new(attr.outputs["Color"],bs.inputs["Base Color"])
            o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o);o.data.materials.append(m)
            o.location=self.center
            o['origen_E_N_Z']='437250, 4572050, 900 m · EPSG:25830'
            o['estado']='Ensayo provisional según referencia. Sin mediciones de campo.'
            o['referencia']=self.reference
            self.objs.append(o)
    def export(self):
        bpy.ops.object.select_all(action='DESELECT')
        for o in self.objs:o.select_set(True)
        bpy.context.view_layer.objects.active=self.objs[0]
        bpy.ops.export_scene.gltf(filepath=str(root/(self.name+'.glb')),export_format='GLB',use_selection=True,
            export_yup=True,export_animations=False,export_cameras=False,export_lights=False,
            export_extras=True,export_vertex_color='ACTIVE',export_normals=True,export_texcoords=True,
            export_copyright='Ensayo de SEPÚLVEDA · DGC 40227, IGN MDT05 CC BY 4.0. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Referencias y licencias en Docs/Fuentes.md.')
        path=root/(self.name+'.glb')
        import struct
        data=path.read_bytes()
        length=struct.unpack_from('<I',data,12)[0]
        gltf=json.loads(data[20:20+length])
        prim=[p for m in gltf['meshes'] for p in m['primitives']]
        assert all({'POSITION','NORMAL','TEXCOORD_0','COLOR_0'}<=p['attributes'].keys() for p in prim)
        sizes={'triangulos':sum(gltf['accessors'][p['indices']]['count']//3 for p in prim),'primitivas':len(prim),'bytes':len(data)}
        print(self.name,sizes)
        return sizes
def setup(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name=name;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s['aviso']='Laboratorio de investigación · fotointerpretación sin levantamiento. No corresponde a una réplica validada.'
    s['créditos']='Dirección General del Catastro 40227 · IGN MDT05 CC BY 4.0 · © colaboradores de OpenStreetMap ODbL 1.0 · ver Geometria.md'
    c=bpy.data.collections.new('01 · Modelo provisional')
    s.collection.children.link(c)
    light=bpy.data.collections.new('02 · Ensayo de luz')
    s.collection.children.link(light)
    w=bpy.data.worlds.new('Fondo frío')
    s.world=w;w.use_nodes=True
    w.node_tree.nodes.get('Background').inputs['Color'].default_value=(.78,.837,.95,1)
    w.node_tree.nodes.get('Background').inputs['Strength'].default_value=.70
    data=bpy.data.lights.new('Octubre · 10 h solares','SUN')
    data.energy=3.65; data.angle=radians(2.2);data.color=(1,.876,.709)
    lamp=bpy.data.objects.new(data.name,data);light.objects.link(lamp)
    solar=radians(-30);lat=radians(41.297);dec=radians(-9.45)
    v=Vector((-cos(dec)*sin(solar),cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(solar),sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(solar)))
    lamp.location=v*90;lamp.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    s.render.engine='CYCLES';s.cycles.samples=36
    s.cycles.use_denoising=False;s.cycles.max_bounces=3
    s.render.resolution_x=1024;s.render.resolution_y=1180;s.render.resolution_percentage=100
    s.render.threads_mode='FIXED';s.render.threads=1
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    bpy.context.preferences.filepaths.save_version=0
    return s,c,light
def camera(s,c,eye,target,lens=45):
    data=bpy.data.cameras.new("Lectura de silueta")
    data.lens=lens;data.sensor_width=36;data.clip_start=.025;data.clip_end=3500
    cam=bpy.data.objects.new(data.name,data);c.objects.link(cam)
    cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    s.camera=cam
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.region_3d.view_distance=math.dist(eye,target)
                v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
                v.region_3d.view_location=target
                v.overlay.show_floor=False;v.overlay.show_extras=False
                v.shading.color_type='VERTEX'
    return cam
def floor2025(s,c,loc,size):
    x,y=loc
    assert abs(x)+size<152.5 and abs(y)+size<152.5
    data=read(Path(__file__).parent.parent/'Nube'/'suelo2025.json')
    z=[]
    for j in range(-2*size,2*size+1):
        for i in range(-2*size,2*size+1):
            X=x+i*.5;Y=y+j*.5
            z.append((X,Y,data[round((152.5-Y)*2)][round((152.5+X)*2)]))
    n=size*4+1
    # Aquí las filas crecen hacia el norte. k es el vértice SO y k+n+1 el NE.
    mesh=bpy.data.meshes.new('LiDAR 2025 · interpolación en malla de 50 cm')
    mesh.from_pydata(z,[],[f for k in range(n*(n-1)) if k%n!=n-1 for f in [(k+n,k,k+n+1),(k,k+1,k+n+1)]]);mesh.update()
    o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o)
    m=bpy.data.materials.new('Soporte gris');m.diffuse_color=(.315,.338,.365,1);mesh.materials.append(m)
    for p in mesh.polygons:p.use_smooth=True
    s['créditos_LiDAR']=read(Path(__file__).parent/'Techos'/'singulares.json')['credito']
def floor(s,c,loc,size):
    x,y=loc
    z=[]
    for j in range(-size,size+1):
        for i in range(-size,size+1):
            X=x+i;Y=y+j
            z.append((X,Y,ground(X,Y)))
    n=size*2+1
    mesh=bpy.data.meshes.new('MDT05 · interpolación bilineal')
    mesh.from_pydata(z,[],[(k,k+1,k+n+1,k+n) for k in range(n*(n-1)) if k%n!=n-1]);mesh.update()
    o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o)
    m=bpy.data.materials.new('Soporte gris');m.diffuse_color=(.315,.338,.365,1);mesh.materials.append(m)
    for p in mesh.polygons:p.use_smooth=True
def write(s,M,info):
    M.finish(bpy.data.collections['01 · Modelo provisional'])
    info['malla']=M.export()
    (root/(M.name+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(root/(M.name+'.blend')),compress=True)
    if os.getenv('RENDER'):
        s.cycles.samples=int(os.getenv("MUESTRAS",4))
        s.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
        s.render.filepath=str(root/'Capturas'/(M.name+'.png'))
        bpy.ops.render.render(write_still=True)
