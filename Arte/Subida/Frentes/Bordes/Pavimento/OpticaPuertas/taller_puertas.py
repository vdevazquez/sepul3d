"""Dos archivos Blender autónomos de contraste. Sin escritura en los recursos activos.
blender -b --factory-startup -t 1 --python-exit-code 1 --python taller_puertas.py
"""
from pathlib import Path
import os,bpy,bmesh,math,numpy as np,json,hashlib
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent
A=R.parents[4]
D=json.loads((R/'Geometria.json').read_text())
BU=A/'Referencias'/'modelo_salvador.py'
H='07030859f9b7c0eb1b1455d979cc0874099d1f1b9e8021892c245b4bb93be813'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(BU)==H
assert sha(A/'Referencias'/'Salvador_ensayo.glb')==D['fuente_glb']
for name,k in D['fuentes'].items():assert sha(R/name)==k
def coleccion(s,n,off=False):
    c=bpy.data.collections.new(n);s.collection.children.link(c)
    c.hide_render=off;c.hide_viewport=off
    return c
def taller(lado):
    """Evaluar únicamente la sección geométrica del generador local verificado.
    Se separa la fachada original de poniente antes de finalizar las mallas.
    No se llama a floor, export, write ni a los bloques de archivos del original.
    """
    fuente=BU.read_text().split('\nbandas=()\nfloor(')[0]
    assert 'write(' not in fuente and '.write_'not in fuente and 'floor('not in fuente
    a,b=fuente.split('for a,b in [(G[5],G[4]),(G[1],G[0])]:')
    c,d=b.split('\nM.plate([(-4.04,.267)')
    g={'__file__':str(BU),'__name__':'taller_contraste'}
    exec(compile(a,str(BU),'exec'),g)
    s=g['s'];s.name='Puerta de '+('poniente'if lado=='O'else 'levante')+' · hipótesis'
    s['marco']=D['marco'];s['créditos']=D['creditos'];s['solo_estudio']=True;s['origen_glb']=D['fuente_glb']
    co=g['c'];co.name='01 · Contexto de trabajo · templo 0394 a 0396'
    s.cycles.samples=6;s.cycles.use_denoising=False;s.cycles.max_bounces=1
    s.render.resolution_x=960;s.render.resolution_y=720;s.render.image_settings.file_format='PNG'
    s.render.threads_mode='FIXED';s.render.threads=1
    s.render.film_transparent=False
    for z in s.objects:
        if z.type=='LIGHT':
            z.data.energy=2.65;z.data.angle=.095
            z.rotation_euler=Vector((.65 if lado=='O'else -.73,.58,-.87)).to_track_quat('-Z','Y').to_euler()
    g['M'].name='Templo de referencia'
    edificio=g['M']
    viejo=g['Model']('Poniente original',edificio.center,edificio.reference)
    viejo.r=edificio.r
    for j,k in [(5,4),(1,0)]:
        g['M']=edificio if j==5 else viejo
        exec(compile(f'for a,b in [(G[{j}],G[{k}])]:\n'+c,str(BU),'exec'),g)
    g['M']=edificio
    exec(compile('M.plate([(-4.04,.267)'+d,str(BU),'exec'),g)
    edificio.finish(co)
    old=coleccion(s,'02 · Poniente original · conmutable',lado=='O')
    viejo.finish(old)
    for obj in viejo.objs:obj['fuente']=D['fuente_glb']
    return g,edificio,viejo,old
def material(nombre,color,metal=0.):
    m=bpy.data.materials.new(nombre);m.use_nodes=True
    c=tuple((float(int(color[i:i+2],16))/255.)**2.2 for i in [0,2,4])+(1.,)
    m.diffuse_color=c
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=c;bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=.83
    return m
def objeto(c,nombre,verts,caras,colores,materiales,cerrar=True):
    v=np.array(verts);orig=np.mean(v,axis=0)
    m=bpy.data.meshes.new(nombre);m.from_pydata((v-orig).tolist(),[],caras);m.update()
    assert not m.validate()
    for h in materiales:m.materials.append(h)
    for a,j in zip(m.polygons,colores):a.material_index=j
    bm=bmesh.new();bm.from_mesh(m)
    if cerrar:
        assert all(e.is_manifold for e in bm.edges)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert abs(bm.calc_volume())>1e-5
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    assert all(f.calc_area()>1.e-9 for f in bm.faces)
    bm.to_mesh(m);bm.free()
    uv=m.uv_layers.new(name='Metros · U V')
    for f in m.polygons:
        w=f.normal;t=Vector((1.,0.,0.))if abs(w.z)>.9999 else Vector((-w.y,w.x,0.)).normalized()
        b=w.cross(t)
        for j in f.loop_indices:
            p=m.vertices[m.loops[j].vertex_index].co
            uv.data[j].uv=(p.dot(t),p.dot(b))
    ob=bpy.data.objects.new(nombre,m);ob.location=orig;c.objects.link(ob)
    ob['licencia']=D['creditos'];ob['solo_estudio']=True
    return ob
