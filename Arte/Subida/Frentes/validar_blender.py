"""Reimporta el binario, mide escala, verifica metadatos de material y calcula oclusión local independiente."""
from pathlib import Path
import bpy,math,json,sys,struct,hashlib,base64,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
R=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text('utf8'))
def save(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def tri_norma(v):
    return np.linalg.norm(v-np.roll(v,1,1),axis=2)
def control(path):
    raw=path.read_bytes();sha=hashlib.sha256(raw).hexdigest()
    data=read(path.with_suffix('.json'))
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n]);body=memoryview(raw)[28+n:]
    def acc(k):
        a=doc['accessors'][k];bf=doc['bufferViews'][a['bufferView']]
        n={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}[a['type']]
        t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'<u1'}[a['componentType']]
        assert 'byteStride'not in bf
        return np.frombuffer(body,dtype=t,count=a['count']*n,offset=bf.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(objs)==data['malla']['primitivas']
    result={};part={};pos=[];faces=[];k=0
    for node in doc['nodes']:
        assert not {'rotation','scale','matrix'}.intersection(node)
        for primitive in doc['meshes'][node['mesh']]['primitives']:
            a=primitive['attributes'];assert {'POSITION','NORMAL','TEXCOORD_0','COLOR_0'}<=set(a)
            mat=doc['materials'][primitive['material']]['name']
            v=acc(a['POSITION'])+np.array(node.get('translation',[0,0,0]),np.float32)
            t=acc(primitive['indices']).reshape(-1,3).astype(np.int32)
            uv=acc(a['TEXCOORD_0'])
            assert np.isfinite(v).all() and np.isfinite(uv).all()
            N=acc(a['NORMAL'])
            obj=next(o for o in objs if o.material_slots[0].material.name==mat)
            poso=np.array([tuple(obj.matrix_world@v0.co)for v0 in obj.data.vertices])
            base=v[:,[0,2,1]]*[1,-1,1]
            err=float(np.max(abs(poso-base)))
            assert err<.00003,(mat,err)
            db=tri_norma(np.float64(v[t]))
            du=tri_norma(np.float64(uv[t]))
            dif=abs(db-du)
            area=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)*.5
            assert np.min(area)>0 and np.quantile(dif,.999)<.00015,(mat,np.min(area),np.max(dif))
            result[mat]=dict(vertices=len(poso),triangulos=len(t),min_area_m2=round(float(area.min()),10),
                   delta_vertice_max_m=round(err,8),delta_longitud_UV_p99_m=round(float(np.quantile(dif,.99)),8),
                   delta_longitud_UV_max_m=round(float(dif.max()),8),
                   bordes_con_error_mayor_1mm=int(np.sum(dif>.001)))
            part[mat]=(v,N,t)
            pos.append(v);faces.append(t+k);k+=len(v)
    assert sum(len(t)for t in faces)==data['malla']['triangulos']
    print(path.name,k,'vértices',len(part),'primitivas',flush=True)
    # Oclusión del propio modelo, con 24 direcciones de peso coseno. Solo se usa en la prueba aislada.
    tree=BVHTree.FromPolygons(np.vstack(pos).tolist(),np.vstack(faces).tolist(),all_triangles=True)
    rays=24;dirs=[]
    for j in range(rays):
        r=math.sqrt((j+.5)/rays);a=2.39996323*j;dirs.append((r*math.cos(a),r*math.sin(a),math.sqrt(1-r*r)))
    for mat,(v,n,t) in part.items():
        cent=np.zeros_like(v)
        np.add.at(cent,t.ravel(),np.repeat(v[t].mean(axis=1),3,axis=0))
        cent/=np.maximum(np.bincount(t.ravel(),minlength=len(v))[:,None],1)
        d=cent-v
        start=v+n*.004+d*np.minimum(.22,.015/np.maximum(np.linalg.norm(d,axis=1)[:,None],.0001))
        factors=[]
        for origin,normal in zip(start.tolist(),n.tolist()):
            o=Vector(origin);w=Vector(normal).normalized()
            x=w.orthogonal().normalized();y=w.cross(x).normalized()
            occ=0.
            for i,j,z in dirs:
                dist=tree.ray_cast(o,x*i+y*j+w*z,.85)[3]
                if dist is not None:occ+=max(0.,1-dist/.85)**1.4
            factors.append(round(255*min(1,max(.4,1-.66*occ/rays))))
        luz[mat]=base64.b64encode(bytes(factors)).decode()
    return dict(sha256=sha,vertices=k,alto_min_max=[float(v0)for v0 in (np.vstack(pos)[:,1].min(),np.vstack(pos)[:,1].max())],materiales=result)
luz={}
controles={name:control(R/(name+'_estudio.glb'))for name in ['Eulogio','Fernan5']}
save(R/'Reimportacion.json',controles);save(R/'Oclusion_estudios.json',luz)
