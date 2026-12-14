"""Tres hipótesis separables en un único cuaderno Blender. No exportar a la partida."""
from pathlib import Path
import os,sys,hashlib
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from marco import *
sys.path.insert(0,str(S.parent/'Geometria'))
import taller
assert Path(taller.__file__).resolve().parent==(S.parent/'Geometria').resolve()
taller.root=SAL
from taller import Model,setup,col,scale,camera,read,bpy
from mathutils.bvhtree import BVHTree
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
s,c,l=setup('El Salvador · medidor de hipótesis de la escalera superior')
c.name='07 · Guía de apoyo'
l.name='08 · Luz y vistas independientes'
s['créditos_LiDAR']=P['credito']
s['consulta_1']='Pelayo2, SepIglSalvador 21.8.2002. CC BY-SA 3.0. Foto consultada sin incorporarla a la malla.'
s['consulta_2']='Wamba Wambez, Iglesia de San Salvador (24.07.2010). CC BY-SA 3.0. Foto consultada sin incorporarla a la malla.'
s['control']='Mostrar una sola de las colecciones 01, 02 o 03. Cambio de visibilidad en visor y render. Las restantes se pueden inspeccionar por separado.'
s['advertencia']='Los extremos de los paños y las huellas son cortes de ensayo. No se conoce el número de peldaños ni el despiece. No es una superficie de juego.'
s.render.resolution_x=1440;s.render.resolution_y=810
def contexto():
    gris=bpy.data.materials.new('Soporte independiente · gris')
    gris.diffuse_color=col('a89f90')
    grid=read(S.parent/'Nube'/'suelo2025.json')
    patches=[read(S/'Tabicas'/'Visible.json'),read(S/'Desembarco.json'),read(S/'PiePretil.json')]
    taken={tuple(i)for m in patches for i in m['celdas']}
    key={};vert=[];fac=[]
    def ident(q):
        kk=tuple(round(x,5)for x in q)
        if kk not in key:key[kk]=len(vert);vert.append(q)
        else:assert abs(vert[key[kk]][2]-q[2])<.0001
        return key[kk]
    for m in patches:
        ids=[ident(p)for p in m['vertices']]
        for a,b,c0,_ in m['triangulos']:fac.append((ids[a],ids[b],ids[c0]))
    def row(i,j):return ident([.5*j-152.5,152.5-.5*i,grid[i][j]])
    for i in range(176,264):
        for j in range(152,236):
            if (i,j)in taken:continue
            a,b,c0,d=row(i,j),row(i+1,j),row(i+1,j+1),row(i,j+1)
            fac.extend([(a,b,d),(b,c0,d)])
    g=bpy.data.meshes.new('Rasante de trabajo · superficie de fondo')
    g.from_pydata(vert,[],fac);g.update()
    ob=bpy.data.objects.new(g.name,g);c.objects.link(ob);g.materials.append(gris)
    arbol=BVHTree.FromPolygons(vert,fac,all_triangles=True)
    rebaja=recorte(ob)
    return arbol,rebaja
terr,rebaja=contexto()
def suelo(p):
    z=terr.ray_cast(Vector((*p[:2],150.)),Vector((0,0,-1)),80)[0]
    return z.z
def decorar(mat,detalle):
    # Microrelieve reproducible solo para el cuaderno. GLB guarda color base y UV.
    nodos=mat.node_tree.nodes
    conectar=mat.node_tree.links.new
    bs=nodos.get('Principled BSDF')
    origen=bs.inputs['Base Color'].links[0].from_socket
    uv=nodos.new('ShaderNodeTexCoord')
    def tono(frecuencia,esc):
        onda=nodos.new('ShaderNodeTexNoise')
        onda.inputs['Scale'].default_value=frecuencia
        onda.inputs['Detail'].default_value=esc
        conectar(uv.outputs['Object'],onda.inputs['Vector'])
        return onda.outputs['Fac']
    fino=tono(184.,2.8)
    medio=tono(7.,3.1)
    def mezclar(v,w,f):
        m=nodos.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs['Fac'].default_value=f
        conectar(v,m.inputs[1]);conectar(w,m.inputs[2])
        return m.outputs['Color']
    variacion=nodos.new('ShaderNodeValToRGB')
    for el,px,color in zip(variacion.color_ramp.elements,[.32,.68],[(.28,.25,.23,1.),(1.,.98,.94,1.)]):
        el.position=px;el.color=color
    conectar(fino,variacion.inputs['Fac'])
    conectar(mezclar(mezclar(origen,variacion.outputs['Color'],.76 if detalle else .39),medio,.27),bs.inputs['Base Color'])
    relieve=nodos.new('ShaderNodeBump')
    relieve.inputs['Strength'].default_value=.64;relieve.inputs['Distance'].default_value=.002
    conectar(fino,relieve.inputs['Height']);conectar(relieve.outputs['Normal'],bs.inputs['Normal'])
