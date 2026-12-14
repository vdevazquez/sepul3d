"""Superficie abierta del único tramo con apoyos laterales próximos a tres cotas.
Uso en una escena Blender independiente. No escribir en el terreno ni en el catálogo.
"""
from pathlib import Path
import bpy,hashlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
R=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256((R/f).read_bytes()).hexdigest()
def q(x):return round(float(x),8)
def guardar(p,v):(R/p).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=lambda t:t.tolist())+'\n')
def datos():
    d=json.loads((R/'Contencion.json').read_text())
    pm=d['paño']
    X=np.array(pm['xyz_filas'])
    s=np.array(pm['secciones'])[:,0]
    P=np.loadtxt(R/'Apoyos.csv',skiprows=1,delimiter=',')
    assert len(P)==d['sectores'][2]['cara']['simples']['n']
    assert np.isfinite(X).all()
    rows,cols,_=X.shape
    idx=np.arange(rows*cols).reshape(rows,cols)
    a=idx[:-1,:-1]
    tri=np.stack([a,a+1,a+cols+1,a,a+cols+1,a+cols],axis=-1).reshape(-1,3)
    # U en metros desarrollados sobre la primera línea de campaña y V en metros de sección.
    # V decrece para que la orientación en UV coincida con la normal exterior.
    U=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(X[:,0],axis=0),axis=1))]
    V=np.c_[np.zeros(rows),np.cumsum(np.linalg.norm(np.diff(X,axis=1),axis=2),axis=1)]
    uv=np.column_stack([np.repeat(U,cols),(-V).ravel()])
    xyz=X.reshape(-1,3)
    vv=xyz[tri]
    norm=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0])
    area=np.linalg.norm(norm,axis=1)*.5
    norm/=(2*area[:,None])
    assert (area>1.e-7).all() and (norm[:,2]>0.).all()
    ext=np.tile(np.repeat(np.arange(cols-1),2),rows-1)==cols-2
    directriz=X[-1,0,:2]-X[0,0,:2]
    derecha=directriz[::-1]*[1.,-1.]/np.linalg.norm(directriz)
    assert (norm[ext,:2]@derecha>.97).all()
    ua,ub,uc=uv[tri].transpose(1,0,2);e=ub-ua;f=uc-ua
    assert (e[:,0]*f[:,1]-e[:,1]*f[:,0]>0).all()
    contorno=np.sort(np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1)
    frec=np.unique(contorno,axis=0,return_counts=True)[1]
    assert frec.max()==2 and (frec==1).sum()==2*(rows+cols-2)
    bvh=BVHTree.FromPolygons(xyz.tolist(),tri.tolist(),all_triangles=True)
    err=np.array([bvh.find_nearest(Vector(p[:3]))[3]for p in P])
    estado=dict(uso=pm['alcance'],blender=bpy.app.version_string,hash_entrada={f:sha(f)for f in ['Contencion.json','Apoyos.csv']},
        vertices=len(xyz),triangulos=len(tri),aristas_abiertas=int((frec==1).sum()),longitud_en_planta_m=q(s[-1]-s[0]),
        area_total_m2=q(area.sum()),area_exterior_m2=q(area[ext].sum()),area_minima_m2=q(area.min()),normal_z_minima=q(norm[:,2].min()),
        uv='U en metros desde el primer extremo, V en metros desarrollados de la sección con el signo invertido. Tintes diagnósticos.',
        ajuste_14_ecos=dict(tipo='Distancia mínima 3D a la malla. Se emplearon estos puntos en el ajuste. No son una muestra independiente.',n=len(err),
           mediana_m=q(np.median(err)),maxima_m=q(np.max(err)),p95_m=q(np.quantile(err,.95)),por_apoyo_m=err.round(6)),credito=d['credito'])
    return xyz,tri,uv,P,estado,cols
def malla(nombre,V,T,co):
    m=bpy.data.meshes.new(nombre);m.from_pydata(V.tolist(),[],T.tolist());m.update();assert not m.validate()
    o=bpy.data.objects.new(nombre,m);co.objects.link(o)
    o['origen']='ETRS89 EPSG:25830. Origen reducido en (437250,4572050,900) m.'
    o['uso']='Ejercicio de contraste. Superficie abierta sin paso ni colisión. Los puntos clasificados como vegetación requieren comprobación de campo.'
    o['sha256_datos']=sha('Contencion.json')
    return o
