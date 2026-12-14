"""Variante aislada de las campanas y del perfil superior. Blender 4.3.
La base es la misma malla hasta el apoyo central de la espadaña inclusive.
Las cotas son de referencia en el sistema local y las secciones quedan por medir.
"""
from pathlib import Path
import json,math,sys,os,hashlib,random
import bpy,bmesh
from math import sin,cos,tau,pi
from mathutils import Vector
aqui=Path(__file__).resolve().parent
G=aqui.parents[1]
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
import taller
from taller import Model,col,scale
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf8'))
fuente=G/'Castillo_ensayo.blend'
archivo=G/'Castillo_ensayo.glb'
if not archivo.exists() or not fuente.exists() or sha(fuente)!='4c92fb710769a43b1a70539aa60d6316bcfd24fe7fe6253e1e92689f4da171aa' or sha(archivo)!='9c926dcf2110e9f785a242827404c812ed8234838b48b14817bbc726d9a1f93a':
    fuente=aqui/'Anterior'/'Castillo_G.blend';archivo=fuente.with_suffix('.glb')
assert sha(archivo)=='9c926dcf2110e9f785a242827404c812ed8234838b48b14817bbc726d9a1f93a'
assert sha(fuente)=='4c92fb710769a43b1a70539aa60d6316bcfd24fe7fe6253e1e92689f4da171aa'
bpy.ops.wm.open_mainfile(filepath=str(fuente))
clave=os.environ.get('REVISION_RELOJ','E')
assert clave in ('B','C','D','E')
name='Reloj_'+clave
out=aqui/{'B':'Variante','C':'Perfil','D':'Trenza','E':'Corona'}[clave];out.mkdir(exist_ok=True)
source='Castillo_ensayo'
c=bpy.data.collections['01 · Modelo provisional']
objetos={o.name.split(' · ')[1]:o for o in c.objects if o.name.startswith(source+' · ')}
assert len(objetos)==9
ref='Perspectivas de Plaza de España de 2016, 2018 y 2025. Lectura provisional en Castillo/Mirada. Cotas y herrajes sujetos a comprobación. Ver licencias del Castillo.'
M=Model(source,objetos['Piedra'].location,ref)
P=Vector((47.35,-20.64))
T=Vector((3.34,9.36)).normalized();N=Vector((T.y,-T.x))
X=T*cos(.196)+N*sin(.196)
Y=-T*sin(.196)+N*cos(.196)
O=P+T*1.167-N*5.028
def local(r):
    u,v,z=r
    return Vector((*(O+X*u+Y*v),z))
M.map=local
# Piedra en alzado. Se conservan eje oblicuo y murete central de apoyo de G.
# La altura del alféizar responde al límite de la boca inferior en las vistas bajas.
ocre=col('bda789');cal=col('ceba9b');tono=col('a88967');oscuro=col('8c745e')
hierro=col('372f2b');metal=col('38372f');bronce=col('4c4537')
B=M.box;C=M.cyl;L=M.pipe;F=M.plate
B(-1.222,1.222,-.409,.409,97.50,97.723,tono)
B(-1.26,1.26,-.431,.439,97.70,97.804,cal)
B(-1.212,1.212,-.405,.405,97.79,97.884,ocre)
eje=-.037
R=.542;arranque=99.652
for lado in [-1.,1.]:
    a=eje+lado*(R+.276)
    def p(sem,y,z,h,mat):B(a-sem,a+sem,-y,y,z,h,mat)
    p(.276,.345,97.84,100.476,ocre)
    p(.331,.410,97.879,98.248,tono)
    p(.35,.429,98.227,98.286,cal)
    p(.324,.377,100.247,100.468,ocre)
    p(.353,.423,100.444,100.528,cal)
    # Las imágenes muestran un filete y una moldura saliente en ambos montantes.
    # Son bandas de lectura del volumen, sin proponer un orden de cantería.
    B(a-.157,a+.157,.335,.368,98.27,100.261,tono)
    B(a-.118,a+.118,.355,.39,98.29,100.24,cal)
    for v in [-1.,1.]:
        u=a+v*.184
        B(u-.019,u+.019,.332,.364,98.287,100.248,cal)
    B(a-.134,a+.134,.344,.394,100.234,100.287,oscuro)
