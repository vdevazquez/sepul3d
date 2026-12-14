"""Intercambio del ramaje con Blender y Unreal. Usar geometria.mjs como origen.
   node ../geometria.mjs Curva > /tmp/ramaje.json
   blender -b --factory-startup --python-exit-code 1 --python intercambio.py -- /tmp/ramaje.json
"""
import bpy
import numpy as np
from pathlib import Path
import base64,json,sys,hashlib,struct
R=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text('utf8'))
def guardar(p,v):(R/p).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=lambda t:t.tolist())+'\n')
def emision(tipo,nodos):
    v=nodos.new(type=tipo)
    return v
def material(nombre,matriz=None):
    mat=bpy.data.materials.new('Ramaje · '+nombre);mat.use_nodes=True
    nd=mat.node_tree.nodes;conecta=mat.node_tree.links.new
    pr=nd.get('Principled BSDF');pr.location=(430,0)
    pr.inputs['Roughness'].default_value=.82
    nd.get('Material Output').location=(740,0)
    col=emision('ShaderNodeVertexColor',nd);col.layer_name='Color';col.location=(-365,225)
    if matriz is not None:
        txt=emision('ShaderNodeTexImage',nd);txt.image=matriz;txt.location=(-390,-90);txt.interpolation='Linear'
        mult=emision('ShaderNodeMixRGB',nd);mult.location=(180,200);mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.
        conecta(col.outputs['Color'],mult.inputs[1]);conecta(txt.outputs['Color'],mult.inputs[2])
        conecta(mult.outputs[0],pr.inputs['Base Color'])
        recorte=emision('ShaderNodeMath',nd);recorte.name='Umbral de las ramillas';recorte.operation='GREATER_THAN'
        recorte.inputs[1].default_value=.34;recorte.location=(190,-145)
        conecta(txt.outputs['Alpha'],recorte.inputs[0]);conecta(recorte.outputs[0],pr.inputs['Alpha'])
    else:conecta(col.outputs['Color'],pr.inputs['Base Color'])
    if hasattr(mat,'use_backface_culling'):mat.use_backface_culling=nombre=='Madera'
    return mat
def agregar(coleccion,nombre,x,t,c,uv,mat,suave=False):
    nom='Ramaje · '+nombre
    assert np.isfinite(x).all()and np.isfinite(c).all()and np.isfinite(uv).all()
    m=bpy.data.meshes.new(nom);m.from_pydata(x.tolist(),[],t.tolist());m.update()
    assert not m.validate()
    o=bpy.data.objects.new(nom,m);coleccion.objects.link(o)
    color=m.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    color.data.foreach_set('color',np.column_stack((c,np.ones(len(x)))).astype(np.float32).ravel())
    m.color_attributes.active_color_index=0
    capa=m.uv_layers.new(name='UVMap')
    capa.data.foreach_set('uv',np.asarray(uv[t.ravel()],np.float32).ravel())
    if suave:m.polygons.foreach_set('use_smooth',np.ones(len(t),dtype=np.bool_))
    m.materials.append(mat)
    o['sha256_datos']=sha(R/'Ramaje.json');o['sha256_modulo']=sha(R/'ramaje.js')
    o['colision']=False
    o['observacion']='Volumen LiDAR 2025. Apoyos y ramificaciones interpretados. Sin identificación de ejemplares.'
    return o
def original(tex):
    imagen=bpy.data.images.new('Ramaje · Máscara y nervaduras procedimentales',width=256,height=256,alpha=True,float_buffer=False)
    imagen.colorspace_settings.name='Non-Color';imagen.alpha_mode='STRAIGHT'
    imagen.pixels.foreach_set(np.float32(tex.ravel())/255.)
    imagen.update();imagen.file_format='PNG';imagen.pack()
    assert imagen.packed_file is not None
    return imagen
def tallo(d,co,nom='Madera'):
    x=np.asarray(d['ramas']['xyz']);t=np.asarray(d['ramas']['tri']).reshape(-1,3)
    c=np.asarray(d['ramas']['rgb']).reshape(-1,3)
    return agregar(co,nom,x,t,c,x[:,[0,2]],material(nom),True)
def indices(base,cuantos,paso):
    return (base[None]+paso*np.arange(cuantos)[:,None,None]).reshape(-1,3)
def detalle(d,co):
    tx=np.frombuffer(base64.b64decode(d['rgba']),dtype=np.uint8).reshape((256,256,4))
    mat=material('Hojas',original(tx));u=np.array(d['hoja']['uv']).reshape(-1,2)
    tr=np.array(d['hoja']['tri']).reshape(-1,3)
    n=d['niveles'][0]
    for j,f in enumerate(n['grupos']):
        x=np.asarray(f).reshape(-1,3)
        c=np.asarray(n['tintes'][j]).reshape(-1,3)
        m=agregar(co,['Follaje','Relleno'][j],x,indices(tr,len(c),len(u)),np.repeat(c,len(u),axis=0),np.tile(u,(len(c),1)),mat,True)
        m.visible_shadow=not j
    return tx
def formas(nervios,r):
    # Pie, laterales y punta de cada fronda. Catorce formas de dos caras por ramilla.
    a,b=nervios[:,:2],nervios[:,2:4]
    lateral=(b-a)[:,::-1]*[-1,1]
    lateral*=r
    lateral[0]*=.054
    mitad=a*.43+b*.57
    return np.clip(np.stack((a,mitad-lateral,b,mitad+lateral),axis=1),0,1)