etiquetas={}
def terminar(m,clave,numero,nombre,visible=True):
    grupo=bpy.data.collections.new(f'{numero:02d} · {nombre}')
    s.collection.children.link(grupo)
    m.finish(grupo)
    info=m.export()
    for o in m.objs:
        o['hipotesis']=clave
        decorar(o.data.materials[0],clave.startswith('n'))
    grupo['variante_externa']=clave
    grupo.hide_render=not visible;grupo.hide_viewport=not visible
    etiquetas[clave]=dict(coleccion=grupo.name,modelo=m.name+'.glb',motivo=m.reference,activo_al_abrir=visible,sha=sha(SAL/(m.name+'.glb')),**info)
def grada(n):
    v=P['modulos'][str(n)]
    M=Model(f'Recta_{n:02d}',(-57.,38.,106.),f'{n} divisiones iguales de la subida. Ancho de corte entre referencias laterales. El bisel solo ayuda a leer las aristas. Sin conteo verificado ni juntas añadidas.')
    M.map=te
    z0=v['z_inferior'];z1=v['z_superior']
    t0=v['s_inferior'];t1=v['s_superior']
    base=104.69
    # El nivel corregido se funde bajo la cuadrícula existente a ambos lados.
    bajo=[(pie,base),(t0+.012,base),(t0+.012,z0),(t0-.138,z0),(pie,105.128)]
    alto=[(t1+.136,base),(cabeza,base),(cabeza,107.375),(t1+.192,z1),(t1+.136,z1)]
    M.plate(bajo,derecha,izquierda,col('c6c1af'),'Encuentro inferior')
    M.plate(alto,derecha,izquierda,col('c8c0af'),'Encuentro superior')
    for i,(t,z)in enumerate(v['cota_frentes_de_arriba_abajo']):
        fin=t+(.168 if i==0 else v['huella'])+.003
        # Biseles de 8 mm. La tabica pierde 4 mm de luz en su pie para distinguir la arista.
        q=[(t+.022,base),(fin,base),(fin,z),(t+.009,z),(t+.002,z-.004),(t,z-.011),(t,z-.027),(t+.004,z-.041),
           (t+.004,z-v['contrahuella']-.012),(t+.022,z-v['contrahuella']-.024)]
        if i==0:
            # No duplicar las dos caras horizontales en el encuentro superior.
            q[1]=(t+.136,base);q[2]=(t+.136,z)
        M.plate(q,derecha,izquierda,scale(col('cbc7bc'),(1.02,1.055,1.01,.966,.985)[i%5]),'Granito · hipótesis')
    terminar(M,f'n{n:02d}',n-8,f'Alternativa de {n} módulos',n==10)
for n in (9,10,11):grada(n)
def intervalos(a,b,r,lo,hi):
    while a<b-.00001:
        q=min(b,a+r.uniform(lo,hi))
        if b-q<.48*lo:q=b
        yield a,q
        a=q