def posicion(lado,s,e,z):
    o,t,n=np.array(D['ejes'][lado])
    return np.r_[o+s*t+e*n,z]
def suelo(s):
    c=coleccion(s,'03 · Rasante original · malla 2025')
    ar=np.array(json.loads((A/'Nube'/'suelo2025.json').read_text()))
    x=np.arange(-124.,-42.+.1,.5);y=np.arange(80.,17.9,-.5)
    verts=[];caras=[]
    for i,n in enumerate(y):
        for j,e in enumerate(x):
            m=len(verts);k=len(x)
            verts.append([e,n,ar[round(2*(152.5-n)),round(2*(152.5+e))]])
            if i+1<len(y)and j+1<len(x):caras.extend([[m,m+k,m+1],[m+1,m+k,m+k+1]])
    ob=objeto(c,'Terreno 2025 · recorte regular',verts,caras,[0]*len(caras),[material('Terreno de contraste','a49d8f')],False)
    ob['alcance']='Superficie del juego a 50 cm. El recorte se limita al entorno de las puertas. Los retales de fuera del encuadre no se incluyen.'
    return ob
def levante(s):
    c=coleccion(s,'04 · Levante · seis caras y soporte de estudio')
    conocido=material('Caras visibles · piedra de lectura','c9a474')
    supuesto=material('Profundidad por comprobar · azul gris','6b9ba1')
    oculto=material('Lado y base sin vista · azul profundo','395567')
    F=D['levante']['frentes'];verts=[];caras=[];slots=[]
    # Las 6 franjas expuestas conservan su propio ancho, e y salto de altura.
    # El frente 0 es solo la porción oculta bajo la primera cota.
    def fila(s0,s1,e,z):
        i=len(verts);verts.extend([posicion('E',s0,e,z),posicion('E',s1,e,z)])
        return (i,i+1)
    def cara(l,m):caras.append(l);slots.append(m)
    def puente(a,b,m):cara([a[0],a[1],b[1],b[0]],m)
    inicio=F[0]
    base=108.64
    P=[dict(sur_izq=f['sur_izq'],norte_der=f['norte_der'],e=f['e'])for f in F]
    P.append(dict(P[-1],e=D['levante']['e_reserva']))
    suelos=[fila(p['sur_izq'],p['norte_der'],p['e'],base)for p in P]
    anterior=fila(inicio['sur_izq'],inicio['norte_der'],inicio['e'],inicio['z_bajo'])
    puente(suelos[0],anterior,2)
    for i,f in enumerate(F):
        nuevo=fila(f['sur_izq'],f['norte_der'],f['e'],f['z_alto'])
        post=P[i+1]
        mesa=fila(post['sur_izq'],post['norte_der'],post['e'],f['z_alto'])
        puente(anterior,nuevo,0);puente(nuevo,mesa,1)
        for h in [0,1]:
            a,b=suelos[i][h],suelos[i+1][h]
            cara([a,b,anterior[h]],2)
            cara([b,nuevo[h],anterior[h]],2)
            cara([b,mesa[h],nuevo[h]],2)
        puente(suelos[i],suelos[i+1],2)
        anterior=mesa
    puente(suelos[-1],anterior,2)
    ob=objeto(c,'Seis frentes de estudio · este',verts,caras,slots,[conocido,supuesto,oculto])
    ob['medicion']='OpticaPuertas/Geometria.json · hipótesis común EX1 y bandas 2 y 3. Solo las seis caras ocres corresponden a frentes visibles.'
    ob['pendiente']='Sin unión al muro ni paso. Cotas ocultas y testeros en tonos azules. Extensión trasera hasta la señal de sombra superior.'
    assert sum(f.material_index==0 for f in ob.data.polygons)==6
    for f in ob.data.polygons:
        if f.material_index==0:
            assert abs(f.normal.z)<3e-5 and np.dot(f.normal.xy,D['ejes']['E'][2])>.99
    return c,[ob]