def aspecto(lamina):
    n=256;Y,X=np.mgrid[:n,:n]+.5;X/=n;Y/=n
    lleno=np.zeros((n,n),bool)
    for lado in lamina:
        a=np.ones((n,n),bool)
        for u,v in zip(lado,np.roll(lado,-1,axis=0)):
            dx,dy=v-u
            a&=dx*(Y-u[1])>=dy*(X-u[0])
        lleno|=a
    return lleno
def proyectar(d,q):
    # Interpolar la geometría UV ya doblada del motor. El calado se resuelve en la malla.
    u=np.array(d['hoja']['uv']).reshape(-1,2)
    tr=np.array(d['hoja']['tri']).reshape(-1,3)
    f=np.zeros((len(q),len(u)))
    for a in tr:
        z=np.column_stack((u[a],np.ones(3)))
        p=np.column_stack((q,np.ones(len(q))))@np.linalg.inv(z)
        mask=(p>-.000001).all(axis=1)
        f[mask]=0;f[np.ix_(mask,a)]=p[mask]
    assert np.allclose(f.sum(axis=1),1)
    return f
def calado(d,tx,co):
    n=d['niveles'][0]
    nervios=np.asarray(d['nervios'])/256
    assert len(nervios)==14
    objetivo=np.mean(tx[:,:,3]>86)
    a=.05;b=.82
    for _ in range(13):
        mit=(a+b)*.5
        if aspecto(formas(nervios,mit)).mean()<objetivo:a=mit
        else:b=mit
    f=formas(nervios,(a+b)*.5)
    cobertura=aspecto(f)
    uv=f.reshape(-1,2)
    assert np.linalg.norm(np.diff(f,axis=1),axis=2).min()>1.e-5
    pesos=proyectar(d,uv)
    fac=indices(np.array([[0,1,2],[0,2,3]]),len(f),4)
    # Estimar el tono medio del limbo original, conservando el ancho del nervio central oscuro.
    paleta=np.mean(tx[tx[:,:,3]>86,:3],axis=0)/255.
    banda=np.repeat(paleta[None],len(f),axis=0)
    banda*=np.linspace(.89,1.08,len(f))[:,None]
    banda[0]=[.59,.41,.25]
    mat=material('Ramillas')
    for j,grupo in enumerate(n['grupos']):
        ramas=np.asarray(grupo);tintes=np.asarray(n['tintes'][j]).reshape(-1,3)
        x=(pesos@ramas).reshape(-1,3)
        t=indices(fac,len(ramas),len(uv))
        rgb=(tintes[:,None]*banda).reshape(-1,3)
        rgb=np.repeat(rgb,4,axis=0)*np.tile([.77,1.1,1.06,.92],len(rgb))[:,None]
        agregar(co,['Follaje','Relleno'][j],x,t,rgb,np.tile(uv,(len(ramas),1)),mat)
    return dict(nervios=len(f),ancho_relativo=mit,cobertura_mascara_pct=round(float(objetivo)*100,3),cobertura_geometrica_pct=round(float(cobertura.mean())*100,3))
def nueva():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
    s['crs']='ETRS89 / UTM 30N. Coordenadas locales en metros, origen (437250,4572050,900).'
    co=bpy.data.collections.new('Ramaje');s.collection.children.link(co)
    return co
def crear(dato):
    d=leer(dato);co=nueva()
    assert d['rama']=='Curva'
    tallo(d,co);tx=detalle(d,co)
    co['datos']=sha(R/'Ramaje.json');co['modulo']=sha(R/'ramaje.js')
    co['creditos']=leer(R/'Ramaje.json')['credito']
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(R/'Ramaje.blend'),compress=True)
    co=nueva();tallo(d,co);metrica=calado(d,tx,co)
    bpy.ops.export_scene.gltf(filepath=str(R/'Ramaje_UE.glb'),export_format='GLB',export_yup=True,export_animations=False,
        export_cameras=False,export_lights=False,export_extras=True,export_vertex_color='ACTIVE',export_normals=True,export_texcoords=True,
        export_copyright=leer(R/'Ramaje.json')['credito'])
    binary=(R/'Ramaje_UE.glb').read_bytes()
    doc=json.loads(binary[20:20+struct.unpack_from('<I',binary,12)[0]])
    prim=[p for m in doc['meshes']for p in m['primitives']]
    malla=dict(vertices=sum(doc['accessors'][p['attributes']['POSITION']]['count']for p in prim),triangulos=sum(doc['accessors'][p['indices']]['count']//3 for p in prim),primitivas=len(prim),bytes=len(binary))
    guardar('Ramaje_UE.json',dict(malla=malla,proyecto='Subida de El Salvador · Cierre de 0506 y 0507',sustituye_visual=[],sobre_parte=[506,507],colision=False,escala_m=1.,color_lineal=True,
        limites='El material de prueba de Unreal usa frondas caladas por geometría con doble cara. La malla conserva los 14 nervios principales de cada ramilla. Volumen interpretado sin especie ni número de troncos certificados.',
        control=metrica,datos_sha256=sha(R/'Ramaje.json'),modulo_sha256=sha(R/'ramaje.js'),credito=leer(R/'Ramaje.json')['credito']))
    return metrica
if __name__=='__main__':print(crear(sys.argv[-1]))