for j in range(20):
    t=pi*j/20;q=t+pi/20
    x=eje+R*cos(t);X1=eje+R*cos(q)
    F([(x,arranque+R*sin(t)),(X1,arranque+R*sin(q)),(X1,100.542),(x,100.542)],-.337,.338,ocre)
    F([(eje+u*cos(a),arranque+u*sin(a))for u,a in [(R,t),(R,q),(R+.068,q),(R+.068,t)]],.334,.383,cal)
B(-1.193,1.18,-.357,.365,100.49,100.638,ocre)
B(-1.223,1.204,-.388,.388,100.625,100.694,tono)
B(-1.274,1.254,-.426,.422,100.689,100.800,cal)
B(-1.223,1.200,-.387,.38,100.781,100.843,ocre)
# Remate partido y perfil curvilíneo observados en 2016, 2018 y 2025.
# Los huecos oscuros se tratan con un resalto exterior. No se abre una ventana.
for lado in (-1,1):
    arco=[(.414,100.846),(.531,101.174),(.701,101.456),(.796,101.412),(.921,101.338),
            (1.055,101.248),(1.148,101.146),(1.208,101.037),(1.237,100.947),(1.244,100.831)]
    F([(eje+lado*u,z)for u,z in arco],-.298,.30,ocre)
    for j in range(len(arco)-1):
        a,h=arco[j];b,k=arco[j+1]
        F([(eje+lado*u,z)for u,z in [(a,h),(b,k),(.82+.74*(b-.82),100.867+.78*(k-100.867)),(.82+.74*(a-.82),100.867+.78*(h-100.867))]],.29,.353,cal)
    B(eje+lado*.393,eje+lado*1.257,.283,.354,100.816,100.88,cal)
C((eje,0,100.783),(eje,0,100.983),.394,ocre,'Piedra',8,.336)
C((eje,0,100.966),(eje,0,101.476),.295,cal,'Piedra',8,.192)
C((eje,0,101.452),(eje,0,101.548),.206,tono,'Piedra',8,.173)
C((eje,0,101.514),(eje,0,101.737),.155,ocre,'Piedra',8,.106)
# El crucero metálico se aprecia con cantos y extremos ensanchados. Se adopta
# una sección esquemática de dos nervios, sin atribuir piezas decorativas.
u=.002
for lado in (-1.,1.):
    C((u+.035*lado,0,101.54),(u+.035*lado,0,103.333),.014,hierro,'Metal',7)
    C((u-.353,0,103.016+.034*lado),(u+.353,0,103.016+.034*lado),.013,hierro,'Metal',7)
    C((u+.325*lado,0,103.016),(u+.402*lado,0,103.016),.067,hierro,'Metal',6,.026)
B(u-.057,u+.057,-.04,.04,102.962,103.068,metal,'Metal')
C((u,0,103.288),(u,0,103.393),.066,hierro,'Metal',7,.02)
C((u,0,102.658),(u,0,102.728),.058,hierro,'Metal',7)
# Nido como envolvente discontinua. No se deduce uso ni ocupación actual.
# El borde superior sigue la banda de ecos por encima de 101,50 y las tres vistas.
r=random.Random(21062025)
cx=.436;cy=-.022
for j,(z,h,ra,rb)in enumerate([(100.91,101.129,.431,.636),(101.117,101.337,.64,.852),
   (101.295,101.57,.88,.932),(101.555,101.68,.929,.774),(101.644,101.734,.782,.459)]):
    def anillo(m,q):
        if clave=='E':
            contorno=[]
            for i in range(15):
                t=tau*(i+.14*j)/15
                rad=m*(1+.041*cos(t*9-3*j)+.034*sin(t*4+1.2*j))
                altura=q+.038*cos(t*3+j)+.021*sin(t*8+2*j)
                contorno.append((cx+.035*cos(j)+rad*.973*cos(t),cy+rad*1.038*sin(t),altura))
            return contorno
        return [(cx+.035*cos(j)+m*.973*cos(t),cy+m*1.038*sin(t),q+.033*cos(t*3+j))for t in (tau*i/15 for i in range(15))]
    M.prism(anillo(ra,z),anillo(rb,h),col('453832',r.uniform(.68,.99)),'Madera')
