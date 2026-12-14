"""Vistas directas de Blender. El encuadre de cotejo utiliza la cámara en Escaparate.json."""
from pathlib import Path
import bpy,bmesh,sys,os,json,math
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent
R=D.parent
leer=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
e=leer(D/'Escaparate.json')
A=Vector((*e['origen'],0));T=Vector((*e['eje'],0)).normalized();N=Vector((*e['exterior'],0)).normalized()
K=Vector((0,0,1))
def vector(v):return v[0]*T+v[1]*N+v[2]*K
def mundo(u,v,z):return A+vector((u,v,z))
def camara(s):
    q=bpy.data.cameras.new('Cotejo')
    cam=bpy.data.objects.new('Cotejo',q);s.collection.objects.link(cam);s.camera=cam
    q.sensor_fit='HORIZONTAL';q.sensor_width=36;q.clip_start=.025;q.clip_end=160
    return cam
def encuadre(cam):
    _,_,_,a,b,c,f,_,cx,cy=e['camara_medida']
    x=Vector((math.cos(a),-math.sin(a),0))
    z=Vector((-math.cos(b)*math.sin(a),-math.cos(b)*math.cos(a),math.sin(b)))
    y=x.cross(z)
    der=x*math.cos(c)-y*math.sin(c);arr=-y*math.cos(c)-x*math.sin(c)
    m=Matrix([vector(der),vector(arr),vector(-z)]).transposed()
    assert abs(m.determinant()-1)<1e-5
    cam.rotation_euler=m.to_euler();cam.location=Vector(e['ojo_local_m'])
    w,h=e['pixeles']
    cam.data.lens=f*36/w
    cam.data.shift_x=(w*.5-cx)/w;cam.data.shift_y=(cy-h*.5)/w
    return w,h
def apoyo(cam,u,v,z,x,y,h,f):
    cam.location=mundo(u,v,z)
    cam.rotation_euler=(mundo(x,y,h)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=f;cam.data.shift_x=cam.data.shift_y=0
    return 1024,640
def comprobar(s,cam):
    # Proyección independiente de las cuatro esquinas de marco con la matriz de Blender.
    sel=leer(D/'Cotejo.json')['ajuste_condicionado']['esquinas_px']
    w,h=e['pixeles']
    pos=[]
    for i,j in [(-1,1),(1,1),(1,0),(-1,0)]:
        xyz=mundo(e['centro_u_m']+i*.5*e['ancho_m'],e['frente_v_m'],e['z_local_m']+j*e['alto_m'])
        p=world_to_camera_view(s,cam,xyz)
        pos.append([round(p.x*w,5),round((1-p.y)*h,5)])
    error=max(math.dist(a,b)for a,b in zip(pos,sel))
    print('Esquinas',pos,'Dif',error,flush=True)
    assert error<.01
    return dict(esquinas_px=pos,diferencia_con_ajuste_px=round(error,6))
def abrir(archivo):
    bpy.ops.wm.open_mainfile(filepath=str(archivo))
    s=bpy.context.scene
    meta=leer(archivo.with_suffix('.json'))
    conjunto=bpy.data.collections['01 · Modelo provisional']
    assert len(conjunto.objects)==meta['malla']['primitivas']==5
    t=0
    for o in conjunto.objects:
        assert o.data.color_attributes.get('Cal') and o.data.uv_layers.get('Escala métrica')
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(g.is_manifold for g in bm.edges)
        assert min(f.calc_area()for f in bm.faces)>1e-10
        bm.free()
        o.data.calc_loop_triangles();t+=len(o.data.loop_triangles)
    assert t==meta['malla']['triangulos']
    print('Modelo cerrado',archivo.name,'Triángulos',t,flush=True)
    # Pared de enfrente y apoyo contiguo. Solo se agregan en la escena de prueba en memoria.
    for numero in (17,19):
        with bpy.data.libraries.load(str(R/f'Sur{numero}_ensayo.blend'))as (ini,fin):
            fin.objects=[n for n in ini.objects if n.startswith(f'Sur{numero}_ensayo · ')]
        assert len(fin.objects)>2
        for o in fin.objects:s.collection.objects.link(o)
    s.cycles.samples=int(os.getenv('MUESTRAS','5'));s.cycles.max_bounces=2
    # Luz de taller para comparar geometría dentro de la galería. Ambas variantes reciben la misma.
    for o in s.objects:
        if o.type=='LIGHT':o.hide_render=True
    for n in s.world.node_tree.nodes:
        if n.type=='BACKGROUND':n.inputs['Strength'].default_value=.06
    luz=bpy.data.lights.new('Luz de cotejo','POINT')
    luz.energy=535;luz.shadow_soft_size=.012;luz.color=(1,.965,.935)
    for m in bpy.data.materials:
        if m.name.startswith('Cristal · ')and m.use_nodes:
            bs=m.node_tree.nodes.get('Principled BSDF')
            if bs:bs.inputs['Specular IOR Level'].default_value=.035
    emisor=bpy.data.objects.new(luz.name,luz)
    s.collection.objects.link(emisor);emisor.location=mundo(7.05,3.42,79.8)
    s.cycles.max_bounces=0
    s.render.threads_mode='FIXED';s.render.threads=1
    s.render.resolution_percentage=100
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
    return s,t
def renderizar(carpeta,destino,tipos,vistas):
    salida=[]
    for variante in tipos:
        raiz=Path(os.environ['SUR18_BASE']) if variante=='A'else carpeta
        s,t=abrir(raiz/'Sur18_ensayo.blend')
        cam=camara(s)
        for nombre in vistas:
            if nombre=='Ajuste':w,h=encuadre(cam)
            elif nombre=='Galeria':w,h=apoyo(cam,5.09,1.87,79.815,7.595,.54,79.716,20)
            elif nombre=='Boca':w,h=apoyo(cam,7.64,4.27,79.957,6.953,.225,79.62,21)
            else:raise ValueError(nombre)
            s.render.resolution_x=w;s.render.resolution_y=h
            bpy.context.view_layer.update()
            datos=dict(vista=nombre,modo=variante,triangulos=t,ancho=w,alto=h,ojo=[round(v,5)for v in cam.location])
            if nombre=='Ajuste':datos.update(comprobar(s,cam))
            salida.append(datos)
            s.render.filepath=str(destino/f'{nombre}_{variante}.jpg')
            bpy.ops.render.render(write_still=True)
    from hashlib import sha256
    for v in salida:
        f=destino/(v['vista']+'_'+v['modo']+'.jpg')
        v.update(bytes=f.stat().st_size,sha256=sha256(f.read_bytes()).hexdigest())
    (destino/'Miradas.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    salida=Path(args[1]).resolve();salida.mkdir(exist_ok=True,parents=True)
    renderizar(Path(args[0]).resolve(),salida,args[2]if len(args)>2 else 'AB',
        args[3:]or ['Ajuste','Galeria','Boca'])
