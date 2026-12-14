"""Revisión en una copia de la prueba occidental. No exporta a ningún recurso activo."""
import os,sys,bpy,bmesh,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
AQUI=Path(__file__).resolve().parent
OP=Path(os.getenv('OP',Path(__file__).resolve().parent.parent/'Frentes/Bordes/Pavimento/OpticaPuertas')).resolve()
ART=OP.parents[4]
sys.path.insert(0,str(ART/'Geometria'))
from taller import Model,col
def leer(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def guardar(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
def q(v):return np.round(v,7).tolist()
D=leer(AQUI/'Cierre_poniente.json')
def mundo(s,e,z):
    o,t,n=D['ejes']
    return Vector((o[0]+t[0]*s+n[0]*e,o[1]+t[1]*s+n[1]*e,z))
def col_nueva(nombre,off=False):
    grupo=bpy.data.collections.new(nombre)
    bpy.context.scene.collection.children.link(grupo)
    grupo.hide_render=grupo.hide_viewport=off
    return grupo
def enlazar(obj,grupo):
    for antes in list(obj.users_collection):antes.objects.unlink(obj)
    grupo.objects.link(obj)
def bvh(obj):
    m=obj.data;m.calc_loop_triangles()
    return BVHTree.FromPolygons([obj.matrix_world@v.co for v in m.vertices],[f.vertices for f in m.loop_triangles],all_triangles=True)
def medir(obj):
    m=obj.data;m.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(m)
    caras=list(bm.faces);cerrada=all(e.is_manifold for e in bm.edges)
    area=min(f.calc_area()for f in caras)
    bm.free()
    assert cerrada and area>1.e-8 and len(m.uv_layers)==1 and 'Cal'in m.color_attributes
    return dict(nombre=obj.name,vertices=len(m.vertices),triangulos=len(m.loop_triangles),area_minima=round(area,9),uv=len(m.uv_layers.active.data),cerrada=cerrada)
def conjunto(tipo):
    e=D['registros'][tipo]['e'];x0=D['s_centro'];z=D['z_apoyo']
    cuerpo=col_nueva('07 · '+tipo+' · reja '+('en el plano óptico' if tipo=='A' else 'referida al muro de la maqueta'),tipo=='B')
    lineas=col_nueva('08 · '+tipo+' · bandas parciales por contrastar',tipo=='B')
    origen=mundo(x0,e,z)
    def mp(p):return mundo(*p)
    barras=Model(tipo+' Poniente · lectura del hierro',origen,D['creditos'])
    mono=col('353337')
    bandas=D['remates'];h=bandas[0]['z'];a=bandas[0]['alto_provisional_m']
    radio=D['diametro_provisional_m']/2
    for x in D['verticales_s']:
        barras.cyl((x,e,z),(x,e,h-a/2+.002),radio,mono,res=10,mapper=mp)
    # El contacto coincide con el borde geométrico del vano. Sin bisagras inventadas.
    u,v=D['limites_s']
    barras.box(u,v,e-.018,e+.018,h-a/2,h+a/2,mono,'Metal',mp)
    barras.finish(cuerpo)
    for ob in barras.objs:
        ob['advertencia']='El número de barras se basa en máximos visibles. Sección y pie provisionales. No se atribuye forma a los anclajes.'
        ob['profundidad_frente_m']=e;ob['altura_sobre_apoyo_m']=h-z
    marcas=Model(tipo+' Poniente · bandas inferiores',origen,D['creditos'])
    for b in bandas[1:]:
        u,v=b['s'];h=b['z'];a=b['alto_provisional_m']
        marcas.box(u,v,e+.007,e+.020,h-a/2,h+a/2,col('547779'),'Metal',mp)
    marcas.finish(lineas)
    for ob in marcas.objs:ob['advertencia']='Azul. Solo segmentos de contraste de la vista frontal. Puede haber elementos tras la reja. Sin prolongaciones ocultas.'
    return [cuerpo,lineas],barras.objs+marcas.objs
def exportar(obj,archivo):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obj:o.select_set(True)
    bpy.context.view_layer.objects.active=obj[0]
    bpy.ops.export_scene.gltf(filepath=str(archivo),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,
       export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='ACTIVE',export_normals=True,export_texcoords=True,
       export_copyright=D['creditos'])
    return dict(archivo=archivo.name,bytes=archivo.stat().st_size,sha256=sha(archivo))
def cortar(p,t,arboles):
    v=t-p;L=v.length
    ob=[]
    for k,b in arboles.items():
        g=b.ray_cast(p,v.normalized(),L-.001)
        if g[0]is not None:ob.append((g[3],k))
    return min(ob)[1]if ob else 'libre'
def ensayar(tipo,objs,entorno,cams):
    e=D['registros'][tipo]['e'];z=D['z_apoyo']
    arboles={k:bvh(obj)for k,obj in entorno.items()}
    cara=arboles['Fábrica de poniente']
    suelo=arboles['Suelo anterior']
    nueva={o.name:bvh(o)for o in objs}
    estad=dict(bloques=[medir(o)for o in objs],interseccion={},perfiles=[],vistas={})
    h=D['remates'][0]['z'];s=D['s_centro']
    for key,arbol in nueva.items():estad['interseccion'][key]={j:len(arbol.overlap(b))for j,b in arboles.items()}
    for x in D['verticales_s']:
        caida=suelo.ray_cast(mundo(x,e,119.),Vector((0.,0.,-1.)))[0]
        assert caida is not None
        estad['perfiles'].append(dict(s=x,terreno=q(caida.z),suelo_menos_metal=q(caida.z-z)))
    for cam in cams:
        eye=cam.matrix_world.translation.copy()
        visible=[]
        for x in D['verticales_s']:
            pruebas=[cortar(eye,mundo(x,e,alt),arboles)for alt in np.linspace(z+.04,h-.03,11)]
            visible.append(sum(u=='libre' for u in pruebas))
        banda=[]
        for m in D['remates']:
            u,v=m['s']
            linea=[cortar(eye,mundo(x,e,m['z']),arboles)for x in np.linspace(u+.01,v-.01,101)]
            banda.append({k:linea.count(k)for k in sorted(set(linea))})
        barra_ventana={}
        # Contrastar solo los rayos que pasan por la apertura del arco en el plano de fábrica.
        for x in np.linspace(s-.80,s+.80,161):
            superior=D['z_arranque_arco']+math.sqrt(D['radio']**2-(x-s)**2)
            for alt in np.linspace(h+.075,superior-.045,22):
                p=mundo(x,0.,alt)
                if cortar(eye,p,arboles)!='libre':continue
                t=p+(p-eye).normalized()*3.
                # El plano de fábrica está en e 0. Se excluyen sus testeros y el intradós.
                canal={k:b for k,b in arboles.items()if k in ['Fábrica de poniente','Suelo anterior','Apoyo provisional']}
                if cortar(eye,t,canal)!='libre':continue
                u=cortar(eye,t,nueva)
                barra_ventana[u]=barra_ventana.get(u,0)+1
        estad['vistas'][str(cam['id'])]=dict(muestras_visibles_por_vertical_de_11=visible,con_alguna_muestra_visible=int(sum(x>0 for x in visible)),bandas_de_101=banda,hueco_superior=barra_ventana)
    return estad
def preparar():
    antes=OP/'Poniente_reja.blend'
    assert sha(antes)==D['fuentes'][antes.name]==leer(OP/'Poniente_reja.json')['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(antes),load_ui=False)
    S=bpy.context.scene
    S.name='Poniente · comparación de dos planos'
    S['advertencia']=D['estado'];S['fuente']=sha(antes)
    fb=bpy.data.objects['Puerta oeste · posición de estudio · Piedra']
    barra_anterior=bpy.data.objects['Puerta oeste · posición de estudio · Metal']
    referencia=col_nueva('06 · Metal anterior hasta la bóveda · desactivado',True)
    enlazar(barra_anterior,referencia)
    perfil=bpy.data.objects['Losa de contraste · oeste']
    sitio=bpy.data.objects['Terreno 2025 · recorte regular']
    contexto={o.name:o for o in S.objects if o.name.startswith('Templo de referencia')and o.type=='MESH'}
    contexto.update({'Fábrica de poniente':fb,'Apoyo provisional':perfil,'Suelo anterior':sitio})
    cams=sorted([o for o in S.objects if o.type=='CAMERA' and 'id'in o],key=lambda u:str(u['id']))
    assert len(cams)==3
    # Los objetos de apoyo son referencias de replanteo vacías y no se renderizan.
    apoyos=col_nueva('09 · Control numérico de jambas y suelo · oculto',True)
    for i,p in enumerate(D['apoyos']):
        a=bpy.data.objects.new('%02d '%(i+1)+p['categoria'],None);apoyos.objects.link(a)
        a.empty_display_type='SPHERE';a.empty_display_size=.022;a.location=mundo(*p['sez'])
        a['sez']=p['sez'];a['uso']='Control de ubicación, sin interpretación del anclaje.'
    items={k:conjunto(k)for k in ['A','B']}
    def activar(k):
        for j,(grupos,obs)in items.items():
            for gg in grupos:gg.hide_viewport=gg.hide_render=j!=k
        referencia.hide_render=referencia.hide_viewport=k!='anterior'
        bpy.context.view_layer.update()
    resultados=dict(original=sha(antes),datos=sha(AQUI/'Cierre_poniente.json'),version=bpy.app.version_string,registros={})
    for k in ('A','B','anterior'):
        activar(k)
        objs=items[k][1]if k!='anterior'else[barra_anterior]
        if k=='anterior':D['registros'][k]={'e':-.32}
        res=ensayar(k,objs,contexto,cams)
        if k!='anterior':res['glb']=exportar(objs,AQUI/f'Poniente_{k}.glb')
        resultados['registros'][k]=res
    activar('A');S.camera=cams[0]
    fund=bpy.data.texts.new('Poniente · lectura y límites');fund.write((AQUI/'PROPUESTA.md').read_text())
    aviso=bpy.data.texts.new('Cómo contrastar las capas')
    aviso.write('Para alternar, activar la pareja 07 y 08 de A o la de B en visor y render. Desactivar las dos al mostrar 06. La colección 09 contiene puntos de control sin volumen. La fábrica y la losa del estudio precedente son comunes. El plano A está referido a los rayos ópticos. El plano B usa la cara exterior de la maqueta.')
    S.render.threads_mode='FIXED';S.render.threads=1;S.cycles.samples=5;S.cycles.use_denoising=False
    S.render.engine='CYCLES';S.render.resolution_percentage=100;S.render.resolution_x=960;S.render.resolution_y=720
    sfile=AQUI/'Poniente_cierre.blend'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(sfile),compress=True,check_existing=False)
    resultados['blender']=dict(sha256=sha(sfile),bytes=sfile.stat().st_size)
    assert sha(antes)==resultados['original']
    guardar(AQUI/'Prueba_poniente.json',resultados)
    if os.environ.get('DIBUJAR')=='1':
        for k in ['A','B','anterior']:
            activar(k)
            for cam in cams:
                if k=='B'and str(cam['id'])=='19':continue
                S.camera=cam;S.render.resolution_y=cam['alto_px']
                S.render.filepath=str(AQUI/f"Poniente_{cam['id']}_{k}.png")
                bpy.ops.render.render(write_still=True)
    print('Original conservado',resultados['original'])
if __name__=='__main__':preparar()
