"""Blender, montaje continuo de la villa y las hoces. Desde la raíz del proyecto
blender -b --factory-startup --python-exit-code 1 --python Arte/Villa/estudio.py -- DIRECTORIO
El directorio debe contener los resultados de puente.mjs y coser.py.
"""
from pathlib import Path
import bpy,math,sys,os,time,json,hashlib
import numpy as np
from mathutils import Vector
from math import sin,cos,tan,radians,atan2
sys.dont_write_bytecode=True
aqui=Path(__file__).resolve().parent
geom=aqui.parent/'Geometria'
sys.path[:0]=[str(aqui),str(geom)]
import materiales_montaje as tintes
from Barbacana.Muro.material import asignar,tono
d=Path(sys.argv[sys.argv.index('--')+1]).resolve()
dest=Path(os.environ.get('SALIDA',aqui)).resolve()
dest.mkdir(parents=True,exist_ok=True)
t=time.monotonic()
def avance(*args):print(round(time.monotonic()-t,2),*args,flush=True)
def leer(p):return json.loads(Path(p).read_bytes())
def sha(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def relativo(f):return '//'+os.path.relpath(f,dest).replace(os.sep,'/')
def tabla(n):
    v=np.fromfile(d/('Lienzo_'+n+'.bin'),'<f4' if 'XYZ'in n else '<i4')
    return v if n=='Tipos' else v.reshape(-1,3)
control=leer(d/'Lienzo.json')
puente=control['puente']
for k,h in {**puente['archivos'],**control['archivos']}.items():assert sha(d/k)==h,k
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.name='07 · Sepúlveda · visita territorial'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
s['UTM']='ETRS89 / UTM 30N · EPSG 25830 · local = UTM − (437250, 4572050, 900) m'
s['Avance']='Envolventes sin verificación de campo. Las colecciones de estudios permanecen vinculadas a sus archivos de trabajo.'
s['Fotografía']='Obra derivada de PNOA MA y MDT05 CC BY 4.0 scne.es, IGN / SCNE. Ortofoto de 25 cm en el núcleo de 1.500 m. La toma central es de julio de 2023.'
s['Terreno']='LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es. © Junta de Castilla y León / ITACyL. Cartografía disponible gratuitamente en www.jcyl.es.'
s['Edificios']='Dirección General del Catastro, Edificios y Direcciones INSPIRE 40227. Datos derivados sin carácter oficial.'
s['Estaciones']='© colaboradores de OpenStreetMap. ODbL 1.0. https://www.openstreetmap.org/copyright'
info={'archivo':'Estudio_Villa.blend','version':bpy.app.version_string,'unidades':'metros','epsg':25830,'origen':list(puente['origen_m']),'fuentes':{},'texturas':{},'censo':puente['censo'],'lotes':[],'camara':[],'malla':control['visible']}
def coleccion(nombre,padre=s.collection):
    c=bpy.data.collections.new(nombre);padre.children.link(c);return c
ter=coleccion('01 · Rasante de 50 cm, 1,25 m y MDT05')
com=coleccion('02 · Edificios por contrastar')
automaticas=coleccion('03 · Cubiertas de la villa · 2025')
modelo=coleccion('04 · Modelos de arquitectura y pavimentos')
vegetacion=coleccion('05 · Vegetación interpretada')
visita=coleccion('06 · Puntos de vista')
luz=coleccion('07 · Octubre y hora solar')
def orientar_biblioteca(co):
    import leer_canales,re
    tabla,previo=leer_canales.cargar()
    assert not len(co.children)
    conjunto=coleccion('03 · Estudios fotográficos · textura por vertiente',modelo)
    # Conservar la colección vinculada sin dibujar dos modelos superpuestos.
    # Solo se hacen copias locales de las mallas que requieren una trama.
    conjunto['fuente']=co
    base=tintes.cubierta(True);base.name='Canales · teja de los estudios del casco'
    base['procedencia']='Orientación y pendiente por la malla de estudio. Tinte aproximado de PNOA y retornos en la superficie. No acredita la antigüedad ni las medidas de la teja.'
    encuentro=tintes.Material('Canales · encuentro de dos aguas',(.364,.242,.182))
    capa=encuentro.crear('VertexColor','Tono de continuidad en cumbreras',-500,400)
    capa.layer_name='Cubierta'
    encuentro.valor(encuentro.s.inputs['Base Color'],capa.outputs[0])
    encuentro.valor(encuentro.s.inputs['Roughness'],.87)
    vistos=set();locales=0;nt=0;nc=0
    for o in co.objects:
        t=re.sub(r'\.\d{3}$','',o.data.materials[0].name)if o.type=='MESH'else None
        if t not in tabla:
            assert not(t or '').startswith('Teja · '),t
            conjunto.objects.link(o)
            continue
        assert t not in vistos and not o.parent and not len(o.modifiers)
        ficha=tabla[t];vistos.add(t)
        tipos,uv,tonos=leer_canales.proyectar(o,ficha,previo['modelos_origen'][t])
        if not np.any(tipos):
            conjunto.objects.link(o)
            continue
        pieza=o.copy();m=pieza.data=o.data.copy()
        m.materials.append(base)
        m.materials.append(encuentro.mat)
        m.polygons.foreach_set('material_index',(tipos>0).astype('<i4')+(tipos>128).astype('<i4'))
        m.uv_layers[0].data.foreach_set('uv',uv.ravel())
        cub=m.color_attributes.new(name='Cubierta',type='FLOAT_COLOR',domain='CORNER')
        cub.data.foreach_set('color',tonos.ravel())
        m.color_attributes.active_color=m.color_attributes['Color']
        m.update()
        pieza['lote_fuente']=t
        pieza['original_vinculado']=o
        pieza['canales']=int(sum((tipos>0)&(tipos<128)))
        pieza['solo_color']=int(sum(tipos>=128))
        nc+=pieza['solo_color']
        pieza['vertientes']=len(ficha[3])
        conjunto.objects.link(pieza)
        locales+=1;nt+=pieza['canales']
    assert vistos==set(tabla) and locales==previo['con_trama'] and nt==previo['orientados'] and nc==previo['solo_color']
    assert len(conjunto.objects)==len(co.objects)
    info['canales']={k:v for k,v in previo.items()if k!='modelos_origen'}
    avance('Teja en los estudios',info['canales'])
def vincular(f,prefijos,c):
    with bpy.data.libraries.load(str(f),link=True) as (origen,copia):
        nombres=[n for n in origen.collections if n.startswith(prefijos)]
        assert len(nombres)==len(prefijos),(nombres,prefijos)
        copia.collections=nombres
    for co in copia.collections:
        if co.name=='03 · Estudios fotográficos':orientar_biblioteca(co)
        else:c.children.link(co)
        info['lotes'].append(dict(archivo=f.name,coleccion=co.name,objetos=len(co.all_objects),
             triangulos=sum(len(o.data.loop_triangles)for o in co.all_objects if o.type=='MESH')))
    info['fuentes'][f.name]=sha(f)
    avance('Biblioteca',f.name)
vincular(geom/'Estudio_Sepulveda.blend',('03 · Estudios fotográficos','06 · Firmes provisionales','Ramaje Margen','Ramaje'),modelo)
for x in leer(aqui/'Exterior/Alzados.json'):
    co=coleccion(x['lote'].replace('_ensayo',''),modelo)
    co['partes']=x['partes']
    vincular(aqui/(x['lote']+'.blend'),('01 · Modelo provisional',),co)
bpy.context.view_layer.update()
def pieza(nombre,co,p,q,materiales,tipo=None,suave=False,uv=None,color=None,validar=False):
    m=bpy.data.meshes.new(nombre)
    m.vertices.add(len(p));m.vertices.foreach_set('co',np.ascontiguousarray(p,'<f4').ravel())
    m.loops.add(3*len(q));m.loops.foreach_set('vertex_index',np.ascontiguousarray(q,'<i4').ravel())
    m.polygons.add(len(q));m.polygons.foreach_set('loop_start',np.arange(0,len(q)*3,3,dtype='<i4'))
    if suave:m.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
    m.update(calc_edges=True)
    for ma in materiales:m.materials.append(ma)
    if tipo is not None:m.polygons.foreach_set('material_index',np.ascontiguousarray(tipo,'<i4').ravel())
    if uv is not None:
        assert uv.size==len(q)*6
        m.uv_layers.new(name='Proyección',do_init=False).data.foreach_set('uv',np.ascontiguousarray(uv,'<f4').ravel())
    if color is not None:
        att=m.color_attributes.new(name='Tinte',type='BYTE_COLOR',domain='POINT')
        cc=np.ones((len(p),4),np.float32);cc[:,:3]=color
        att.data.foreach_set('color',cc.ravel());m.color_attributes.active_color=att
    if validar:assert not m.validate(),nombre
    assert len(m.loop_triangles)==len(q),nombre
    o=bpy.data.objects.new(nombre,m);co.objects.link(o)
    return o
def simple(n,t):
    m=bpy.data.materials.new(n);m.diffuse_color=(*t,1);m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=m.diffuse_color
    return m
proyeccion=tintes.georreferencia()
def suelo():
    v,f,m=tabla('XYZ'),tabla('Triangulos'),tabla('Tipos')
    mats=[proyeccion,simple('Arranque estimado',(.415,.38,.34)),simple('Frente de Barbacana',(.448,.401,.358))]
    o=pieza('Rasante de ensayo · 2025 y entorno',ter,v,f,mats,m,True,validar=True)
    o['capas']=control['capas']
    o['ámbito']='Lado de 1.495 m entre centros de celda. Contexto de 4.995 m sin circulación.'
    o['remiendos']='Solo la presentación gráfica excluye pequeñas zonas bajo la proyección de 0566 y 0585. Se conserva debajo la rasante sin recorte para consulta.'
    ridge=set()
    for i in np.flatnonzero(m):
        for j in o.data.polygons[int(i)].loop_indices:
            k=o.data.loops[j].edge_index
            if k in ridge:ridge.remove(k)
            else:ridge.add(k)
    for k in ridge:o.data.edges[k].use_edge_sharp=True
    o.data.update()
    info['muro']=asignar(o)
    extra=pieza('Control bajo las cubiertas · no renderizar',ter,tabla('FisicaXYZ'),tabla('FisicaTri'),[proyeccion])
    extra.hide_render=True;extra.hide_viewport=True
    extra['aviso']='Triángulos de partida de las dos zonas recortadas. El contorno de estos recortes solapa el exterior visible.'
    avance('Superficie',len(v),len(f))
suelo()
paredes=tintes.paredes()
ortotecho=tintes.cubierta()
barro=tintes.cubierta(True)
def edificios():
    res={};tabla=leer(d/'Edificios.json')
    resultado=dict(partes=0,planos=0,indicacion_teja=0,caras_teja=0,medianeras=0)
    for entrada in tabla:
        id=entrada['id']
        a=entrada['v'];n=len(a);base=entrada['suelo']
        parte='Parte_%04d'%id
        cota=np.asarray(a)
        etiqueta='color' in entrada
        paredes_base={}
        pts=list(a);caras=list(entrada['t'])
        ntecho=len(caras)
        indices=[1]*ntecho
        divisiones=entrada.get('muros',[])
        caras.extend(divisiones)
        indices.extend([0]*len(divisiones))
        for k,r in entrada['l']:
            for j in [k,r]:
                if j not in paredes_base:
                    paredes_base[j]=len(pts)
                    pts.append([*a[j][:2],base])
            c,e=paredes_base[k],paredes_base[r]
            caras.extend([(c,e,r),(c,r,k)])
            indices.extend([0,0])
        v=np.asarray(pts);f=np.asarray(caras,int)
        pivot=cota.mean(axis=0);pivot[2]=base
        va=v[f]
        tramo=va[:,1]-va[:,0]
        horizontal=np.abs(tramo[:,0])>=np.abs(tramo[:,1])
        uv=np.stack([np.where(horizontal[:,None],va[:,:,0],va[:,:,1]),va[:,:,2]],axis=2)/3.54
        uv[:len(entrada['t'])]=va[:len(entrada['t']),:,:2]/3.54
        rgb=tono(['d6cabb','e1d6c6','cac1b6','ded1bb','d8cebc'][(id*31)%5])[:3]
        nt=0
        if 'planos' in entrada:
            for j,k in enumerate(entrada['faldones']):
                a1,b1,peso=entrada['planos'][k]
                pendiente=math.hypot(a1,b1)
                if peso<=.12 or pendiente<.01:continue
                indices[j]=2;nt+=1
                xx,yy=va[j,:,:2].T
                # File PNG del generador en filas ascendentes, Blender lee desde abajo.
                uv[j,:,0]=(xx*b1-yy*a1)/pendiente/2.926
                uv[j,:,1]=-(xx*a1+yy*b1)*math.hypot(1.,pendiente)/pendiente/2.696
        o=pieza(parte,automaticas if etiqueta else com,v-pivot,f,[paredes,ortotecho,barro],indices,uv=uv,color=rgb,validar=True)
        if nt:
            atributo=o.data.color_attributes.new(name='Cubierta',type='BYTE_COLOR',domain='POINT')
            tinte=np.ones((len(v),4),dtype=np.float32)
            tinte[:,:3]=np.clip((np.array(entrada['color'])/255.)**2.2,.085,.73)
            atributo.data.foreach_set('color',tinte.ravel())
            o.data.color_attributes.active_color=o.data.color_attributes['Tinte']
        o['planos']=len(entrada.get('planos',[]));o['teja']=nt;o['medianeras']=len(divisiones)
        resultado['partes']+=int(o['planos']>0)
        resultado['planos']+=o['planos']
        resultado['indicacion_teja']+=int(nt>0)
        resultado['caras_teja']+=nt
        resultado['medianeras']+=len(divisiones)
        o.location=pivot
        o['parte']=id;o['cota_inferior']=base+900
        o['fuente']='Cubierta del vuelo de 2025' if etiqueta else 'Volumen catastral de altura estimada'
        o['estado']='Sin detalle de fachada propio. Teja según orientación y color de los vuelos, pendiente de inspección.' if nt else 'Sin detalle de fachada propio. La cubierta usa proyección aérea del IGN.'
        res[id]=[len(a),len(caras),etiqueta]
    info['cubiertas']=resultado
    info['volumenes']=dict(objetos=len(res),triangulos=sum(k[1]for k in res.values()),cubiertas=sum(k[2]for k in res.values()))
    avance('Partes',info['volumenes'])
edificios()
# Cargar el derivado sin superponer los cuerpos retirados del ensayo
# de 98 partes. La biblioteca de referencia se mantiene inalterada.
def incorporar_casco():
    import leer_casco
    colec=coleccion('08 · Cubiertas del casco · 2025')
    r=dict(partes=0,planos=0,indicacion_teja=0,caras_teja=0,triangulos=0)
    vistos=set()
    for i,tri,(tipo,uv),rgb,npan in leer_casco.caras():
        assert i not in vistos;vistos.add(i)
        p,idx=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
        f=idx.reshape(-1,3);nt=int(sum(tipo==2))
        color=tono(['d6cabb','e1d6c6','cac1b6','ded1bb','d8cebc'][(i*31)%5])[:3]
        parte='Parte_%04d'%i
        # Pivote entero local. La suma restaura las coordenadas del GLB.
        pivote=np.trunc(p.mean(axis=0));pivote[2]=np.floor(np.min(p[:,2]))
        o=pieza(parte,colec,p-pivote,f,[paredes,ortotecho,barro],tipo,uv=uv,color=color,validar=True)
        if nt:
            atr=o.data.color_attributes.new(name='Cubierta',type='BYTE_COLOR',domain='POINT')
            tinte=np.ones((len(p),4),dtype=np.float32)
            tinte[:,:3]=np.clip((np.array(rgb)/255.)**2.2,.085,.73)
            atr.data.foreach_set('color',tinte.ravel())
            o.data.color_attributes.active_color=o.data.color_attributes['Tinte']
        o.location=pivote
        o['parte']=i;o['casco']=True;o['cota_inferior']=float(np.min(p[:,2]))+900
        o['teja']=nt;o['planos']=npan
        o['fuente']='Estudio de la tercera cobertura LiDAR PNOA. Hecho a partir de Casco_2025.glb y los límites del Catastro.'
        o['estado']='Volumen y fachada en estudio. La textura se orienta solo en paños compatibles por color y pendiente.'
        r['partes']+=1;r['planos']+=npan;r['indicacion_teja']+=int(nt>0)
        r['caras_teja']+=nt;r['triangulos']+=len(f)
    informe=leer_casco.leer('Orientaciones')
    actual=leer_casco.leer('Control')
    assert r['triangulos']==actual['triangulos'] and len(vistos)==actual['partes']
    r['geometria']=actual['sha256'];r['tonos']=informe['sha256']
    assert not (vistos & {t for x in leer(aqui/'Exterior/Alzados.json')for t in x['partes']})
    info['casco']=r;avance('Casco',r)
incorporar_casco()
def arboles():
    plantacion=np.fromfile(d/'Arbolado.f32','<f4').reshape(-1,36)
    assert len(plantacion)==puente['vegetacion']['copas']
    prototipos=leer(d/'Prototipos.json')
    # Un solo nivel fijo por grupo en el estudio de toda la villa. Se conserva
    # la copa más detallada en las estaciones cercanas de los alzados de Blender.
    pos=plantacion[:,27:29]
    dmin=np.min([np.linalg.norm(pos-q['pie'],axis=1) for q in leer(d/'Estaciones.json')if q.get('pie')],axis=0)
    niveles=1+(dmin<146).astype(int)+(dmin<63).astype(int)+(dmin<27).astype(int)
    copa=tintes.hoja(True);tronco=tintes.hoja(False)
    informe={}
    for tipo,disenio,offset in [('Copa',copa,0),('Tronco',tronco,12)]:
        conteo=0;tri=0
        for n in [1,2,3,4]:
            seleccion=np.flatnonzero((niveles==n)&(plantacion[:,offset:offset+12]!=0).any(axis=1))
            datos=prototipos[tipo+str(n)]
            p=np.asarray(datos['v'],'f4').reshape(-1,3)
            q=np.asarray(datos['t'],'i4').reshape(-1,3)
            uv=np.asarray(datos['uv'],'f4').reshape(-1,2)[q]
            luz=np.asarray(datos['luz'],'f4').reshape(-1,3)
            for ini in range(0,len(seleccion),max(1,111000//len(q))):
                ids=seleccion[ini:ini+max(1,111000//len(q))]
                x=plantacion[ids]
                pos=x[:,offset:offset+12].reshape(-1,3,4)
                pts=(p@pos[:,:,:3].transpose(0,2,1)+pos[:,None,:,3]).reshape(-1,3)
                caras=(q[None]+len(p)*np.arange(len(ids),dtype='<i4')[:,None,None]).reshape(-1,3)
                col=x[:,24:27] if not offset else np.tile(np.asarray(tono('937f69')[:3]),(len(ids),1))
                color=(col[:,None,:]*luz[None]).reshape(-1,3)
                m=pieza('%s · nivel %d · grupo %05d'%(tipo,n,ini),vegetacion,pts,caras,[disenio],suave=True,uv=np.tile(uv,(len(ids),1,1)),color=color)
                m['representación']='Proyección de copas, escala desde el vuelo de 2025. Bases y siluetas aproximadas, sin identificación de especie.'
                m['índices']=ids.astype(int).tolist()
                conteo+=len(ids);tri+=len(caras)
        informe[tipo]=dict(grupos=conteo,triangulos=tri)
    info['plantacion']=informe
    avance('Vegetación',informe)
arboles()

def ambiente(hora):
    # Misma convención solar que los alzados. La temperatura y la turbidez
    # representan una condición hipotética de octubre. No datan las fotos.
    solar=radians(15*(hora-12));lat=radians(41.297);dec=radians(-9.45)
    v=Vector((-cos(dec)*sin(solar),cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(solar),sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(solar)))
    sol=bpy.data.lights.new('Octubre · sol local','SUN')
    sol.energy=3.48;sol.angle=radians(1.39);sol.color=(1,.882,.721)
    obj=bpy.data.objects.new(sol.name,sol);luz.objects.link(obj)
    obj.location=v*640;obj.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    obj['hora_solar']=hora
    w=s.world=bpy.data.worlds.new('Cielo de otoño')
    w.use_nodes=True;nt=w.node_tree;nd=nt.nodes;link=nt.links.new
    fondo=nd.get('Background')
    fondo.location=(40,212)
    fondo.inputs['Color'].default_value=(.73,.829,1.,1)
    fondo.inputs['Strength'].default_value=.832
    aire=nd.new('ShaderNodeBackground');aire.location=(42,479)
    aire.inputs['Strength'].default_value=.268
    cielo=nd.new('ShaderNodeTexSky');cielo.sky_type='NISHITA'
    cielo.location=(-324,620)
    cielo.sun_elevation=math.asin(v.z)
    cielo.sun_rotation=atan2(v.x,v.y)
    cielo.sun_disc=False;cielo.altitude=980;cielo.air_density=1.46;cielo.dust_density=2.15
    link(cielo.outputs[0],aire.inputs[0])
    path=nd.new('ShaderNodeLightPath');path.location=(60,-17)
    m=nd.new('ShaderNodeMixShader');m.location=(338,254)
    link(path.outputs['Is Camera Ray'],m.inputs[0])
    link(fondo.outputs['Background'],m.inputs[1]);link(aire.outputs['Background'],m.inputs[2])
    nd.get('World Output').location=(616,250)
    link(m.outputs[0],nd.get('World Output').inputs[0])
    s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.max_bounces=3
    s.cycles.transparent_max_bounces=12;s.cycles.use_denoising=False
    s.cycles.adaptive_threshold=.026;s.cycles.adaptive_min_samples=9
    s.render.threads_mode='FIXED';s.render.threads=2
    s.render.resolution_x=1440;s.render.resolution_y=878;s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    # Veladura calculada por el motor a partir de la distancia de cada rayo.
    w.mist_settings.start=86;w.mist_settings.depth=2500
    w.mist_settings.falloff='LINEAR';s.view_layers[0].use_pass_mist=True
    s.use_nodes=True
    nt=s.node_tree;nd=nt.nodes;link=nt.links.new
    nd.clear()
    r=nd.new('CompositorNodeRLayers');r.location=(-470,85)
    alfa=nd.new('CompositorNodeMath');alfa.operation='MULTIPLY';alfa.location=(-189,-124)
    alfa.inputs[1].default_value=.424;link(r.outputs['Mist'],alfa.inputs[0])
    mixto=nd.new('CompositorNodeMixRGB');mixto.location=(41,75)
    link(alfa.outputs[0],mixto.inputs[0]);link(r.outputs['Image'],mixto.inputs[1])
    mixto.inputs[2].default_value=(.48,.555,.651,1)
    out=nd.new('CompositorNodeComposite');out.location=(288,108)
    link(mixto.outputs[0],out.inputs[0])
    # La cenital y el vuelo general se pueden ver sin bruma deslizando el
    # parámetro del nodo. Un valor bajo permite comparar los dos entornos.
    alfa.name='Perspectiva atmosférica'
ambiente(11.5)
def camara(prefijo,i,q,o,direccion,fov):
    n=prefijo+'%02d · '%i+q['nombre']
    data=bpy.data.cameras.new(n)
    ob=bpy.data.objects.new(n,data);visita.objects.link(ob)
    data.clip_end=7200;data.clip_start=.052 if prefijo=='P'else .28
    data.display_size=.38
    data.sensor_fit='VERTICAL';data.sensor_height=24
    data.lens=12/tan(radians(fov/2))
    ob.location=o
    if i==1 and prefijo=='V':
        data.type='ORTHO';data.ortho_scale=q['radio']
        ob.rotation_euler=(0,0,0)
    else:ob.rotation_euler=Vector(direccion).to_track_quat('-Z','Y').to_euler()
    info['camara'].append(dict(nombre=n,xyz=list(o),direccion=list(Vector(direccion).normalized()),tipo=data.type,lente_mm=data.lens))
    return ob
camaras={}
for i,q in enumerate(leer(d/'Estaciones.json')):
    eye=Vector(q['ojoAereo']);destino=Vector([*q['centro'],q['suelo']])
    camaras['V%02d'%i]=camara('V',i,q,eye,destino-eye,51)
    if 'pie' in q:
        ang=q['angulo'];inc=q['inclinacion']
        camaras['P%02d'%i]=camara('P',i,q,[*q['pie'],q['ojos']],(sin(ang)*cos(inc),cos(ang)*cos(inc),sin(inc)),56)
# Marcadores de cámara individuales para saltar con las flechas de la línea temporal.
s.frame_start=1;s.frame_end=len(camaras)
for i,n in enumerate(['V00']+[k for k in camaras if k!='V00'],1):
    m=s.timeline_markers.new(camaras[n].name,frame=i);m.camera=camaras[n]
s.frame_set(1)
s.camera=camaras['V00']
s.render.image_settings.file_format='PNG'
s['cámaras']='V para vista aérea. P a pie. El número corresponde al índice del lugar en la visita. Fotograma 1 en el casco. Cada fotograma siguiente cambia de cámara.'
for pantalla in bpy.data.screens:
    for area in pantalla.areas:
        if area.type=='VIEW_3D':
            espacio=area.spaces.active
            espacio.overlay.show_floor=False;espacio.overlay.show_extras=False
            espacio.overlay.show_axis_x=False;espacio.overlay.show_axis_y=False
            espacio.clip_end=7800;espacio.clip_start=.05
            espacio.shading.color_type='VERTEX';espacio.shading.show_cavity=True
            espacio.region_3d.view_distance=374
            espacio.region_3d.view_location=(10,20,87.75)
            espacio.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
# Las bibliotecas se conservan relativas al nuevo fichero, incluso al crear
# una copia de revisión fuera de la raíz del proyecto.
for i in bpy.data.images:
    if i.library or not i.filepath or i.source!='FILE':continue
    if i.packed_file:
        if i.filepath_raw.startswith('//Barbacana/'):
            i.filepath_raw=relativo(geom/i.filepath_raw[2:])
        continue
    f=Path(bpy.path.abspath(i.filepath))
    assert f.is_file(),f
    i.filepath_raw=relativo(f)
    info['texturas'][f.name]=sha(f)
for lib in bpy.data.libraries:
    assert not lib.parent
    lib.filepath=relativo(Path(lib.filepath).resolve())
aviso=bpy.data.texts.new('ABRIR · SEPÚLVEDA')
aviso.write("""SEPÚLVEDA   |   Visita de la villa
Recorre las vistas con izquierda y derecha en la línea temporal.
Usa 0 del teclado numérico para entrar en la cámara y F12 para calcular los materiales.
El color sólido del editor es una ayuda. La ortofoto y el follaje se ven en el render.
Este montaje vincula el estudio del centro y los alzados de la villa con rutas relativas.
Conserva las carpetas del proyecto. Los exteriores se editan en cada fichero de origen.
Las partes neutras tienen un material de volumen sin ventanas añadidas. Las texturas son ensayos.
Las esquinas y los movimientos verticales del terreno se conservan a escala métrica.
Revisa las propiedades personalizadas de la escena para las fuentes.
""")
bpy.context.view_layer.update()
for ob in s.objects:ob.select_set(False)
avance('Preparado',len(s.objects),len(info['texturas']),len(camaras))
archivo=dest/info['archivo']
bpy.ops.wm.save_as_mainfile(filepath=str(archivo),compress=True,relative_remap=False)
info['sha256']=sha(archivo)
(dest/'Estudio_Villa.json').write_text(json.dumps(info,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
avance('Guardado',archivo,archivo.stat().st_size,info['sha256'])