def terraza():
    M=Model('Terraza_Q',(-59.,51.,107.),'15,20 m de línea de coronación probable. Paramento entre dos cotas y banda de apoyo a la parte alta. Despiece y remates de estudio. Extremos abiertos a comprobación.')
    M.map=qr;r=M.r
    h=R['diseño']['semiancho']
    def tronco(q):
        return [(q,des-h+.027,cierre(q)),(q,des+h-.027,cierre(q)),(q,des+h-.027,corona(q)-.092),(q,des-h+.027,corona(q)-.092)]
    for a,b in zip(corte[:-1,0],corte[1:,0]):
        M.prism(tronco(a),tronco(b),col('827968'),'Lecho')
        def ala(q):
            # Encuentro bajo suelo alto, enterrado por el borde interior.
            return [(q,-1.34,plataforma(q,-1.34)-.26),(q,.049,cierre(q)),(q,.049,plataforma(q,.049)),(q,-.61,plataforma(q,-.61)),(q,-1.34,plataforma(q,-1.34)-.115)]
        M.prism(ala(a),ala(b),col('b9ac96'),'Encuentro terraza')
    def central(u):
        a,b,z= u[0],u[1]+des,u[2]
        return qr((a,b,corona(a)+z))
    def losa(a):
        return [(a,-h+.006,-.113),(a,h-.006,-.113),(a,h,-.097),(a,h,-.021),(a,h-.024,-.004),(a,.017,.000),(a,-h+.018,-.003),(a,-h,-.019),(a,-h,-.097)]
    for a,b in intervalos(qmin,qmax,r,.57,.97):
        M.prism(losa(a+.002),losa(b-.002),scale(col('bfb7a5'),r.uniform(.91,1.09)),'Coronación',central)
    def piedra(a,b,high,low,signo):
        Tono=scale(col(r.choice(['aba08d','bfb3a0','978f83','afa493','b09f84','b8ac9b','a19882','cdc0ac'])),r.uniform(.89,1.11))
        dx=min((b-a)*.16,.037);dz=min((high-low)*.22,.032)
        q=[(a+dx,low+.006),(b-dx,low+.004),(b-.006,low+.022),(b-.008,high-dz),(b-dx,high-.005),
           (a+1.29*dx,high-.008),(a+.005,high-dz*r.uniform(.67,1.54)),(a+.004,low+dz)]
        y0,y1=sorted([signo*.166,signo*r.uniform(.196,.209)])
        M.plate(q,y0,y1,Tono,'Piedra aproximada',central)
    for lado,zmin in [(-1,-.98),(1,-4.08)]:
        z=-.101
        while z>zmin:
            dz=r.uniform(.165,.26)
            for a,b in intervalos(qmin,qmax,r,.22,.52):
                if z-dz+.004<max(cierre(t)-corona(t)for t in (a,b)):continue
                if b-a>.37 and r.random()<.14:
                    piedra(a,b,z,z-.5*dz,lado);piedra(a,b,z-.5*dz,z-dz,lado)
                else:piedra(a,b,z,z-dz,lado)
            z-=dz
    terminar(M,'terraza',4,'Paño de terraza')
terraza()
def lateral():
    M=Model('Lateral_R',(-57.,41.,106.),'Tres únicos retornos sobre la banda derecha. Se ensaya un segmento entre los extremos medidos y la altura interpolada. No conecta con el murete bajo árboles.')
    q=np.array(R['lateral_2025']['orden'])[:,:3]
    b,h=np.polyfit(q[:,0],q[:,2],1);d,e=np.polyfit(q[:,0],q[:,1],1)
    a,fin=q[0,0],q[-1,0]
    def ejes(u):
        t,f,z=u
        return se((t,d*t+e+f,h+b*t+z))
    M.map=ejes
    M.box(a,fin,-.193,.193,-1.54,-.068,col('a2947f'),'Retal de apoyo')
    def forma(t):
        return [(t,-.211,-.113),(t,.211,-.113),(t,.211,-.031),(t,.193,-.014),(t,.147,-.003),(t,-.144,-.003),(t,-.19,-.014),(t,-.211,-.031)]
    M.prism(forma(a),forma(fin),col('c3b9a2'),'Coronación derecha')
    terminar(M,'lateral',5,'Fragmento del pretil derecho')
lateral()
def remate():
    M=Model('Pico_Q',(-60.,52.,109.),'Un eco en 2025 y un bulto redondo en la vista lejana. Eje y cota superior corresponden al eco. Basa, radio y forma son hipótesis desmontables.')
    t,u,z=R['picos']['actual'][0][:3]
    M.map=qr
    M.box(t-.17,t+.17,u-.115,u+.20,corona(t)-.143,z-.546,col('a3937d'),'Aproximación')
    M.cyl((t,u,z-.554),(t,u,z-.47),.13,col('a29380'),'Aproximación',16,.077)
    M.cyl((t,u,z-.47),(t,u,z-.35),.077,col('b3a68f'),'Aproximación',16,.119)
    M.sphere((t,u,z-.188),.188,col('afa899'),'Aproximación',20,13)
    terminar(M,'remate',6,'Remate · un retorno')
