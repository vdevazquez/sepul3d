"""Plaza de España de Sepúlveda. Parte_0834. Piel de fachada según vistas de 2009, 2012 y 2015.
Escala en m. X de izq. a der. del alzado, Y hacia el interior. Sin texturas externas."""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *
s,c,l=setup('Plaza de España · 0834 · frente de dos ejes')
s.render.resolution_x=1024;s.render.resolution_y=1152
M=Model('Plaza834_ensayo',(74.285,-11.24,78.67),'DGC 40227, Parte_0834. Vuelo LiDAR 13/09/2025. Interpretación de CañónDelRiaza20120818173534SAM 0819, Rowanwindwhistler, 18/08/2012. Commons CC BY-SA 3.0. Referencias de Luis Rogelio HM de 2009 y 2015, Commons CC BY-SA 4.0. Ver Fotografias.csv y LEEME.md. Estudio sujeto a medición.')
p=list(map(Vector,parts[834][1][0]))
A=p[0];W=(p[4]-A).length;t=(p[4]-A).normalized();n=Vector((-t.y,t.x))
q=[Vector(((v-A).dot(t),(v-A).dot(n))) for v in p]
def marco(v):
    x,y,z=v
    return Vector((*(A+x*t+y*n),78.67+z))
M.map=marco
suelo=read(aqui.parent/'Nube'/'suelo2025.json')
def piso(x,y):
    X,Y=marco((x,y,0)).xy
    i,j=(152.5-Y)*2,(152.5+X)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    # Interpolación sobre los mismos triángulos del laboratorio (diagonal SO–NE no utilizada).
    if u>v:return (1-u)*suelo[a][b]+(u-v)*suelo[a+1][b]+v*suelo[a+1][b+1]-78.67
    return (1-v)*suelo[a][b]+(v-u)*suelo[a][b+1]+u*suelo[a+1][b+1]-78.67
r=M.r
def varias(c,a=.92,b=1.09):return scale(c,r.uniform(a,b))
crudo=col('c7ad94');cal=col('d2b292');mortero=col('ad9986');piedra=col('d2b494')
zocalo=col('c5a587');dintel=col('d2b798');filete=col('e6ceb1');sombra=col('a78b77')
teja=col('975f45');pizarra=col('5e6062');metal=col('343439');hierro=col('201e1c')
puerta=col('4b342b');pino=col('805e42');vidrio=col('7891a4')
# El cuerpo de Casco_2025 ya existe. Alzado físicamente separado, sin malla coplanaria.
testero=(q[3]-q[4]);L=testero.length
d=testero.normalized();normal=Vector((-d.y,d.x))
def lado(v):
    x,y,z=v
    return marco((*(q[4]+d*x+normal*y),z))
def frente(v):
    return marco(v)
def moldura(x1,x2,z1,z2,w,y,clase,mapper):
    M.box(x1-w,x1,y-.034,y,z1,z2,clase,'Piedra',mapper)
    M.box(x2,x2+w,y-.034,y,z1,z2,clase,'Piedra',mapper)
    M.box(x1-w,x2+w,y-.034,y,z2,z2+w,clase,'Piedra',mapper)