for j in range(0 if clave=='E' else 66):
    a=tau*(j+r.random())/66
    b=a+r.uniform(.35,1.28);ra=r.uniform(.891,1.05)
    z=r.uniform(101.284,101.693)
    q=(cx+ra*cos(a),cy+ra*sin(a),z)
    w=(cx+ra*1.012*cos(b),cy+ra*1.004*sin(b),z+r.uniform(-.26,.155))
    if clave=='C':
        # Cada rama nace en el cuerpo y termina fuera de la envolvente.
        q=(cx+.729*cos(a),cy+.753*sin(a),101.529+.044*sin(5*a))
        w=(cx+(1.031+.027*cos(7*b))*cos(b),cy+(1.059+.048*sin(3*b))*sin(b),w[2])
    tono_rama=col('493933',r.uniform(.60,1.457)) if clave=='D' else None
    if clave=='D':
        # Sección de ramitas tangentes. La parte interna penetra en el volumen del nido.
        x=cos(a);y=sin(a)
        radio=r.uniform(.011,.023)
        h=101.455+.19*sin(a*3.6+j*.13)+r.uniform(-.065,.072)
        u=ra*.18+.775
        q=(cx+u*x,cy+(u+.034)*y,h)
        raiz=(cx+.625*cos(a-.26),cy+.653*sin(a-.26),101.438+.089*sin(3*a))
        a1=a+r.uniform(.233,.685)
        u=r.uniform(.958,1.067)
        w=(cx+u*cos(a1),cy+(u+.034)*sin(a1),max(101.001,min(101.847,h+r.uniform(-.25,.153))))
        C(raiz,q,radio,tono_rama,'Madera',4)
        C(q,w,radio,tono_rama,'Madera',4,radio*.72)
    else:C(q,w,r.uniform(.009,.024),col('483930',r.uniform(.63,1.347)),'Madera',4)
if clave=='E':
    # Cambia la dirección de la hebra exterior en torno al canto. El primer
    # extremo se oculta en el núcleo y se alternan los dos sentidos de trenza.
    tonos=['44342b','564237','46332a','34261e','634838','40322a']
    for j in range(60):
        a=j*2.3999632297+.17*sin(j)
        ax=cos(a);ay=sin(a)
        v=1 if j%2 else -1
        h=r.uniform(101.197,101.67)
        rr=r.uniform(.927,.997)
        raiz=(cx+.62*cos(a-v*.298),cy+.665*sin(a-v*.298),101.41+r.uniform(-.065,.13))
        q=(cx+rr*ax,cy+(rr+.019)*ay,h)
        a1=a+v*r.uniform(.184,.448)
        rr=r.uniform(.909,1.033)
        w=(cx+rr*cos(a1),cy+(rr+.033)*sin(a1),min(101.744,max(101.153,h+r.uniform(-.197,.194))))
        rad=r.uniform(.013,.024)
        tono=col(tonos[r.randrange(len(tonos))],r.uniform(.71,1.34))
        C(raiz,q,rad,tono,'Madera',3)
        C(q,w,rad,tono,'Madera',3,rad*.63)
    # Briznas cortas a contraluz, enlazadas también con el núcleo.
    for j in range(148):
        a=j*2.3999632297+r.uniform(-.09,.09)
        alto=j%5 in (1,2)
        if alto:
            h=r.uniform(101.611,101.808)
            rr=r.uniform(.729, .964)
        else:
            h=r.uniform(101.097,101.682)
            rr=r.uniform(.942,1.062)
        ra=a+r.uniform(-.581,.581)
        z=min(101.56,max(101.327,h+r.uniform(-.254,.09)))
        raiz=(cx+.737*cos(ra),cy+.702*sin(ra),z)
        w=(cx+rr*cos(a),cy+(rr+.018)*sin(a),h)
        rad=r.uniform(.007,.016)
        tono=col(tonos[r.randrange(len(tonos))],r.uniform(.72,1.41))
        C(raiz,w,rad,tono,'Madera',3,rad*.45)