def construir():
    V,T,uv,P,f,cols=datos()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    escena=bpy.context.scene;escena.unit_settings.system='METRIC';escena.unit_settings.scale_length=1
    escena.name='Ábside · hipótesis de contención oriental'
    escena['credito']=f['credito'];escena['nota']=f['uso']
    for nombre in ['Superficie de contraste','Ecos del ajuste · clase 3 a 5']:
        col=bpy.data.collections.new(nombre);escena.collection.children.link(col)
    co,aux=list(escena.collection.children)
    o=malla('Paño oriental · estudio',V,T,co);m=o.data
    o['credito']=f['credito']
    c=np.tile([.33,.27,.19],(len(V),1))
    c[np.arange(len(V))%cols<8]=[.07,.29,.285]
    c[np.arange(len(V))%cols==cols-1]=[.49,.23,.09]
    color=m.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    color.data.foreach_set('color',np.c_[c,np.ones(len(V))].astype(np.float32).ravel())
    m.color_attributes.active_color_index=0
    tex=m.uv_layers.new(name='UVMap')
    tex.data.foreach_set('uv',np.asarray(uv[T.ravel()],np.float32).ravel())
    mat=bpy.data.materials.new('Tintes de lectura · sin referencia de color')
    mat.use_nodes=True
    ver=mat.node_tree.nodes.new(type='ShaderNodeVertexColor');ver.layer_name='Color';ver.location=(-350,120)
    mat.node_tree.links.new(ver.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    m.materials.append(mat)
    puntos=malla('14 ecos · sin identificar',P[:,:3],np.empty((0,3),int),aux);puntos.show_in_front=True
    for i,nom in [(6,'Clase'),(7,'Intensidad')]:
        a=puntos.data.attributes.new(name=nom,type='INT',domain='POINT')
        a.data.foreach_set('value',P[:,i].astype(np.int32).ravel())
    aux.hide_render=True;aux.hide_viewport=True
    leyenda=bpy.data.texts.new('LEEME')
    leyenda.write('Contención oriental de El Salvador\n\n'+f['uso']+'\n\nEl verde azulado marca la unión interior provisional. El ocre señala el pie. Los ecos de la segunda colección se pueden consultar en modo edición. Proceden de las clases 3 a 5 de la pasada 7531 y pueden pertenecer a vegetación.\n\n'+f['credito'])
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.shading.type='SOLID';sp.shading.color_type='VERTEX'
            sp.overlay.show_floor=False;sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False;sp.overlay.show_cursor=False
            r=sp.region_3d;r.view_location=Vector(V.mean(axis=0));r.view_distance=11
            r.view_rotation=Vector([-6.5,-2.5,-4.2]).to_track_quat('-Z','Y')
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    blend='Pano_oriental.blend';glb='Pano_oriental.glb'
    bpy.ops.wm.save_as_mainfile(filepath=str(R/blend),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(R/glb),export_format='GLB',use_selection=True,export_extras=True,export_apply=False,export_texcoords=True,export_normals=True)
    bpy.ops.wm.open_mainfile(filepath=str(R/blend))
    o=bpy.data.objects['Paño oriental · estudio']
    f['delta_blend_m']=q(abs(np.array([tuple(v.co)for v in o.data.vertices])-V).max());assert f['delta_blend_m']<.00001
    assert len(bpy.data.objects['14 ecos · sin identificar'].data.vertices)==len(P)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(R/glb),merge_vertices=False)
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(obs)==1
    m=obs[0].data;assert len(m.polygons)==len(T)
    assert m.uv_layers.active and len(m.color_attributes)
    W=np.asarray([tuple(obs[0].matrix_world@v.co)for v in m.vertices])
    centro=W[np.array([tuple(p.vertices)for p in m.polygons])].mean(axis=1)
    dcentro=abs(centro-V[T].mean(axis=1)).max()
    assert dcentro<1.e-5
    # Cada bucle del GLB tiene que conservar su correspondencia, incluso en las aristas duras.
    w=W[np.array([i.vertex_index for i in m.loops])]
    t=np.asarray([tuple(i.uv)for i in m.uv_layers.active.data])
    dx=abs(w-V[T.ravel()]).max();dt=abs(t-uv[T.ravel()]).max()
    assert dx<1.e-5 and dt<1.e-5,(dx,dt)
    f.update(delta_centroides_glb_m=q(dcentro),delta_esquinas_glb_m=q(dx),delta_uv_glb_m=q(dt),vertices_glb=len(W),sha256_salida={a:sha(a)for a in [blend,glb]})
    guardar('Control_blender.json',f)
    print('Validado',f['triangulos'],f['delta_esquinas_glb_m'],f['delta_uv_glb_m'])
if __name__=='__main__':construir()