# Delante de la cubierta existente de 92,73–92,95 m. Alzado en X desde el extremo oeste.
planos=[[(1.388,1.528),(4.154,1.961)],[(1.563,1.303),(4.004,1.216)],[(1.561,1.245),(4.008,1.203)],[(1.538,1.361),(4.018,1.340)]]
altos=[(-1.85,-.557,2.966,3.874),(3.874,3.874,6.392,7.479),(7.479,7.479,9.931,10.928),(10.928,10.928,13.644,13.927)]
tono=col('e8cda3');dintel=col('d7b78e');piedra=col('d7b790');cuarcita=col('caab8d')
metal=col('302e28');forja=col('292723');olivo=col('7e9f8c');vidrio=col('67756e')
puerta=col('6d472c');postigo=col('4c3931');tela=col('8f827b')
def vano(a,b,x,h,z,j,i,mapper):
    # Vidrios, montantes, estores. Se toma la posición recogida en 2015 para los enrollables.
    fn=mapper
    M.box(a,b,-.035,-.009,h,z,postigo,'Madera',fn)
    M.box(a+.056,b-.056,-.057,-.028,h+.039,z-.063,puerta,'Madera',fn)
    M.box(a-.041,a+.031,-.154,-.022,h,z,cuarcita,'Piedra',fn)
    M.box(b-.031,b+.041,-.154,-.022,h,z,cuarcita,'Piedra',fn)
    M.box(a,b,-.146,-.022,z-.027,z+.043,cuarcita,'Piedra',fn)
    moldura(a,b,h,z,.112,-.126,dintel,fn)
    M.box(a-.078,b+.078,-.175,-.022,h-.04,h+.012,tono,'Piedra',fn)
    for u,v in [(a+.093,x-.046),(x+.046,b-.093)]:
        M.box(u,v,-.081,-.045,h+.052,h+(.757 if j else 1.409),varias(postigo),'Madera',fn)
        M.box(u+.063,v-.061,-.094,-.054,h+.135,h+(.672 if j else 1.316),varias(puerta),'Madera',fn)
        for H,Z in [(h+(.777 if j else 1.441),z-.746),(z-.68,z-.112)]:
            M.box(u,v,-.075,-.036,H,Z,varias(vidrio,.82,1.10),'Cristal',fn)
    M.box(x-.034,x+.034,-.085,-.032,h+.027,z-.069,puerta,'Madera',fn)
    if j==0:
        for i0 in (-1,1):
            xm=x+i0*(b-a)*.231
            M.box(xm-.015,xm+.015,-.097,-.056,h+1.391,z-.091,puerta,'Madera',fn)
            M.box(xm-.153,xm+.153,-.099,-.057,h+2.151,h+2.192,postigo,'Madera',fn)
            M.box(x+i0*.089-.017,x+i0*.089+.017,-.149,-.068,h+1.936,h+2.314,col('b2955f'),'Metal',fn)
    if j>0:
        k=tela if j==3 else olivo if j==1 else col('96908d')
        tope=h+.021 if j==3 or j==1 and i==1 else z-.77 if j==1 else z-.182
        M.box(a+.038,b-.038,-.121,-.087,tope,z-.03,k,'Tela',fn)
        for n0 in range(int((z-.032-tope)/.054)):
            v=tope+.054*n0
            M.box(a+.038,b-.038,-.127,-.119,v,v+.009,scale(k,.77),'Tela',fn)
        M.box(a+.027,b-.027,-.134,-.079,tope-.041,tope,scale(k,.72),'Tela',fn)
def paño(anchura,mapper,es_lateral):
    for j,(inferior,h,z,H) in enumerate(altos):
        prev=0
        ejes=planos[j] if not es_lateral else [(.839,.764)] if j==1 else []
        for i,(x,w) in enumerate(ejes):
            a=x-w*.5;b=x+w*.5
            M.box(prev,a,-.143,-.011,inferior,H,varias(piedra,.95,1.035),'Piedra',mapper)
            M.box(a,b,-.143,-.011,z,H,varias(piedra,.95,1.035),'Piedra',mapper)
            if h!=inferior:M.box(a,b,-.143,-.011,inferior,h,piedra,'Piedra',mapper)
            vano(a,b,x,h,z,j,i,mapper)
            for u in [prev+.075,a-.075]:
                if j==2:
                    for paso in [h+.538,h+1.062,h+1.646]:
                        M.box(u-.03,u+.03,-.159,-.138,paso,paso+.054,sombra,'Piedra',mapper)
            prev=b
        M.box(prev,anchura,-.143,-.011,inferior,H,varias(piedra,.95,1.035),'Piedra',mapper)
paño(W,frente,False);paño(L,lado,True)
def caja_esquina(vuelo,h,H,k):
    M.prism([(W,0,h),(W,-vuelo,h),(*(q[4]+d*-.01-normal*vuelo),h)],[(W,0,H),(W,-vuelo,H),(*(q[4]+d*-.01-normal*vuelo),H)],k)