remate()
origen=leer(S/'Ladera/Capturas/Lectura.json')['vistas']['P85']['Conjunto']['camera'][:3]
vistas=[dict(id='R01',nombre='Lectura al pie',origen=origen,mira=list(se((91.,0.,106.41618))),focal=19.042355),
        dict(id='R02',nombre='Contrapicado junto al pretil',origen=list(se((87.40,1.96,106.853))),mira=list(se((92.4,-.14,108.41))),focal=21.4),
        dict(id='R03',nombre='Coronación desde la plataforma',origen=list(qr((3.,-1.6,plataforma(3.,-1.6)+1.65))),mira=list(qr((10.4,.15,108.799))),focal=24.),
        dict(id='R04',nombre='Lectura lateral desde el jardín',origen=list(qr((2.3,6.8,107.28))),mira=list(qr((8.,.1,107.81))),focal=29.)]
for v in reversed(vistas):
    cam=camera(s,l,v['origen'],v['mira'],v['focal'])
    cam.name=v['id']+' · '+v['nombre'];cam['formato']='1440 × 810'
    cam.data.clip_start=.038;cam.data.clip_end=760.
    v['altura_m']=round(v['origen'][2]-suelo(v['origen']),5)
    v['tipo']='calado de la cámara del ensayo interactivo' if v['id']=='R01' else 'observación técnica, sin acreditar un acceso ni un puesto de jugador'
assert abs(vistas[0]['altura_m']-1.65)<.002
def opticas():
    from mathutils import Matrix
    from bpy_extras.object_utils import world_to_camera_view
    camaras=leer(fuente('Cruce.json'))['camaras']
    prev=s.camera
    for id0,q in camaras.items():
        w,h=q['tamano'];cx,cy=q['centro']
        s.render.resolution_x=w;s.render.resolution_y=h
        dat=bpy.data.cameras.new('Estudio óptico '+id0)
        dat.sensor_fit='HORIZONTAL';dat.sensor_width=36.;dat.lens=q['f_mm_36_horizontal']
        dat.shift_x=((w-1)*.5-cx)/w;dat.shift_y=(cy-(h-1)*.5)/w
        dat.clip_start=.038;dat.clip_end=760.
        cam=bpy.data.objects.new(id0+' · Proyección sin distorsión radial',dat)
        l.objects.link(cam)
        cam.location=q['posicion'];cam.rotation_mode='QUATERNION'
        cam.rotation_quaternion=Matrix(q['rotacion_blender']).to_quaternion()
        cam['formato']=f'{w} × {h}';cam['aviso']=q['proyeccion'];cam['k_radial']=q['radial']
        s.camera=cam;bpy.context.view_layer.update()
        error=[]
        for co,ref0 in zip(q['prueba_xyz'],q['prueba_pinhole']):
            x,y,z=world_to_camera_view(s,cam,Vector(co))
            assert z>0.
            error.append(float(np.linalg.norm([x*w-.5-ref0[0],(1-y)*h-.5-ref0[1]])))
        print('Reproyección',id0,error,flush=True)
        assert max(error)<.01
        q['error_max_px']=round(max(error),7)
    s.camera=prev;s.render.resolution_x=1440;s.render.resolution_y=810
    return camaras
campo=dict(opticas=opticas(),estado=s['advertencia'],proyecto=s.name,credito=P['credito'],crs=P['crs'],marco_t='T = S − k E. El sentido de E crece hacia la izquierda al subir.',k=k,extremos_t=[pie,cabeza],extremos_e=[derecha,izquierda],soporte=rebaja,alternativas=etiquetas,vistas=vistas,controles={'Canto':sha(fuente('Canto.json')),'Perfil_recta':sha(fuente('Perfil_recta.json')),'Terraza':sha(fuente('Terraza.json')),'Apoyo_jardin':sha(fuente('Apoyo_jardin.json')),'Cruce':sha(fuente('Cruce.json'))})
guardar('Taller.json',campo)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(SAL/'Recta.blend'),compress=True)
