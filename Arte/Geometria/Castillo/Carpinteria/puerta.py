"""Prueba de cuarterones en la hoja doble del Regidor."""
from pathlib import Path
import math,sys,hashlib,json,os
import bpy,bmesh
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[1]
salida=Path(os.environ['TALLER_REGIDOR'])
salida.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
import taller
from taller import Model,col
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
base=G/'Castillo/Materiales/Fabrica'
anterior=leer(base.with_suffix('.json'))
for k in ('blend','glb'):assert sha(base.with_suffix('.'+k))==anterior['sha256_'+k]
bpy.ops.wm.open_mainfile(filepath=str(base.with_suffix('.blend')))
c=bpy.data.collections['01 · Modelo provisional']
previos={o.name.split(' · ')[1]:o for o in c.objects if o.name.startswith('Castillo_ensayo · ')}
assert len(previos)==10
ref='Despiece de la puerta de Plaza de España 1. Lectura provisional de dos originales de Jl FilpoC, 18/02/2025, CC BY-SA 4.0.'
nombre='Puerta'
o=previos['Madera']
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
# Los cuerpos retirados son cajas cerradas de ocho vértices sobre el hueco empotrado.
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
    if 4.7229<=min(x)and max(x)<=6.6021 and 79.5099<=min(z)and max(z)<=82.0211 and -.2251<=min(y)and max(y)<=-.0619:
        assert len(visita)==8
        k=round(max(y),3)
        reg[k]=reg.get(k,0)+1
        quitar.extend(visita)
assert len(quitar)==8*194,reg
print('Desmontaje',reg,flush=True)
ficha['cajas_previas']=reg
bmesh.ops.delete(bm,geom=quitar,context='VERTS')
vertices0=len(bm.verts)
# Se conserva la reserva detrás del plano de piedra y la posición del tapajuntas.
u0,u1,z0,z1=4.723,6.602,79.510,82.021
ancho=u1-u0;alto=z1-z0
bmadera='Madera'
def caja(x0,x1,y0,y1,z0,z1,tinta):
    M.box(x0,x1,y0,y1,z0,z1,col(tinta),bmadera)
caja(u0,u1,-.225,-.139,z0,z1,'1a100c')
centro=5.6625
for i in [-1,1]:
    def limites(a,b):
        x=[centro+i*a,centro+i*b]
        return [min(x),max(x)]
    caja(*limites(.002,.932),-.144,-.128,z0+.005,z1-.005,'130e0a')
    caja(*limites(.003,.051),-.136,-.082,z0+.011,z1-.012,'312018')
    caja(*limites(.024,.043),-.096,-.068,z0+.015,z1-.018,'553a2b')
    caja(*limites(.032,.907),-.135,-.105,z0+.021,z0+.079,'2a1c13')
    caja(*limites(.018,.919),-.136,-.116,z1-.308,z1-.024,'0f0b09')
caja(centro-.012,centro+.012,-.109,-.062,z0+.012,z1-.016,'2d1c17')
def perfil(x,z,a,h,factor):
    # La luz de los cantos cambia con el sol. El grosor del bisel es una hipótesis.
    registros=[(.982,.978,-.133,'130e0a'),(.982,.978,-.103,'1e120c'),(.819,.869,-.099,'2a1c13'),
      (.682,.790,-.118,'100a08'),(.551,.751,-.117,'170f0b'),(.431,.686,-.073,'967860'),
      (.376,.623,-.067,'83654b'),(.264,.471,-.084,'322019'),(.200,.389,-.082,'291a13')]
    verts,faces,colors=M.mesh.setdefault(bmadera,([],[],[]))
    for i,(w,t,y,crom)in enumerate(registros):
        x0,x1=x-a*w/2,x+a*w/2
        z0,z1=z-h*t/2,z+h*t/2
        q=len(verts)
        for u,w in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]:
            verts.append(mundo((u,y,w))-M.center)
            colors.append(col(crom,factor))
        if i==0:faces.append([q+3,q+2,q+1,q])
        else:
            for j in range(4):faces.append([q-4+j,q-4+(j+1)%4,q+(j+1)%4,q+j])
        if i==len(registros)-1:faces.append([q,q+1,q+2,q+3])
    return registros
# Estimación desde los centros sobre un vano de 1,879 por 2,511 m.
paso_x=.203;paso_z=.2568
xx=[centro+lado*(.1625+col*paso_x)for lado in (-1,1)for col in range(4)]
zz=[z0+.219+j*paso_z for j in range(8)]
for x in xx:
    for z in zz:
        dibujo=perfil(x,z,paso_x,paso_z,M.r.uniform(.872,1.126))
ficha.update(centros_u_m=sorted(xx),centros_z_m=zz,alto_m=alto,ancho_m=ancho,perfil=dibujo)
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
