"""Escena 04 vinculada a 03, con la variante de cinco tabicas de Subida.
Las mallas de suelo y de acabado conservan todos sus datos de origen. La escena
04 omite mediante un modificador nativo las caras que va a reemplazar.
"""
from pathlib import Path
import bpy,sys,os,json,hashlib,numpy as np
from mathutils import Vector
sys.dont_write_bytecode=True
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
S=G.parent/'Subida'
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
firma=leer(aqui/'Tabicas_04.json')
for p,h in firma['fuentes'].items():assert sha(G.parent/p)==h,p
datos=aqui/'Empedrado_04.npz'
assert sha(datos)==firma['derivado']
roca=leer(S/'Tabicas/Visible.json')
continuo=leer(S/'Planeamiento/Perfil_2.json')
campo='Recorte de comparación 04'
def datos_malla(obj):
    t=obj.data
    V=np.empty(len(t.vertices)*3,'f4')
    F=np.empty(len(t.polygons)*3,'i4')
    t.vertices.foreach_get('co',V)
    assert len(t.loops)==len(F)
    t.loops.foreach_get('vertex_index',F)
    return V.reshape(-1,3),F.reshape(-1,3)
def ocupar(A):
    m=np.zeros((610,610),bool)
    i,j=np.array(continuo['celdas']).T
    m[i,j]=True
    r,c=np.floor(305-2*A[:,1]).astype(int),np.floor(305+2*A[:,0]).astype(int)
    return (r>=0)&(r<610)&(c>=0)&(c<610)&m[np.clip(r,0,609),np.clip(c,0,609)]
def mismas(filas,original):
    ref=np.asarray(original['vertices'],'f4')[np.array(original['triangulos'])[:,:3]]
    # Las caras del suelo no se giran durante esta conversión.
    assert len(filas)==len(ref)
    assert {t.tobytes() for t in filas}=={t.tobytes()for t in ref}
def retirar(o,sel,destino):
    m=o.data
    assert len(sel)==len(m.polygons)
    if campo not in m.attributes:m.attributes.new(campo,'BOOLEAN','FACE')
    m.attributes[campo].data.foreach_set('value',np.asarray(sel,dtype='bool'))
    ob=o.copy();ob.name='Exterior 04 · '+o.name
    destino.objects.link(ob)
    arbol=bpy.data.node_groups.new(campo,'GeometryNodeTree')
    arbol.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    arbol.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    fuente=arbol.nodes.new('NodeGroupInput');fuente.location=(-410,120)
    salida=arbol.nodes.new('NodeGroupOutput');salida.location=(290,120)
    borrar=arbol.nodes.new('GeometryNodeDeleteGeometry');borrar.location=(-20,130);borrar.domain='FACE';borrar.mode='ALL'
    mascara=arbol.nodes.new('GeometryNodeInputNamedAttribute');mascara.location=(-410,-130)
    mascara.data_type='BOOLEAN';mascara.inputs['Name'].default_value=campo
    arbol.links.new(fuente.outputs[0],borrar.inputs['Geometry'])
    arbol.links.new(mascara.outputs['Attribute'],borrar.inputs['Selection'])
    arbol.links.new(borrar.outputs['Geometry'],salida.inputs[0])
    ob.modifiers.new('Hueco exacto para la variante de Subida','NODES').node_group=arbol
    ob['caras_omitidas']=int(sel.sum())
    ob['aviso']='Mantener activo el modificador en 04. En la escena 03 se conserva la superficie íntegra de marcha.'
    return ob
def comprobacion(s,q):
    old=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
    viejo=next(o for o in s.objects if o.name.startswith('Apariencia · ES01'))
    nuevos=[o for o in q.objects if o.name.startswith('Exterior 04 · ')]
    assert len(nuevos)==2 and old.name not in q.objects and viejo.name not in q.objects
    assert not any(o.name.startswith(('Exterior 04 · ','Tabicas 04 · ')) for o in s.objects)
    assert set(o.name for o in s.objects if o not in (old,viejo))==set(o.name for o in q.objects if not o.name.startswith(('Exterior 04 · ','Tabicas 04 · ')))
    bpy.context.window.scene=q;bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    resultados={}
    for o in nuevos:
        e=o.evaluated_get(dg)
        n=len(o.data.polygons)-len(e.data.polygons)
        assert n==o['caras_omitidas'] and n in (898,902)
        v,f=datos_malla(e)
        assert not ocupar(v[f].astype(float).mean(1)).any()
        resultados[o.name]=dict(omitidas=n,fuera=len(f))
    nueva=next(o for o in q.objects if o.name.startswith('Tabicas 04 · Piedra'))
    recorte=next(o for o in q.objects if o.name.startswith('Tabicas 04 · ES01'))
    V,F=datos_malla(nueva)
    mismas(V[F],roca)
    assert len(recorte.data.polygons)==firma['triangulos_es01_insertados']
    assert recorte.data.materials[0]==viejo.data.materials[0]
    cam=next(o for o in s.objects if o.name.startswith('C16 ·'))
    assert cam in list(q.objects)
    # Dos superficies de presentación al mismo XY para comparar. Los apoyos
    # verticales no intervienen en la consulta de cotas de la escena de marcha.
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    cambios=[]
    for tri in V[F[np.asarray(roca['triangulos'])[:,3]==0]]:
        x,y,z=tri.astype(float).mean(0)
        exito,p,_,_=old.ray_cast(Vector((x,y,180)),Vector((0,0,-1)),distance=220)
        assert exito
        cambios.append(z-p.z)
    assert len(cambios)==5002
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    informe=dict(escena=q.name,camara=cam.name,externos=resultados,caras_suelo=len(F),caras_material=len(recorte.data.polygons),
      unica_copia_de_objetos_restantes=True,huella=sha(aqui/'Tabicas_04.json'),
      diferencia_centros_m=np.round(np.quantile(cambios,[0,.05,.50,.95,1]),7).tolist(),
      control='Mínimo, p05, mediana, p95 y máximo en los centros de los 5.002 triángulos no verticales respecto de 03. El dibujo del material tiene su propia separación de 4 mm.')
    (aqui/'Contraste_04.json').write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
    print(informe)