caja_esquina(.143,-1.85,13.927,piedra)
# Cajeado de ménsulas talladas. Ejecutadas como perfiles, torso superior y resalto inferior.
def soporte(x,h,fn):
    for dx,w,k in [(0,.179,dintel),(-.13,.027,tono),(.13,.027,tono)]:
        P=[(x+dx-w,-v,h-z) for v,z in [(.126,.135),(.772,.135),(.764,.242),(.691,.324),(.549,.342),(.465,.393),(.427,.499),(.319,.596),(.123,.607)]]
        Q=[(u+2*w,v,z) for u,v,z in P]
        M.prism(P,Q,k,'Piedra',fn)
    M.box(x-.194,x+.194,-.864,-.124,h-.208,h-.135,tono,'Piedra',fn)
    M.cyl((x-.167,-.682,h-.221),(x+.167,-.682,h-.221),.083,cuarcita,'Piedra',9,None,fn)
    M.cyl((x-.167,-.29,h-.537),(x+.167,-.29,h-.537),.076,dintel,'Piedra',9,None,fn)
def baranda(a,b,y,h,fn,mods=None):
    segmentos=mods or round((b-a)/.145)
    for z,b0 in [(.066,.015),(.278,.014),(1.017,.021)]:
        M.box(a-.016,b+.016,y-.023,y+.023,h+z-b0,h+z+b0,forja,'Metal',fn)
    for k in range(segmentos+1):
        x=a+(b-a)*k/segmentos
        M.cyl((x,y,h+.068),(x,y,h+1.017),.0108,forja,'Metal',5,None,fn)
        if k%4==0:M.cyl((x,y,h+.241),(x,y,h+.313),.027,forja,'Metal',7,.012,fn)
        if k%2==0 and k+1<segmentos:
            for d0 in [1,-1]:
                xm=x+(b-a)/segmentos
                M.pipe([(xm,y,h+.245),(xm+d0*.084,y,h+.206),(xm+d0*.101,y,h+.137),(xm,y,h+.075)],.0073,forja,'Metal',5,fn)
for j,h in enumerate([3.874,7.479,10.928]):
    vuelo=[.851,.936,.974][j]
    retorno=min(L-.082,[1.585,2.231,2.348][j])
    for fn,longitud in [(frente,W),(lado,retorno)]:
        M.box(.008,longitud,-vuelo,-.095,h-.16,h-.019,dintel,'Piedra',fn)
        M.box(.001,longitud,-vuelo-.043,-.119,h-.042,h+.032,tono,'Piedra',fn)
        M.box(.009,longitud,-vuelo+.031,-.089,h-.191,h-.11,cuarcita,'Piedra',fn)
    caja_esquina(vuelo+.021,h-.15,h+.034,dintel)
    xc=W+vuelo*.825
    M.prism([(W,-vuelo,h-.153),(xc,-vuelo,h-.153),(*(q[4]-normal*vuelo),h-.153)],[(W,-vuelo,h+.013),(xc,-vuelo,h+.013),(*(q[4]-normal*vuelo),h+.013)],dintel)
    if j:
        for x in [.268,1.419,2.461,3.467,4.675,5.697]:soporte(x,h,frente)
        for x in [.386,1.746]:soporte(x,h,lado)
    baranda(.092,xc,-vuelo+.03,h,frente)
    baranda(.039,retorno-.045,-vuelo+.03,h,lado)
    for x,fn in [(.087,frente),(retorno-.045,lado)]:
        for dz in [h+.071,h+.278,h+1.017]:M.box(x-.016,x+.016,-vuelo+.026,-.113,dz-.017,dz+.017,forja,'Metal',fn)
        for k in range(1,6):
            y=-.119-(vuelo-.119)*k/6
            M.cyl((x,y,h+.069),(x,y,h+1.017),.012,forja,'Metal',5,None,fn)
    for dz in [h+.069,h+.278,h+1.017]:
        M.cyl((xc,-vuelo+.03,dz),(*(q[4]+d*.039-normal*(vuelo-.03)),dz),.019,forja,'Metal',6)
    for k in range(6):
        w=k/6
        u=Vector((xc,-vuelo+.03))*(1-w)+(q[4]+d*.039-normal*(vuelo-.03))*w
        M.cyl((*u,h+.063),(*u,h+1.017),.011,forja,'Metal',5)
# Toldo recogido, como en la fotografía de 2015. Sin rótulos ni terraceo.
for a,b,h,H,k in [(.174,5.716,3.113,3.724,col('726b5b')),(.118,5.748,3.048,3.135,col('453b31'))]:
    M.box(a,b,-.327,-.119,h,H,k,'Metal')