def poniente(g,s):
    c=coleccion(s,'04 · Poniente · cambio de vano y reja')
    res=g['Model']('Puerta oeste · posición de estudio',g['M'].center,D['creditos'])
    m0=g['M'];g['M']=res
    p=D['poniente'];x=p['s_centro'];rad=p['radio'];h=p['z_arranque_arco'];z=p['z_apoyo']
    G=g['G'];dist=(G[0]-G[1]).length;desde=.281*dist
    def xyz(v):return Vector(posicion('O',v[0]-desde,-v[1],v[2]))
    g['luces'](xyz,[x+desde],rad,110.21,h,114.95,dist,0.,.616,g['canteria'])
    g['moldura'](x+desde,z,h,rad,rad,.189,-.147,.13,g['tono'],xyz)
    for j in range(13):
        d=(j-6)*rad/6.4
        res.cyl((x+desde+d,-p['e_reja'],z),(x+desde+d,-p['e_reja'],h+math.sqrt(max(0,rad**2-d**2))),.022,g['metal'],mapper=xyz)
    res.box(x+desde-rad,x+desde+rad,.321,.389,h-.113,h-.064,g['metal'],'Metal',xyz)
    # Mantener el resto del frente del taller original en sus cotas previas.
    for u,v in [(0,x+desde-rad-.14),(x+desde+rad+.14,dist)]:
        res.box(u,v,-.045,.139,108.26,g['altura'](2.35)+110,g['costra'],mapper=xyz)
        res.box(u,v,-.045,.139,g['altura'](2.32)+110,g['altura'](2.41)+110,g['tono'],mapper=xyz)
    res.finish(c);g['M']=m0
    for ob in res.objs:ob['origen']='Reposición ensayada de vano, arco y verja. Espesor, despiece y barras del modelo se mantienen como elementos provisionales.'
    a,b=x-rad,x+rad
    V=[]
    for altura in [110.27,z-p['h_canto_aparente'],z]:
        for d,e in [(a,0),(b,0),(b,-.616),(a,-.616)]:V.append(posicion('O',d,e,altura))
    f=[[0,1,2,3],[8,9,10,11]];slots=[2,1]
    for i in (0,4):
      for j in range(4):
        k=(j+1)%4;f.append([j+i,k+i,k+i+4,j+i+4]);slots.append(0 if i==4 and j==0 else 2)
    pieza=objeto(c,'Losa de contraste · oeste',V,f,slots,[material('Borde aparente · poniente','c8a777'),material('Plataforma a confirmar · azul gris','68959c'),material('Encuentro oculto · sin respaldo','395567')])
    pieza['aviso']='Canto aparente de unos 3 cm si los bordes están alineados. La superficie y el encuentro oculto son hipótesis. No añade ningún peldaño al recorrido.'
    return c,res.objs+[pieza]
def camara(s,c,lado,ident):
    if ident in D['camaras']:
        v=D['camaras'][ident];R0=np.array(v['derecha_abajo_frente'])
        rot=Matrix((R0[0],-R0[1],-R0[2])).transposed().to_quaternion()
        pos=v['xyz'];focal=v['focal_960'];alto=v['alto']
    else:
        es=lado=='E';pie=1.65
        d,b=(7.15,.55)if es else(6.4,.93)
        pos=posicion(lado,b,d,0.)
        terreno=bpy.data.objects['Terreno 2025 · recorte regular']
        arb=bvh(terreno)
        p=arb.ray_cast(Vector((pos[0],pos[1],137.)),Vector((0,0,-1.)))[0]
        assert p is not None
        pos[2]=p.z+pie
        obj=posicion(lado,b,1.2 if es else 0,110.68 if es else 112.98)
        rot=Vector(obj-pos).to_track_quat('-Z','Y');focal=810;alto=720
    ci=bpy.data.cameras.new('Cámara · '+ident)
    ci.sensor_fit='HORIZONTAL';ci.sensor_width=36;ci.lens=36*focal/960
    ci.clip_start=.045;ci.clip_end=130
    ob=bpy.data.objects.new(ci.name,ci);c.objects.link(ob)
    ob.location=pos;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=rot
    ob['alto_px']=alto;ob['id']=ident;ob['frase']='Pinhole de contraste. Distorsión radial sin reproducir. No es una coincidencia píxel a píxel.'
    return ob