def insertar(s):
    old=next(o for o in s.objects if o.name.startswith('Rasante de ensayo'))
    viejo=next(o for o in s.objects if o.name.startswith('Apariencia · ES01'))
    V,F=datos_malla(old)
    sel=ocupar(V[F].astype(float).mean(1))
    mismas(V[F[sel]],continuo)
    q=s.copy()
    q.name='04 · Subida · cinco tabicas de ensayo'
    q['aviso']='Presentación alternativa. Para cotas de circulación, cambiar a 03. Se conserva la misma C16 en las dos escenas.'
    q['procedencia']='Subida/Tabicas/Visible.json · '+sha(S/'Tabicas/Visible.json')
    s['comparar']='La escena 04 muestra las cinco tabicas en lugar del perfil de marcha. Para comparar usar C16 en ambas.'
    for o in list(q.collection.objects):q.collection.objects.unlink(o)
    for o in s.collection.objects:q.collection.objects.link(o)
    for c in list(q.collection.children):q.collection.children.unlink(c)
    for c in s.collection.children:
        if old.name not in c.objects and viejo.name not in c.objects:q.collection.children.link(c);continue
        destino=bpy.data.collections.new('04 · '+c.name)
        q.collection.children.link(destino)
        for o in c.objects:
            if o not in (old,viejo):destino.objects.link(o)
    for n in q.node_tree.nodes:
        if n.type=='R_LAYERS' and n.scene==s:n.scene=q
    cambio=bpy.data.collections.new('04 · Sustitución local · 121 celdas')
    q.collection.children.link(cambio)
    objetos=np.load(datos,allow_pickle=False)
    retirar(old,sel,cambio)
    retirar(viejo,objetos['retirar'],cambio)
    m=bpy.data.meshes.new('Tabicas 04 · Piedra y rasante')
    m.from_pydata(roca['vertices'],[],[t[:3]for t in roca['triangulos']]);m.update()
    assert not m.validate()
    base=bpy.data.objects.new(m.name,m);cambio.objects.link(base)
    m.materials.append(old.data.materials[0])
    mat=bpy.data.materials.new('Piedra · cinco tabicas · provisional')
    mat.diffuse_color=(.266,.238,.208,1)
    m.materials.append(mat)
    tipo=np.ascontiguousarray(np.array(roca['triangulos'],'i4')[:,3])
    m.polygons.foreach_set('material_index',tipo)
    m.polygons.foreach_set('use_smooth',np.ascontiguousarray(tipo==0))
    base['uso']='Perfil visual opcional de 04. No interviene en las cotas de marcha.'
    m=bpy.data.meshes.new('Tabicas 04 · ES01')
    P=objetos['vertices'];m.from_pydata(P.tolist(),[],objetos['caras'].tolist());m.update()
    assert not m.validate()
    m.materials.append(viejo.data.materials[0])
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
    uv=m.uv_layers.new(name='ES01 · mismo eje y escala que 03')
    tex=np.c_[P[:,:2],np.ones(len(P))]@objetos['uv'].T
    for k in m.loops:uv.data[k.index].uv=tex[k.vertex_index]
    dibujo=bpy.data.objects.new(m.name,m);cambio.objects.link(dibujo)
    dibujo.visible_shadow=False
    dibujo['uso']='Empedrado gráfico de 04 con separación de 4 mm respecto del apoyo. Sin colisión.'
    q.camera=next(o for o in s.objects if o.name.startswith('C16 ·'))
    return q
s=next(s for s in bpy.data.scenes if s.name.startswith('03 ·'))
if '--solo-verificar' in sys.argv:
    q=next(s for s in bpy.data.scenes if s.name.startswith('04 ·'))
    comprobacion(s,q)
else:
    assert not any(t.name.startswith('04 ·')for t in bpy.data.scenes)
    q=insertar(s);comprobacion(s,q)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