for i in range(39):
    a=.17+5.504*i/39
    b=a+5.504/39
    k=col('b3ac91') if i%2 else col('625d50')
    M.prism([(a,-.27,3.685),(b,-.27,3.685),(b,-.646,3.31),(a,-.646,3.31)],[(a,-.27,3.652),(b,-.27,3.652),(b,-.646,3.277),(a,-.646,3.277)],k,'Tela')
    M.plate([(a,3.316),(b,3.316),(b,3.227),((a+b)*.5,3.194),(a,3.227)],-.661,-.635,k,'Tela')
# Remates y cableado de esquina.
for x in [.071,W-.13]:
    M.cyl((x,-.207,-1.13),(x,-.207,13.836),.048,pizarra,'Metal',8)
for dz,grosor,y in [(13.832,.079,-.219),(13.91,.039,-.253),(13.948,.079,-.329)]:
    M.box(-.011,W+.021,y,-.021,dz,dz+grosor,tono)
M.cyl((0,-.331,14.023),(W,-.331,14.023),.052,pizarra,'Metal',9)
for i in range(3):M.pipe([(.003,-.174,3.539+i*.035),(W-.25,-.167,3.66+i*.027),(W+.129,-.15,3.675+i*.027)],.017,metal,'Metal',5)
x=W-.36
M.box(x-.046,x+.046,-.256,-.136,5.145,5.569,metal,'Metal')
M.pipe([(x,-.214,5.231),(x,-.66,5.501),(x,-.70,5.685)],.024,metal,'Metal',8)
def vidrio_luz(w,z):return [(x+u*w,-.698+v*w,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
M.prism(vidrio_luz(.094,5.66),vidrio_luz(.204,6.10),col('e4d8c6'),'Cristal')
M.prism(vidrio_luz(.225,6.093),vidrio_luz(.058,6.285),metal,'Metal')
for a,b in zip(vidrio_luz(.094,5.66),vidrio_luz(.204,6.10)):M.cyl(a,b,.016,metal,'Metal',6)
floor2025(s,l,(74,-11),29)
def camara(local,objetivo,lente,nombre):
    x,y=local
    cam=camera(s,l,marco((x,y,piso(x,y)+1.65)),marco(objetivo),lente)
    cam.name=nombre+' · 1,65 m'
    return cam
oblicua=camara((10.855,-14.262),(2.89,-.04,6.619),39.7,'Entrada desde el Trigo')
detalle=camara((4.203,-8.222),(3.121,-.21,6.177),28.3,'Carpintería y forja')
principal=camara((3.194,-16.678),(2.971,0,6.552),39.042,'Lectura de alzado')
# Cielo de estudio. Iluminación directa del frente sur.
w=s.world.node_tree
ilum=w.nodes['Background']
ilum.inputs['Strength'].default_value=.97
sky=w.nodes.new('ShaderNodeBackground')
sky.inputs['Color'].default_value=(.401,.669,1.,1.)
sky.inputs['Strength'].default_value=1.65
mezcla=w.nodes.new('ShaderNodeMixShader')
w.links.new(w.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mezcla.inputs[0])
w.links.new(ilum.outputs[0],mezcla.inputs[1]);w.links.new(sky.outputs[0],mezcla.inputs[2])
w.links.new(mezcla.outputs[0],w.nodes['World Output'].inputs[0])
s.cycles.max_bounces=2
s.cycles.adaptive_threshold=.027
for tag,(vs,fs,_) in M.mesh.items():
    for face in fs:
        assert len(set(tuple(vs[i]) for i in face))==len(face)
write(s,M,{'origen':'EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'sustituye_visual':[], 'sobre_parte':[834], 'requiere':'Casco_2025.glb','colision':'Huella 0834. Sin acceso interior. Sin obstáculos exentos.',
    'ancho_frente_m':round(W,3),'saliente_muro_m':.143,'ejes_desde_extremo_oeste_m':planos,
    'limites':'Lectura de 2009, 2012 y 2015. Zócalo hacia la plaza y aperturas de planta baja parcialmente ocultas, requieren fotografía reciente. Testeros y trasera sin desarrollar. Sin nombres y sin extrapolar mobiliario al terreno.'})
if os.getenv('RENDER') and not os.getenv('UNICA'):
    for idx,cam in [('detalle',detalle),('oblicua',oblicua)]:
        s.camera=cam
        s.render.filepath=str(root/'Capturas'/('Plaza834_'+idx+'.png'))
        bpy.ops.render.render(write_still=True)