# Dos campanas de perfil ensanchado con yugo superior y boca hueca visible.
# La inclinación de soportes y el número de pernos no están medidos.
for z,sc in [(98.305,.9),(99.241,.966)]:
    x=eje;v=.012
    for d,h,a,b,mat in [( .059,.128,.398,.312,bronce),(.125,.212,.313,.279,metal),(.203,.530,.281,.202,bronce),
                         (.519,.600,.206,.122,metal),(.59,.675,.126,.082,bronce)]:
        C((x,v,z+d*sc),(x,v,z+h*sc),a*sc,mat,'Metal',14,b*sc)
    for i in range(14):
        def aro(t):
            return [(x+rad*sc*cos(t),v+rad*sc*sin(t),z+h*sc)for rad,h in
               [(.355,.008),(.418,.008),(.418,.064),(.388,.077),(.341,.046)]]
        M.prism(aro(i*tau/14),aro((i+1)*tau/14),col('69604d'),'Metal')
    C((x,v,z-(.041 if clave=='B'else .09)),(x,v,z+.09),.029,metal,'Metal',7)
    M.sphere((x,v,z-.04),.056,metal,'Metal',7,4)
    j=z+.67*sc
    B(x-.622,x+.622,v-.087,v+.087,j-.051,j+.06,col('3f352b'),'Madera')
    B(x-.116,x+.116,v-.105,v+.105,j-.087,j+.071,hierro,'Metal')
# Tirante exterior a la altura de la campana alta y dos tornapuntas hacia los jambajes.
C((eje-.851,.606,99.181),(eje+.838,.607,99.19),.029,hierro,'Metal',8)
for d in [-1,1]:
    C((eje+d*.732,.337,98.534),(eje+d*.708,.621,99.182),.021,hierro,'Metal',7)
    C((eje+d*.715,.341,99.121),(eje+d*.709,.609,99.186),.025,hierro,'Metal',7)
    B(eje+d*.7-.057,eje+d*.7+.057,.335,.376,98.494,98.579,metal,'Metal')
# Se editan únicamente tres mallas de la colección nativa, conservando UV de
# todas las demás piezas. Se seleccionan componentes completas de la coronación.
assert set(M.mesh)=={'Madera','Metal','Piedra'}
M.name='Variante temporal'
M.finish(c)
informe={}
for temp in M.objs:
    mat=temp.name.split(' · ')[1]
    o=objetos[mat]
    mesh=o.data
    bm=bmesh.new();bm.from_mesh(mesh)
    borrar=[];pend=set(bm.verts)
    while pend:
        a=pend.pop();cuerpo={a};cola=[a]
        while cola:
            e=cola.pop()
            for arista in e.link_edges:
                k=arista.other_vert(e)
                if k in pend:pend.remove(k);cuerpo.add(k);cola.append(k)
        if all((p.co+o.location).z>=97.49 and ((p.co+o.location).xy-O).length<2 for p in cuerpo):
            borrar.extend(cuerpo)
    n=len(bm.verts)
    bmesh.ops.delete(bm,geom=borrar,context='VERTS')
    nr=len(bm.verts)
    assert n-nr==len(borrar)>0
    bm.from_mesh(temp.data)
    assert len(bm.verts)==nr+len(temp.data.vertices)
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(mesh);bm.free();mesh.update()
    informe[mat]=dict(anterior=n,retirados=n-nr,nuevos=len(temp.data.vertices),actual=len(mesh.vertices))
    bpy.data.objects.remove(temp,do_unlink=True)
    o['referencia']=o['referencia']+' · '+ref
bpy.context.preferences.filepaths.save_version=0
for im in bpy.data.images:
    if im.name.startswith(('Caliza_','Enrasada_'))and im.packed_file:
        im.filepath_raw='//../../../../Luz/Caliza/'+im.name
bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True,relative_remap=False)
# El relieve de los lienzos de mampostería se compone por motor.
for k in ('Mampostería','Mampostería clara'):
    m=objetos[k].active_material
    n=m.node_tree.nodes
    for nodo in list(n):
        if nodo.type not in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED','VERTEX_COLOR'):n.remove(nodo)
    attr=next(nodo for nodo in n if nodo.type=='VERTEX_COLOR')
    bsdf=next(nodo for nodo in n if nodo.type=='BSDF_PRINCIPLED')
    m.node_tree.links.new(attr.outputs['Color'],bsdf.inputs['Base Color'])
M.name=name
M.objs=list(objetos.values())
taller.root=out
sizes=M.export()
doc=leer(archivo.with_suffix('.json'))
doc.update(estado='Prueba aislada sobre G. Sin alteración de huella, apoyos de suelo ni colisiones. No cargar junto a Castillo_ensayo.',
    variante=name,malla=sizes,sha256_control=sha(archivo),sha256_variante=sha(out/(name+'.glb')),
    cambio=informe,espadana=ref,sha256_glb=sha(out/(name+'.glb')))
(out/(name+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n')
print('RESULTADO',sizes,doc['sha256_variante'],informe)
