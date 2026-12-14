"""Abrir la copia de Blender y el GLB. Verificar los tres visores y la huella de cada tramo."""
import bpy,sys,struct,hashlib,os,json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent
S=Path(os.environ.get('SALIDA',R)).resolve()
glb=Path(os.environ.get('MURO_GLB',R.parent/'Margen_ensayo.glb'))
def leer(f):return json.loads(Path(f).read_text('utf8'))
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
obra=leer(glb.with_suffix('.json'))
col=leer(R/'prismas_ladera.json')
assert len(col)==43
for k,f in [('control','Alineacion.json'),('acabado','ES01_ladera.json'),('prismas','prismas_ladera.json')]:
    assert obra['sha_'+k]==sha(R/f)
bpy.ops.wm.open_mainfile(filepath=str(glb.with_suffix('.blend')))
contexto=next(o for o in bpy.data.objects if o.type=='MESH'and 'Contexto' in o.name)
terreno=BVHTree.FromObject(contexto,bpy.context.evaluated_depsgraph_get())
def suelo(x,y):
    hit=terreno.ray_cast(Vector([x,y,140]),Vector((0.,0.,-1.)),70.)
    return hit[0][2]
vistas={}
for v in leer(R/'Vistas.json'):
    cam=next(o for o in bpy.data.objects if o.type=='CAMERA'and o.name.startswith(v['id']))
    ori=cam.matrix_world.translation;mir=Vector(v['mira'])-ori
    eje=cam.matrix_world.to_quaternion()@Vector((0.,0.,-1.))
    error=(mir.normalized()-eje).length
    altura=ori.z-suelo(ori.x,ori.y)
    assert (ori-Vector(v['origen'])).length<.000015
    assert error<.000006 and abs(altura-1.65)<.002
    vistas[v['id']]=dict(error_direccion=error,altura_m=altura,focal_mm=cam.data.lens)
bpy.ops.wm.read_factory_settings(use_empty=True)
d=glb.read_bytes()
l=struct.unpack_from('<I',d,12)[0]
doc=json.loads(d[20:20+l])
assert len(doc['nodes'])==len(doc['meshes'])==1
def acc(i):
    a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
    k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    tip={5126:'<f4',5125:'<u4',5123:'<u2',5121:'<u1'}[a['componentType']]
    x=np.frombuffer(d,dtype=tip,offset=28+l+a.get('byteOffset',0)+b.get('byteOffset',0),count=k*a['count']).reshape(-1,k)
    assert np.isfinite(x).all()
    return x
m=doc['meshes'][0]['primitives'][0];h=m['attributes']
xyz=acc(h['POSITION'])+np.asarray(doc['nodes'][0]['translation'])
v=xyz[:,[0,2,1]]*[1.,-1.,1.]
idx=acc(m['indices']).reshape(-1,3)
uv=acc(h['TEXCOORD_0']);rgb=acc(h['COLOR_0']);n=acc(h['NORMAL'])
assert len(uv)==len(v)==len(rgb)==len(n)
assert np.ptp(uv,axis=0).min()>.01 and np.ptp(rgb[:,:3],axis=0).min()>.01
norm=np.max(np.abs(np.linalg.norm(n,axis=1)-1))
ar=np.linalg.norm(np.cross(v[idx[:,1]]-v[idx[:,0]],v[idx[:,2]]-v[idx[:,0]]),axis=1)/2.
assert norm<.001 and ar.min()>0.
bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
o=next(o for o in bpy.data.objects if o.type=='MESH')
p=np.array([tuple(o.matrix_world@x.co)for x in o.data.vertices])
er=np.max(np.abs(p-v))
assert er<.000012,er
alturas=np.array([suelo(x,y)for x,y,z in v])
def fuera(c):
    q=np.array(c['puntos']);a=q-np.roll(q,1,axis=0)
    d=np.linalg.norm(a,axis=1)
    assert np.min(d)>.0005
    normal=a[:,[1,0]]*[1,-1]/d[:,None]
    return np.max(v[:,:2]@normal.T-(q*normal).sum(axis=1),axis=1)
anillos=np.stack([fuera(c)for c in col])
k=np.argmin(anillos,axis=0)
externos=anillos.min(axis=0)
bajo=np.min(np.where(anillos<1e-4,np.array([c['Zinferior']for c in col])[:,None],np.inf),axis=0)
alto=np.max(np.where(anillos<1e-4,np.array([c['Zsuperior']for c in col])[:,None],-np.inf),axis=0)
visible=v[:,2]>alturas
exceso=max(0.,float(np.max(v[:,2]-alto)))
excavado=max(0.,float(np.max((bajo-v[:,2])[visible])))
resultado={'version':bpy.app.version_string,'sha256_glb':sha(glb),'sha256_blend':sha(glb.with_suffix('.blend')),'vistas':vistas,
            'vertices':len(v),'caras':len(idx),'area_minima_m2':float(ar.min()),'error_norma':float(norm),'rango_uv':np.ptp(uv,axis=0).tolist(),
            'reapertura_error_m':float(er),'maximo_fuera_prismas_xy_m':float(np.max(externos)),'maximo_encima_de_corona_m':exceso,'maximo_bajo_zinferior_visible_m':excavado,
            'muestras_por_prisma':np.bincount(k).tolist(),'vertices_sobre_rasante':int(visible.sum())}
print(resultado)
assert np.max(externos)<.0001 and exceso<.0001 and excavado<.0001
(S/'Reapertura.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
