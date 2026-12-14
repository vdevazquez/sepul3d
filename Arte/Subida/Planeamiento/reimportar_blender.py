"""Revisión independiente de coordenadas y aristas al reimportar Perfil_2.glb."""
from pathlib import Path
import math,bpy,mathutils,hashlib,os,json,collections
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

R=Path(__file__).resolve().parent
arch=os.environ.get('ARCHIVO','Perfil_2')
p=json.loads((R/(arch+'.json')).read_text('utf8'))
glb=R/(arch+'.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
modelos=[o for o in bpy.context.scene.objects if o.type=='MESH']
bpy.context.view_layer.update()
coords=p['vertices']
arbol=KDTree(len(coords))
for i,v in enumerate(coords):arbol.insert(v,i)
arbol.balance()
def rot(f):
    a,b,c=f
    return min((a,b,c),(b,c,a),(c,a,b))
base=collections.Counter(rot(f[:3])for f in p['triangulos'])
comparacion=collections.Counter()
errores=[]
reutilizados=set()
for obj in modelos:
    indices=[]
    for v in obj.data.vertices:
        xyz=obj.matrix_world@v.co
        _,k,d=arbol.find(xyz)
        indices.append(k)
        reutilizados.add(k)
        errores.append(math.dist(xyz,coords[k]))
    for f in obj.data.polygons:
        assert len(f.vertices)==3
        comparacion[rot([indices[k]for k in f.vertices])]+=1
assert base==comparacion and len(coords)==len(reutilizados) and max(errores)<1.e-5
r=dict(fuente=glb.name,sha256=hashlib.sha256(glb.read_bytes()).hexdigest(),
       blender=bpy.app.version_string,nodos_gltf_con_normales=len(errores),nodos_distintos=len(reutilizados),
       triangulos_misma_orientacion=sum(comparacion.values()),error_max_m=max(errores))
(R/('Reimportacion_'+arch+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n','utf8')
print(r)
