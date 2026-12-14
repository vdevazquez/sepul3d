"""Ensayo de juntas verticales del basamento del Regidor."""
from pathlib import Path
import math,sys,hashlib,json,os
import bpy,bmesh
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[1]
salida=D
salida.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
import taller
from taller import Model,col
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
base=Path(os.environ['TALLER_REGIDOR'])/'Puerta'
anterior=leer(base.with_suffix('.json'))
for k in ('blend','glb'):assert sha(base.with_suffix('.'+k))==anterior['sha256_'+k]
bpy.ops.wm.open_mainfile(filepath=str(base.with_suffix('.blend')))
c=bpy.data.collections['01 · Modelo provisional']
previos={o.name.split(' · ')[1]:o for o in c.objects if o.name.startswith('Castillo_ensayo · ')}
ref='Juntas de las piezas observadas en los dos lados de la escalinata de Plaza de España 1. Lectura provisional de dos originales de Jl FilpoC, 18/02/2025, CC BY-SA 4.0.'
nombre='Portada'
o=previos['Sillería']
M=Model(nombre,o.location,ref)
P=Vector((47.35,-20.64));T=Vector((3.34,9.36)).normalized();N=Vector((T.y,-T.x))
def local(p):
    q=p.xy-P
    return q.dot(T),q.dot(N),p.z
def mundo(p):
    x,y,z=p
    v=P+T*x+N*y
    return Vector((v.x,v.y,z))
M.map=mundo
ficha={'antecedente':anterior['antecedente'],'puerta':{k:v for k,v in anterior.items()if k!='sha256_blend'},'referencia':ref}
sys.path.insert(0,str(G/'Castillo/Materiales'))
from molduras import proyeccion,repertorio,posiciones,clave
from paño import coeficiente
mapa=leer(G/'Castillo/Materiales/Regidor/Mapas.json')
coef=coeficiente(mapa['coeficiente_color_sRGB'])
ancho=mapa['ancho_m'];alto=mapa['fondo_m']
bandas=repertorio()
anterior=[]
a_quitar={}
for x,X,juntas_en_m in [(0,4.724,[[],[1.615,3.029],[1.615,3.029]]),
                        (6.602,math.hypot(3.34,9.36),[[8.30],[8.035],[8.035]])]:
    for (y,Y,z,Z),j in zip([(0,.142,-.72,.38),(.006,.173,.38,.49),(.001,.12,.49,.59)],juntas_en_m):
        t=clave(x,X,y,Y,z,Z)
        a_quitar[t]=dict(grupo=bandas[t],caja=t,juntas=j)
bm=bmesh.new();bm.from_mesh(o.data);bm.verts.index_update()
vistos=set();quitar=[];reg={}
for p in bm.verts:
    if p in vistos:continue
    visita={p};cola=[p]
    while cola:
        u=cola.pop()
        for e in u.link_edges:
            w=e.other_vert(u)
            if w not in visita:cola.append(w);visita.add(w)
    vistos.update(visita)
    vs=[local(q.co+o.location)for q in visita]
    t=posiciones(vs)
    if t not in a_quitar:continue
    assert len(visita)==8
    quitar.extend(visita)
    anterior.append(a_quitar[t])
assert len(quitar)==8*6
bmesh.ops.delete(bm,geom=quitar,context='VERTS')
vertices0=len(bm.verts)
chaflan=.0105
grupos=[]
for fila in anterior:
    x,X,y,Y,z,Z=fila['caja']
    if X>9.9:X=math.hypot(3.34,9.36)
    junta=[x,*fila['juntas'],X]
    z+=78.88;Z+=78.88
    for i,(l,r)in enumerate(zip(junta,junta[1:])):
        extremo=[]
        # Una ranura en V poco profunda, sin recortar el borde exterior, sin
        # desplazar la cara del zócalo ni introducir almohadillados no observados.
        if i+2<len(junta):extremo.extend([(r,Y-chaflan),(r-chaflan,Y)])
        else:extremo.append((r,Y))
        if i:extremo.extend([(l+chaflan,Y),(l,Y-chaflan)])
        else:extremo.append((l,Y))
        contorno=[(l,y),(r,y),*extremo]
        M.prism([(a,b,z)for a,b in contorno],[(a,b,Z)for a,b in contorno],coef,'Sillería')
        grupos.extend([fila['grupo']]*(2*len(contorno)))
ficha.update(anteriores=anterior,chaflan_estimado_m=chaflan,fuentes={n:sha(D/n)for n in ('modelo.py','puerta.py','basamento.py')})
M.finish(c)
aux,=M.objs
u=aux.data.uv_layers[0]
u.name=o.data.uv_layers[0].name
for f in aux.data.polygons:
    grupo=grupos[f.vertices[0]]
    coords=[local(aux.data.vertices[i].co+aux.location)for i in f.vertices]
    var=[max(a)-min(a)for a in zip(*coords)]
    if min(var)>.0001:
        assert max(var[:2])<chaflan+.0001
        coords=[(math.hypot(x-coords[0][0],y-coords[0][1]),0.,z)for x,y,z in coords]
    for j,p in zip(f.loop_indices,proyeccion(grupo,coords,ancho,alto)):
        u.data[j].uv=p
bm.from_mesh(aux.data)
assert vertices0+len(aux.data.vertices)==len(bm.verts)
assert all(e.is_manifold for e in bm.edges)
bm.to_mesh(o.data);bm.free();o.data.update()
o['referencia']=o['referencia']+' · '+ref
bpy.data.objects.remove(aux,do_unlink=True)
bpy.context.preferences.filepaths.save_version=0
for im in bpy.data.images:
    if im.packed_file:
        ruta=Path(bpy.path.abspath(im.filepath_raw))
        assert ruta.is_file()and sha(ruta)==hashlib.sha256(im.packed_file.data).hexdigest(),(im.name,ruta)
        im.filepath_raw='//'+Path(os.path.relpath(ruta,salida)).as_posix()
bpy.ops.wm.save_as_mainfile(filepath=str(salida/(nombre+'.blend')),compress=True,relative_remap=False)
for k in ('Mampostería','Mampostería clara','Sillería'):
    m=previos[k].active_material
    ns=m.node_tree.nodes
    for nodo in list(ns):
        if nodo.type not in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED','VERTEX_COLOR'):ns.remove(nodo)
    attr=next(q for q in ns if q.type=='VERTEX_COLOR')
    bsdf=next(q for q in ns if q.type=='BSDF_PRINCIPLED')
    m.node_tree.links.new(attr.outputs['Color'],bsdf.inputs['Base Color'])
M.objs=list(previos.values());taller.root=salida
ficha['malla']=M.export()
ficha['sha256_glb']=sha(salida/(nombre+'.glb'))
ficha['sha256_blend']=sha(salida/(nombre+'.blend'))
assert ficha['malla']['primitivas']==10
(salida/(nombre+'.json')).write_text(json.dumps(ficha,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Resultado',ficha['malla'],ficha['sha256_glb'])
