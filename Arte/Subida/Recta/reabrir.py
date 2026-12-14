"""Verificación aislada del fichero Blender guardado y de los seis GLB externos. No guarda escenas."""
from pathlib import Path
import bpy,sys,struct,hashlib,os,json
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent
SAL=Path(os.environ.get('RECTA_OUT',D)).resolve()
def fuente(f):return (SAL/f) if (SAL/f).is_file() else D/f
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
obra=json.loads(fuente('Taller.json').read_text())
for k,suma in obra['controles'].items():assert sha(fuente(k+'.json'))==suma
def abrir(f):
    b=Path(f).read_bytes()
    sig,version,tam,l,tag=struct.unpack_from('<4sIII4s',b)
    assert (sig,version,tam,tag)==(b'glTF',2,len(b),b'JSON')
    doc=json.loads(b[20:20+l])
    assert len(doc['nodes'])==len(doc['meshes'])>0
    def acc(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'<u1'}[a['componentType']]
        assert v.get('byteStride',k*np.dtype(t).itemsize)==k*np.dtype(t).itemsize
        x=np.frombuffer(b,dtype=t,offset=28+l+a.get('byteOffset',0)+v.get('byteOffset',0),count=k*a['count']).reshape(-1,k)
        assert np.isfinite(x).all()
        return x
    v=[];tr=[];norma=[]
    pares=[(n,p) for n in doc['nodes'] for p in doc['meshes'][n['mesh']]['primitives']]
    for node,p in pares:
        a=p['attributes']
        pos=acc(a['POSITION'])+np.array(node['translation'])
        normales=acc(a['NORMAL'])
        assert len(pos)==len(normales)==len(acc(a['TEXCOORD_0']))==len(acc(a['COLOR_0']))
        norma.extend(np.linalg.norm(normales,axis=1))
        tri=acc(p['indices']).reshape(-1,3)
        assert tri.max()<len(pos)
        tr.extend(tri.astype('int64')+len(v))
        v.extend(pos[:,[0,2,1]]*[1.,-1.,1.])
    v=np.array(v);tr=np.array(tr)
    area=np.linalg.norm(np.cross(v[tr[:,1]]-v[tr[:,0]],v[tr[:,2]]-v[tr[:,0]]),axis=1)*.5
    info=dict(vertices=len(v),triangulos=len(tr),area_minima_m2=float(area.min()),error_norma=float(np.max(abs(np.array(norma)-1))),primitivas=len(pares))
    assert info['area_minima_m2']>0 and info['error_norma']<.001
    return v,info
def malla(objetos):
    v=[];n=0
    for ob in objetos:
        if ob.type!='MESH':continue
        v.extend([tuple(ob.matrix_world@p.co)for p in ob.data.vertices])
        n+=sum(len(p.vertices)-2 for p in ob.data.polygons)
    return np.array(v),n
def cotejar(x,y):
    def maximo(a,b):
        tree=KDTree(len(b))
        for i,p in enumerate(b):tree.insert(p,i)
        tree.balance()
        return max(tree.find(p)[2] for p in a)
    e=max(maximo(x,y),maximo(y,x))
    assert e<.000015,e
    return e
bpy.ops.wm.open_mainfile(filepath=str(fuente('Recta.blend')))
s=bpy.context.scene
assert s.name==obra['proyecto'] and s['advertencia']==obra['estado']
def camara(k):return next(o for o in bpy.data.objects if o.type=='CAMERA'and o.name.startswith(k+' '))
vistas={}
for q in obra['vistas']:
    c=camara(q['id'])
    frente=c.matrix_world.to_quaternion()@Vector((0.,0.,-1.))
    punto=c.matrix_world.translation
    error=(frente-(Vector(q['mira'])-punto).normalized()).length
    errPos=(punto-Vector(q['origen'])).length
    assert errPos<.000015 and error<.00001
    vistas[q['id']]=dict(error_direccion=error,error_posicion_m=errPos,focal_mm=c.data.lens)
for k,q in obra['opticas'].items():
    c=camara(k)
    w,h=q['tamano']
    s.render.resolution_x=w;s.render.resolution_y=h
    err=[]
    for co,marca in zip(q['prueba_xyz'],q['prueba_pinhole']):
        x,y,z=world_to_camera_view(s,c,Vector(co))
        assert z>0.
        err.append(float(np.linalg.norm([x*w-.5-marca[0],(1-y)*h-.5-marca[1]])))
    assert max(err)<.01
    vistas[k]=dict(error_pinhole_px=max(err),muestras=len(err))
alternativas={}
for k,m in obra['alternativas'].items():
    grupo=bpy.data.collections[m['coleccion']]
    assert grupo.hide_viewport==grupo.hide_render==bool(not m['activo_al_abrir'])
    assert grupo['variante_externa']==k
    assert all(o['hipotesis']==k for o in grupo.objects)
    grupo.hide_viewport=False
    bpy.context.view_layer.update()
    originales,n=malla(grupo.objects)
    f=fuente(m['modelo'])
    assert sha(f)==m['sha']
    v,info=abrir(f)
    assert n==m['triangulos']==info['triangulos']
    assert m['primitivas']==info['primitivas']
    print(k,v[0],originales[0])
    info['error_blend_a_glb_m']=cotejar(originales,v)
    info['sha256_glb']=sha(f)
    alternativas[k]=info
for k,m in obra['alternativas'].items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f=fuente(m['modelo'])
    bpy.ops.import_scene.gltf(filepath=str(f),merge_vertices=False)
    recarga,n=malla(bpy.data.objects)
    assert n==alternativas[k]['triangulos']
    v,_=abrir(f)
    alternativas[k]['error_reimportacion_m']=cotejar(recarga,v)
resultado=dict(estado='Comprobación de geometría, origen y cámaras. No certifica el conteo ni la posición real de los peldaños.',
     blender=bpy.app.version_string,sha256_blend=sha(fuente('Recta.blend')),sha256_taller=sha(fuente('Taller.json')),vistas=vistas,alternativas=alternativas)
(SAL/'Reapertura.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=1)+'\n')
print('Verificados',len(vistas),'controles y',sum(a['triangulos']for a in alternativas.values()),'triángulos en',len(alternativas),'GLB.')