def bvh(ob):
    m=ob.data;m.calc_loop_triangles()
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in m.vertices], [f.vertices for f in m.loop_triangles],all_triangles=True)
def inspeccion(lado,piezas,templo,modelo,ant,terra,cams):
    ens=[]
    for ob in piezas:
        m=ob.data;m.calc_loop_triangles()
        bm=bmesh.new();bm.from_mesh(m)
        ens.append(dict(nombre=ob.name,vertices=len(m.vertices),triangulos=len(m.loop_triangles),
             aristas_no_manifold=sum(not e.is_manifold for e in bm.edges),uv=len(m.uv_layers[0].data),area_min_m2=min(f.calc_area()for f in bm.faces)))
        bm.free()
    su=bvh(terra)
    escena={ob.name:bvh(ob)for ob in templo+ant}
    checks={}
    for ob in piezas:
        arbol=bvh(ob)
        checks[ob.name]=dict(suelo=len(arbol.overlap(su)),contexto={n:len(arbol.overlap(q))for n,q in escena.items()})
    muestreo={}
    for cam in cams:
        n0=cam['id'];org=cam.matrix_world.translation.copy()
        puntos=[]
        if lado=='E':
            for f in D['levante']['frentes']:
                s0,s1=f['sur_izq'],f['norte_der']
                puntos.append([posicion('E',x,f['e'],f['z_bajo']*(1-r)+f['z_alto']*r)for x in np.linspace(s0,s1,23)[1:-1]for r in [.15,.5,.85]])
        else:
            p=D['poniente'];z=p['z_apoyo'];x=p['s_centro'];r=p['radio'];h=p['z_arranque_arco']
            puntos=[[posicion('O',x+t,-.32,z+(h-z)*q)for t in np.linspace(-.84*r,.84*r,11)for q in [.08,.5,.89]],
                [posicion('O',x+t,0,z-q*p['h_canto_aparente'])for t in np.linspace(-.94*r,.94*r,21)for q in [.15,.50,.85]]]
        import bpy_extras
        res=[]
        s=bpy.context.scene;s.camera=cam;s.render.resolution_y=cam['alto_px']
        for fila in puntos:
            cnt={'suelo':0,'templo':0,'fuera_de_cuadro':0,'libre':0}
            for P in fila:
                vec=Vector(P)-org;dist=vec.length;vector=vec.normalized()
                px=bpy_extras.object_utils.world_to_camera_view(s,cam,Vector(P))
                if px.z<0 or min(px.x,px.y)<0 or max(px.x,px.y)>1:cnt['fuera_de_cuadro']+=1
                elif su.ray_cast(org,vector,dist-.002)[0]is not None:cnt['suelo']+=1
                elif any(t.ray_cast(org,vector,dist-.002)[0]is not None for t in escena.values()):cnt['templo']+=1
                else:cnt['libre']+=1
            res.append(cnt)
        muestreo[n0]=res
    return dict(piezas=ens,intersecciones_triangulos=checks,rayos_exteriores=muestreo,nota='Muestras contra el templo conservado y la superficie del entorno. En poniente se excluye la fachada sustituida. Las barras y jambas de la pieza sometida a examen no participan en este primer recuento.')
def construir(lado,render):
    g,edificio,viejo,old=taller(lado);s=g['s']
    sky=g['l'];sky.name='Iluminación de lectura'
    tierra=suelo(s)
    muestra,obs=levante(s)if lado=='E'else poniente(g,s)
    nombre='Levante_seis'if lado=='E'else 'Poniente_reja'
    bpy.context.view_layer.update()
    c=coleccion(s,'05 · Cámaras de contraste')
    cams=[camara(s,c,lado,n)for n in (['25','28','41','Frontal_E']if lado=='E'else ['17','19','Frontal_O'])]
    s.camera=cams[0];bpy.context.view_layer.update()
    res=inspeccion(lado,obs,edificio.objs,muestra,viejo.objs if lado=='E'else [],tierra,cams)
    s.camera=cams[0];s.render.resolution_y=cams[0]['alto_px']
    texto=bpy.data.texts.new('LEEME · control de accesos')
    texto.write((R/'ESTUDIO.md').read_text())
    f=R/(nombre+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,check_existing=False)
    res.update(blend=f.name,blender=bpy.app.version_string,sha256=sha(f),modelo_original=D['fuente_glb'],sha256_datos=sha(R/'Geometria.json'),sector=lado)
    (R/(nombre+'.json')).write_text(json.dumps(res,indent=1,ensure_ascii=False)+'\n')
    print(nombre,len(obs),'objetos',res['intersecciones_triangulos'])
    if render:
        carpeta=R/'Vistas';carpeta.mkdir(exist_ok=True)
        for cam in cams:
            ident=cam['id']
            if render!='todo'and ident not in render.split(','):continue
            s.camera=cam;s.render.resolution_y=cam['alto_px']
            for original in [False,True]:
                muestra.hide_render=original
                if lado=='O':old.hide_render=not original
                s.render.filepath=str(carpeta/(ident+('_base'if original else '_estudio')+'.png'))
                bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    for lado in os.getenv('PUERTAS','EO'):construir(lado,os.getenv('VISTAS',''))
