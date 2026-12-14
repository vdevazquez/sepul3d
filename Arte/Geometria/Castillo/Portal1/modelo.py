"""Detalle de la puerta, el nombre de calle y el cuatro del reloj.
Ensayo aislado sobre la malla E. Mantiene sus nueve primitivas y el límite de paso.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
D=Path(__file__).resolve().parent
G=D.parents[1]
sys.path.insert(0,str(G))
sys.dont_write_bytecode=True
import taller
from taller import Model,col
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
base=G/'Castillo/Mirada/Corona/Reloj_E'
f=leer(D/'Lectura.json')
assert leer(D/'Esfera.json')['sha256_lectura']==sha(D/'Lectura.json')
for k,h in f['sha256'].items():assert sha(G.parent/k)==h,k
documento=leer(base.with_suffix('.json'))
assert sha(base.with_suffix('.glb'))==documento['sha256_glb']
bpy.ops.wm.open_mainfile(filepath=str(base.with_suffix('.blend')))
c=bpy.data.collections['01 · Modelo provisional']
s=bpy.context.scene
previos={o.name.split(' · ')[1]:o for o in c.objects if o.name.startswith('Castillo_ensayo · ')}
assert len(previos)==9
ref='Vista frontal y oblicua del 18/02/2025, Jl FilpoC, CC BY-SA 4.0. Cifra, nombres y cuarto numeral en Castillo/Portal1. Inscripción de ensayo con letra neutra.'
M=Model('Señales en estudio',previos['Piedra'].location,ref)
P=Vector((47.35,-20.64));T=Vector((3.34,9.36)).normalized()
N=Vector((T.y,-T.x));A=Vector((39.53,-28.32));t=(P-A).normalized();normal=Vector((t.y,-t.x))
def plano(v):
    x,y,z=v
    return Vector((*(P+T*x+N*y),z))
def esquina(v):
    x,y,z=v
    return Vector((*(A+t*x+normal*y),z))
M.map=plano
ficha={'control_e':sha(base.with_suffix('.glb')),'lectura':sha(D/'Lectura.json'),'esfera':sha(D/'Esfera.json'),
       'placa':f['placa'],'inscripciones':[],'reloj':{},'materiales':{},
       'referencia':ref,'cautelas':'Toponimia según placa visible en la misma fecha. Se mantienen los puntos catastrales. Fondo, trazo, tipografía, tonos y separación a la fábrica aproximados. Sin copiar escudos ni distintivos, interpretar el relieve del dintel o completar los textos pequeños.'}
# Placa a la izquierda exterior del dintel. Se conserva la tonalidad del resto del censo.
n=f['placa']
x,z,d=n['u_m'],n['z_m'],n['d_m']
b=n['ancho_m']/2
assert .070<b<.081
M.box(x-b,x+b,-.007,d-.014,z-b,z+b,col('877467'))
M.box(x-b,x+b,d-.015,d,z-b,z+b,col('fff5e0'))
pol=[(-.010,-.036),(.011,-.036),(.011,-.030),(.008,-.029),(.008,.037),(-.003,.037),(-.013,.028),(-.010,.023),(-.007,.025),(-.007,-.029),(-.010,-.030)]
M.plate([(x+i,z+j)for i,j in pol],d-.001,d+.005,col('101340'))
# Blender proporciona la letra de ensayo. El texto se convierte a caras en coordenadas
# métricas del paño. Se conservará la tipografía original como dato por medir.
def texto(linea,cx,cz,ancho,alto,salida,tono,mat,transformar):
    curva=bpy.data.curves.new('Lectura temporal','FONT')
    curva.body=linea
    curva.dimensions='2D';curva.resolution_u=2
    curva.extrude=.01;curva.bevel_depth=0.;curva.fill_mode='BOTH'
    obj=bpy.data.objects.new('Texto temporal',curva);c.objects.link(obj)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.00001)
    # La T de la fuente interna puede contener triángulos de área cero en el
    # borde inferior del travesaño. Girar su diagonal en el plano de impresión
    # antes de transformar a UTM evita calcular una normal sobre tres puntos en línea.
    for _ in range(16):
        vacias=[q for q in bm.faces if q.calc_area()<1.e-6]
        if not vacias:break
        posibles=[max(q.edges,key=lambda e:e.calc_length())for q in vacias]
        e=next(e for e in posibles if len(e.link_faces)==2 and all(len(f.verts)==3 for f in e.link_faces)
               and sum(f in vacias for f in e.link_faces)==1)
        bmesh.ops.rotate_edges(bm,edges=[e])
        assert sum(q.calc_area()<1.e-6 for q in bm.faces)<len(vacias)
    assert min(q.calc_area() for q in bm.faces)>1.e-6,linea
    bm.verts.index_update();bm.faces.index_update()
    assert all(e.is_manifold for e in bm.edges),linea
    a,b,h=tuple(min(q.co[i]for q in bm.verts)for i in range(3))
    u,v,z=tuple(max(q.co[i]for q in bm.verts)for i in range(3))
    pn,caras,colors=M.mesh.setdefault(mat,([],[],[]))
    primero=len(pn)
    for pt in bm.verts:
        assert pt.index+primero==len(pn)
        i,j,k=pt.co
        pulsacion=(k-h)/(z-h)
        r=(cx+ancho*((i-a)/(u-a)-.5),salida-.001+.0035*pulsacion,cz+alto*((j-b)/(v-b)-.5))
        pn.append(transformar(r)-M.center);colors.append(tono)
    caras.extend([[primero+w.index for w in cara.verts]for cara in bm.faces])
    ficha['inscripciones'].append(dict(rotulo=linea,paño='F0540-00-010' if transformar==plano else 'F0542-00-029',
        centro_u_z_m=[cx,cz],ancho_alto_m=[ancho,alto],fondo_y_frente_m=[salida-.001,salida+.0025],vertices=len(bm.verts)))
    bm.free()
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh);bpy.data.curves.remove(curva)
def fila(linea,px,py,a,h):
    # Correspondencia con la pieza ya modelada en PB. Centro y dimensiones en píxeles de la foto.
    u=3.589+.6*(px-911)/122
    z=78.88+2.271-.488*(py-2092)/101
    texto(linea,u,z,.6*a/122,.488*h/101,.033,col('754c3a'),'Piedra',plano)
fila('Sepúlveda',988.5,2116,68,14)
fila('Villa del',976.5,2131,46,9)
fila('CORDERO',988.8,2143,69,11)
fila('ASADO',980.5,2157,52,10)
# Nombre de calle en el propio soporte del paño lateral. No se mueve el soporte.
lugar=documento['frente_29']['servicios'][2]
def linea_calle(linea,px,py,a,h):
    ancho=(lugar['ancho']-.022)/45
    alto=(lugar['alto']-.017)/89
    u=lugar['x']+(px-143.5)*ancho
    z=lugar['z']+.0005-(py-1907.5)*alto
    texto(linea,u,z,a*ancho,h*alto,lugar['fondo_max'],col('211f38'),'Metal',esquina)
linea_calle('PLAZA',153.5,1880.3,17.4,6.6)
linea_calle('DEL',153.2,1889.8,11.3,5.)
linea_calle('TRIGO',143.,1904.3,35.,12.3)
# Seis perfiles de la esfera, radial hacia las cuatro. En la imagen frontal
# los cuatro palos divergen ligeramente. Se mantiene la escala de los otros números.
cx=5.5105;cz=88.853
co=math.cos(math.pi/6);si=math.sin(math.pi/6)
def rt(r,b):
    return cx+co*r-si*b,cz-si*r-co*b
def cifra(z0,z1,t0,t1,a,fondo):
    M.plate([rt(z0,t0-a),rt(z1,t1-a),rt(z1,t1+a),rt(z0,t0+a)],-.021,fondo,col('393639'),'Metal')
for k in [-1.5,-.5,.5,1.5]:
    cifra(.341,.481,k*.0258,k*.032,.007,-.016)
for r,w in [(.343,.047),(.479,.056)]:
    cifra(r-.004,r+.004,0,0,w,-.0154)
ficha['reloj']=dict(inscripcion='IIII',anterior='IV',centro_u_z_m=[cx,cz],radio_m=.5905,
                   orientacion_grados_desde_vertical=120,espaciado_interiores_m=.0258,espaciado_exteriores_m=.032,
                   anchura_m=.014,rango_radial_m=[.339,.483],salida_m=-.0154)
assert set(M.mesh)=={'Piedra','Metal'}
M.finish(c)
for aux in M.objs:
    mat=aux.name.split(' · ')[1]
    o=previos[mat]
    bm=bmesh.new();bm.from_mesh(o.data)
    total=len(bm.verts);quitar=[]
    if mat=='Metal':
        for p in bm.verts:
            Gp=p.co+o.location
            u=(Gp.xy-P).dot(T)-cx;v=(Gp.xy-P).dot(N);h=Gp.z-cz
            r=u*co-h*si
            j=-u*si-h*co
            if .32<r<.505 and -.021<v<.005 and abs(j)<.077:quitar.append(p)
        assert len(quitar)==24,len(quitar)
        eliminar=set(quitar)
        assert all(e.other_vert(p) in eliminar for p in quitar for e in p.link_edges)
        bmesh.ops.delete(bm,geom=quitar,context='VERTS')
    bm.from_mesh(aux.data)
    assert total-len(quitar)+len(aux.data.vertices)==len(bm.verts)
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(o.data);bm.free();o.data.update()
    ficha['materiales'][mat]=dict(antes=total,retirados=len(quitar),agregados=len(aux.data.vertices),actual=len(o.data.vertices))
    o['referencia']=o['referencia']+' · '+ref
    bpy.data.objects.remove(aux,do_unlink=True)
bpy.context.preferences.filepaths.save_version=0
for im in bpy.data.images:
    if im.name.startswith(('Caliza_','Enrasada_'))and im.packed_file:
        im.filepath_raw='//../../../Luz/Caliza/'+im.name
        assert sha(G.parent/'Luz/Caliza'/im.name)==hashlib.sha256(im.packed_file.data).hexdigest()
nombre='Casa_del_Regidor'
bpy.ops.wm.save_as_mainfile(filepath=str(D/(nombre+'.blend')),compress=True,relative_remap=False)
for k in ('Mampostería','Mampostería clara'):
    m=previos[k].active_material
    ns=m.node_tree.nodes
    for nodo in list(ns):
        if nodo.type not in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED','VERTEX_COLOR'):ns.remove(nodo)
    attr=next(q for q in ns if q.type=='VERTEX_COLOR')
    bsdf=next(q for q in ns if q.type=='BSDF_PRINCIPLED')
    m.node_tree.links.new(attr.outputs['Color'],bsdf.inputs['Base Color'])
M.name=nombre;M.objs=list(previos.values());taller.root=D
ficha['malla']=M.export()
ficha['sha256_glb']=sha(D/(nombre+'.glb'))
ficha['sha256_blend']=sha(D/(nombre+'.blend'))
(D/(nombre+'.json')).write_text(json.dumps(ficha,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Resultado',ficha['malla'],ficha['sha256_glb'])
