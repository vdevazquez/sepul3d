"""Ensayo de tendidos laterales del Regidor."""
from pathlib import Path
import math,sys,hashlib,json,os
import bpy,bmesh
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[2]
salida=D
salida.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
import taller
from taller import Model,col
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
base=D.parent/'Portada'
anterior=leer(base.with_suffix('.json'))
for k in ('blend','glb'):assert sha(base.with_suffix('.'+k))==anterior['sha256_'+k]
bpy.ops.wm.open_mainfile(filepath=str(base.with_suffix('.blend')))
c=bpy.data.collections['01 · Modelo provisional']
previos={o.name.split(' · ')[1]:o for o in c.objects if o.name.startswith('Castillo_ensayo · ')}
ref='Dos tramos aéreos observados en la Plaza de España. Encuentros y cotas interpretados según contraste óptico de 2016, 2018 y 2025. Sin modelar herrajes no visibles.'
nombre='Tendido'
o=previos['Metal']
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
ficha={'antecedente':anterior['sha256_glb'],'referencia':ref}
# Replegar al labio la única varilla cuyo extremo queda en el aire.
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
    x,y,z=zip(*vs)
    if 8.635<min(x)<8.645 and 10.11<max(x)<10.125 and min(z)>85.255 and max(z)<85.343 and len(visita)==16:
        quitar.extend(visita)
        ficha['tramo_previo_m']=[(min(q),max(q))for q in (x,y,z)]
assert len(quitar)==16
bmesh.ops.delete(bm,geom=quitar,context='VERTS')
vertices0=len(bm.verts)
ficha['tramos']={}
def tubo(ident,camino,radio,crom):
    # Sección de seis lados, normal al eje en cada estación, unidos sin costuras.
    n=6
    verts,faces,colors=M.mesh.setdefault('Metal',([],[],[]))
    base=len(verts)
    longitud=0.
    ant=None
    for i,p in enumerate(camino):
        if i:longitud+=(p-camino[i-1]).length
        t=(camino[min(i+1,len(camino)-1)]-camino[max(i-1,0)]).normalized()
        a=(t.cross(Vector((0,0,1)))if ant is None else ant-t*ant.dot(t)).normalized()
        b=t.cross(a).normalized()
        ant=a
        for j in range(n):
            t0=math.tau*j/n
            verts.append(p+radio*(a*math.cos(t0)+b*math.sin(t0))-M.center)
            colors.append(col(crom))
        if i:
            k=base+n*(i-1)
            for j in range(n):
                u=k+j;v=k+(j+1)%n
                faces.append([u,v,v+n,u+n])
    faces.append([base+j for j in reversed(range(n))])
    faces.append([len(verts)-n+j for j in range(n)])
    ficha['tramos'][ident]=dict(radio_m=radio,longitud_m=longitud,xyz=[list(p)for p in camino])
def catenaria_aprox(a,b,f,cerca=0.,lejos=0.,n=18):
    # La flecha observada se aproxima mediante una parábola de altura.
    a,b=Vector(a),Vector(b)
    def pt(s):return a*(1.-s)+b*s-Vector((0.,0.,4*f*s*(1.-s)))
    camino=[pt(i/n)for i in range(n+1)]
    if cerca:camino[0]=pt(-cerca/(a-b).length)
    if lejos:camino[-1]=pt(1.+lejos/(a-b).length)
    return camino
p0=mundo((-.09,.254,85.445))
p1=mundo((9.986,.194,85.503))
tubo('Trigo',catenaria_aprox((50.31,-25.61,85.44),p0,.452,cerca=.015),.0135,'262122')
tubo('Empalme',[mundo((-.135,.175,85.457)),p0],.0145,'312928')
tubo('Cornisa',[mundo((8.64,.225,85.321)),mundo((9.668,.218,85.405)),p1],.016,'312928')
tubo('Barbacana',catenaria_aprox(p1,(52.46,-7.77,86.05),.508,lejos=.018),.019,'262122')
M.finish(c)
aux,=M.objs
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
