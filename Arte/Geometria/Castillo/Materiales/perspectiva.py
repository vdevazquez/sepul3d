"""Repite los recortes de los torreones con la óptica calibrada de 2025 en Blender.

Las imágenes originales no se leen en Blender. Los rectángulos y la lente
proceden del control de fotos anterior. Se mantiene la potencia y el cielo.
"""
from pathlib import Path
import bpy,math,sys,os,json,hashlib
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view

D=Path(__file__).resolve().parent
G=D.parents[1]
salida=Path(os.environ.get('PERSPECTIVA',D/'Perspectiva'))
salida.mkdir(parents=True,exist_ok=True)
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
sys.dont_write_bytecode=True
doc=leer(D.parent/'Mirada/Proyeccion.json')
ref=doc['mediciones']['2025']['lecturas']['foto']
base=leer(D.parent/'Portal1/Lectura.json')['fotos']['castillo']
observaciones=leer(D/'Observacion.json')['fotos']['castillo']
assert base['original_sha256']==observaciones['sha256']
vistas=leer(D/'Vistas.json')
x,y,z,pan,pitch,roll,focal,dx,dy=ref['pose']
sx=base['original_px'][0]/ref['ancho']
sy=base['original_px'][1]/ref['alto']
cajas={'torreon_central':(825,630,1055,1305),'torreon_derecho':(1730,807,1949,1241)}
ficheros=['perspectiva.py','vistas.py','Vistas.json','Observacion.json','../Mirada/Proyeccion.json','../Portal1/Lectura.json']
informe={'sha256':{k:sha(D/k)for k in ficheros},
  'lectura':'Dos recortes ampliados con la cámara ya calibrada para la fotografía del Castillo de febrero de 2025. En ambas direcciones de luz se conservan la intensidad del sol, el fondo, la respuesta tonal, las muestras y el material. La segunda dirección es la hipótesis de las 10 h 36 solares de febrero del ensayo de perfil. Se desconoce la hora de la toma.',
  'hipotesis_febrero_grados':{'latitud':41.297,'declinacion':-12.1,'angulo_horario':-21.},
  'referencia':dict(original=base['original_px'],pose=ref['pose'],escala=[sx,sy]),'tomas':{}}
# Mismo filtro bilateral de las vistas ortogonales del ensayo.
def filtro(s):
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
def sol_febrero():
    lat,dec,ang=map(math.radians,[41.297,-12.1,-21.0])
    c=math.cos(dec);s=math.sin(dec);a=math.cos(ang)
    return Vector((-c*math.sin(ang),math.cos(lat)*s-math.sin(lat)*c*a,math.sin(lat)*s+math.cos(lat)*c*a))
def camara(s,grupo,caja):
    left,top,right,bottom=caja
    w,h=right-left,bottom-top
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.render.pixel_aspect_x=max(1.,sy/sx);s.render.pixel_aspect_y=max(1.,sx/sy)
    d=bpy.data.cameras.new(grupo)
    d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.lens=36*focal*sx/w
    ux=(ref['ancho']*.5+dx)*sx-left
    uy=(ref['alto']*.5+dy)*sy-top
    d.shift_x=-(ux-w*.5)/w;d.shift_y=(uy-h*.5)/w*sx/sy
    d.clip_start=.025;d.clip_end=3500
    cam=bpy.data.objects.new(grupo,d)
    s.collection.objects.link(cam);cam.location=(x,y,z)
    R=Matrix.Rotation(pan,3,'Z')@Matrix.Rotation(roll,3,'Y')@Matrix.Rotation(pitch,3,'X')
    cam.rotation_euler=(R@Matrix.Rotation(math.pi/2,3,'X')).to_euler()
    s.camera=cam
    bpy.context.view_layer.update()
    errores=[]
    for k,q in doc['control_xyz_local'].items():
        uv=world_to_camera_view(s,cam,Vector(q))
        u,v=ref['marcas'][k]['xy_uv']
        errores.append(math.hypot(uv.x*w+left-u*sx,(1-uv.y)*h+top-v*sy))
    assert max(errores)<.01,(grupo,max(errores))
    return cam,dict(caja_px=caja,error_max_px=max(errores),focal_mm=d.lens,descentrado=[d.shift_x,d.shift_y])
def rayos(s,cam,grupo,v):
    # Intersecciones sobre los mismos rectángulos de cada recorte de foto.
    deps=bpy.context.evaluated_depsgraph_get()
    R=cam.matrix_world.to_3x3()
    centro=((ref['ancho']*.5+dx)*sx,(ref['alto']*.5+dy)*sy)
    muestras=[]
    for ventana in observaciones['paños'][grupo]['muestras']:
        left,top,right,bottom=ventana['rectangulo_px']
        total=util=ilum=0
        coseno=0.
        for j in range(top+3,bottom,7):
            for i in range(left+3,right,7):
                total+=1
                ray=R@Vector(((i+.5-centro[0])/sx,(centro[1]-j-.5)/sy,-focal))
                ok,p,n,_,obj,_=s.ray_cast(deps,cam.location,ray.normalized(),distance=100.)
                if not ok or not obj.name.endswith(' · Mampostería'):continue
                util+=1
                if n.dot(v)<=0:continue
                bloqueado=s.ray_cast(deps,p+n*.001,v,distance=100.)[0]
                if not bloqueado:ilum+=1;coseno+=n.dot(v)
        muestras.append(dict(rectangulo_px=ventana['rectangulo_px'],rayos=total,mamposteria=util,al_sol=ilum,coseno_medio=round(coseno/max(1,util),5)))
    return muestras
for variante,ruta in [('B',D/'Fabrica.blend'),('A',D.parent/'Portal1/Casa_del_Regidor.blend')]:
    assert sha(ruta)==vistas['lotes'][variante]['modelo']
    bpy.ops.wm.open_mainfile(filepath=str(ruta))
    s=bpy.context.scene
    filtro(s)
    s.cycles.seed=540;s.cycles.samples=8;s.cycles.max_bounces=2
    s.render.threads=1;s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    luz,=[o for o in s.objects if o.type=='LIGHT']
    assert luz.data.type=='SUN'and luz.data.energy==vistas['lotes'][variante]['entorno']['lamparas'][0]['energia']
    for prueba,sol in [('Octubre',luz.rotation_euler.to_matrix()@Vector((0.,0.,1.))),('Febrero',sol_febrero())]:
        if prueba=='Febrero':luz.rotation_euler=sol.to_track_quat('Z','Y').to_euler()
        for grupo,caja in cajas.items():
            cam,d=camara(s,grupo,caja)
            f=salida/(grupo+'_'+prueba+'_'+variante+'.png')
            s.render.filepath=str(f)
            d['muestras']=rayos(s,cam,grupo,sol)
            d['sol']=list(sol);d['energia']=luz.data.energy
            print(f.name,d['error_max_px'],[(q['mamposteria'],q['rayos'])for q in d['muestras']],flush=True)
            assert all(q['mamposteria']==q['rayos']for q in d['muestras'])
            if not os.getenv('SOLO_RAYOS'):
                bpy.ops.render.render(write_still=True)
                d['sha256']=sha(f)
            informe['tomas'][f.stem]=d
if not os.getenv('SOLO_RAYOS'):(salida/'Optica.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
