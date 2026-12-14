"""Cinco frentes documentados de la acera sur de Plaza de España. Exterior de ensayo."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Subiendo desde el Trigo · acera sur','Sur24_ensayo',(63,-33,79),
    'DGC 40227, 0751–0753 y 0756–0757. Vuelo LiDAR 13/09/2025. Alzados de trabajo. Ver LEEME.md.',
    (64,-35),[('Desde el cruce',(54.09,-16.704),(57.981,-27.798,83.227),29.12),
    ('Soportal y cornisa',(75.612,-29.512),(68.611,-35.785,83.22),21.16),
    ('Frente sur',(71.125,-16.208),(63.525,-33.108,83.792),22.247)])
# Faldones de la parte 0751. Cotas de trabajo respecto del origen horizontal (50,-31).
planos=[(.109584,.286965,90.361895),(-.117868,-.34840,90.585122)]
faldones(M,751,planos,72.05,cal,teja)
def frente(i,a,b):
    p=contorno(i)
    return Frente(M,p[b],p[a])
A=frente(751,2,4);B=frente(751,4,6);C=frente(751,6,7)
D=frente(752,1,2);E=frente(753,3,4);F=frente(756,4,5);G=frente(757,1,2)
muebles=[]
# Modelos de lectura. El escalón corto de 0751 se ve frontalmente al entrar en la plaza.
dorado=col('e0b977');crudo=col('dcc9a4');caliza=col('c3a778');pardo=col('ad8b66')
A.box(.007,A.W-.004,-.091,.02,78.492,88.165,dorado)
A.vano(1.946,1.187,79.309,81.934,'tablones',piedra)
A.box(1.277,2.658,-.422,-.142,78.936,79.297,caliza)
for x in [.158,3.911]:
    for k in range(13):
        h=79.11+.684*k
        A.box(x-.109,x+.109,-.096,-.038,h,h+.674,scale(piedra,M.r.uniform(.78,1.061)))
for x,h,H in [(1.911,82.516,84.986),(1.834,85.621,87.779)]:
    A.vano(x,1.203,h,H,'doble',piedra)
A.balcon(.006,3.963,82.537,.716,True,3);A.balcon(.881,2.935,85.67,.697,True,2)
A.alero(88.191,.247);A.tubo(A.W-.071,78.955,88.181)
for z in [81.966,82.04]:A.pipe([(.08,-.153,z),(2.136,-.143,z-.167),(A.W-.03,-.179,z-.118)],.014,forja,'Metal',5)
# Espaldón del entrante y el giro de las dos fachadas contiguas.
B.box(.028,B.W-.035,-.095,.019,77.682,87.891,cal)
B.box(B.W-1.482,B.W,-.586,-.094,82.349,82.552,tono)
B.reja(B.W-1.427,B.W-.071,-.554,82.557,.95,False)
B.tubo(B.W-.198,78.513,88.134)
# La baranda rodea el ángulo saliente en el encuentro de los dos frentes.
def continuidad(w,z):
    a=math.atan2(-B.n.y,-B.n.x);b=math.atan2(-A.n.y,-A.n.x)
    t=a+(b-a)*w;rad=.554+.137*w
    return Vector((*(A.a+rad*Vector((cos(t),sin(t)))),z))
arco=[continuidad(i/8,82.542) for i in range(9)]
M.prism([Vector((*A.a,82.542))]+arco,[Vector((*A.a,82.348))]+[p-Vector((0,0,.194))for p in arco],piedra)
for z in [82.601,83.495]:M.pipe([continuidad(i/8,z) for i in range(9)],.019,metal,'Metal',6)
for i in range(9):M.cyl(continuidad(i/8,82.551),continuidad(i/8,83.514),.012,metal,'Metal',5)
B.aplique(B.W-.537,84.891)
# Sector occidental del paño comercial. Tres escalas de huecos y pequeña lumbrera superior.
C.box(.005,C.W-.003,-.097,.013,76.776,89.095,col('d8b27e'))
C.vano(1.322,2.163,78.867,81.622,'cristal',dintel)
C.box(.214,2.523,-.198,-.097,81.373,81.804,col('675847'),'Madera')
C.vano(1.33,1.02,82.484,84.701,'doble',dintel,True)
C.vano(1.289,1.013,85.537,87.687,'doble',dintel,True)
C.vano(1.293,.699,88.287,88.614,'escaparate',caliza)
C.balcon(.046,2.637,82.466,.827,False,3);C.balcon(.021,2.631,85.532,.769,True,3)
C.alero(89.074,.301);C.tubo(.095,78.687,89.122)
D.box(.004,D.W-.014,-.095,.008,78.403,89.087,col('d4af7e'))
D.vano(1.482,.956,79.299,81.314,'cristal',dintel)
D.vano(1.487,1.015,82.143,84.173,'doble',dintel,True)
D.vano(1.474,.965,84.967,86.81,'doble',dintel,True)
D.vano(1.498,.965,87.095,88.624,'escaparate',dintel,True)
D.balcon(.084,D.W-.045,82.151,.792,False,2)
D.balcon(.839,2.103,84.952,.391,False,0)
D.alero(89.088,.303);D.tubo(.091,79.061,89.121)
for j in range(7):
    x=1.062+j*.137
    D.cyl((x,-.21,79.527),(x,-.21,81.198),.016,metal,'Metal',6)
for z in [79.716,80.832]:D.box(1.012,1.969,-.23,-.187,z,z+.034,metal,'Metal')
# Centro de la acera. Conservar la diferencia de coronación y los ejes únicos de los dos paños.
for tramo,J,H,plano in [(E,79.149,89.541,caliza),(F,78.897,87.976,crudo)]:
    tramo.box(.012,tramo.W-.012,-.093,.012,J-.571,H,plano)
    # Juntas orientativas del despiece visto de sillería. El tamaño exacto de cada bloque se debe levantar.
    for j in range(int((H-J+.32)/.533)):
        h=J-.295+.533*j
        x=0
        while x<tramo.W-.01:
            y=min(tramo.W,x+M.r.uniform(.752,1.354))
            if tramo.W-y<.231:y=tramo.W
            tramo.box(x+.003,y-.004,-.099,-.064,h,h+.52,scale(plano,M.r.uniform(.848,1.066)))
            x=y
    tramo.alero(H+.039,.394)
    tramo.balcon(.018,tramo.W-.017,82.171,1.211,True,5)
    for z in [84.665,84.714]:
        tramo.pipe([(.038,-.126,z),(tramo.W*.419,-.144,z-.172),(tramo.W-.043,-.121,z+.136)],.016,forja,'Metal',5)
E.vano(1.18,1.453,79.242,81.562,'cristal',pardo)
E.vano(3.43,1.084,79.338,81.561,'tablones',dintel)
E.box(.373,4.22,-.162,-.106,81.426,81.776,col('594632'),'Madera')
for h,H,w in [(82.178,84.467,1.316),(85.112,86.954,1.074),(87.247,89.023,1.084)]:
    E.vano(2.404,w,h,H,'doble',piedra,h>84.9)
E.balcon(1.131,3.728,85.103,.768,True,2);E.balcon(1.093,3.687,87.223,.754,True,2)
E.tubo(E.W-.092,79.125,89.518)
for x in [.422,1.004,3.875]:
    E.cyl((x,-.968,82.189),(x,-.968,82.47),.114,col('544235'),'Piedra',9,.161)
    for k in range(18):
        ang=tau*k/18
        E.cyl((x,-.968,82.473),(x+.189*cos(ang),-.968+.151*sin(ang),M.r.uniform(82.656,82.949)),.044,col('475636'),'Hoja',5,.019)
F.vano(2.152,1.364,79.139,81.385,'tablones',dintel)
for u in range(5):
    for k in range(8):
        x=1.564+u*.247;z=79.284+k*.244
        F.box(x,x+.185,-.197,-.143,z,z+.164,scale(col('996530'),M.r.uniform(.78,1.182)),'Madera')
F.vano(2.116,1.094,82.193,84.243,'doble',dintel)
F.vano(2.088,1.012,85.123,86.986,'doble',dintel)
F.balcon(1.402,2.821,85.12,.503,False,0)
F.aplique(5.031,84.929);F.tubo(.117,78.422,87.92)
for x,z,w,h in [(3.488,84.677,.231,.362),(3.748,84.571,.299,.393),(4.005,84.822,.234,.391)]:
    F.box(x-w*.5,x+w*.5,-.326,-.137,z,z+h,col('8f8878'),'Metal')
# Inmueble contiguo al entramado del número 19. El vuelo deja paso exterior bajo los dos balcones.
def saliente(x,w,h,H,k,tono,balcon=True):
    # Frente trasladado al plano superior observado en la nube y su proyección sobre la calle.
    G2.vano(x,w,h,H,k,tono)
    if balcon:G2.balcon(.029,G.W-.015,h,.944,False,0)
G2=Frente(M,G.a-2.116*G.n,G.a+G.W*G.t-2.116*G.n)
rosa=col('cfaa94');paja=col('edcb95')
G.box(.031,G.W-.028,-2.116,.01,81.451,89.103,paja)
G.box(.021,G.W-.014,-.093,.012,75.99,81.49,caliza)
G.box(.012,G.W,-2.112,-.107,81.422,81.634,madera,'Madera')
G.vano(1.116,.956,77.036,81.072,'tablones',dintel)
G.vano(2.639,.871,76.728,80.902,'cristal',dintel)
saliente(1.715,1.094,81.632,83.782,'doble',rosa)
saliente(1.692,1.107,84.592,86.742,'doble',rosa)
saliente(1.709,.82,87.704,88.769,'cristal',rosa,False)
G2.reja(1.276,2.122,-.203,87.708,.411,True)
for x in [.18,G.W-.18]:
    for i in range(16):
        h=81.68+.46*i
        G2.box(x-.107,x+.107,-.052,.021,h,h+.456,scale(rosa,M.r.uniform(.811,1.11)))
G2.alero(89.174,.988)
for k in range(8):
    x=.111+k*.458
    for z in [81.62,84.574,89.128]:
        G2.box(x-.061,x+.061,-.969,-.016,z-.218,z-.109,viga,'Madera')
G.box(.035,G.W-.031,-2.258,-1.908,81.242,81.464,viga,'Madera')
for x in [.382,G.W-.143]:
    y=-2.065
    h=G.suelo(x,y)
    G.box(x-.141,x+.141,y-.158,y+.158,h-.126,h+.187,dintel)
    G.cyl((x,y,h+.171),(x,y,81.116),.139,crudo,'Piedra',11,.103)
    G.cyl((x,y,81.086),(x,y,81.191),.112,dintel,'Piedra',11,.161)
    G.box(x-.161,x+.161,y-.169,y+.169,81.157,81.291,piedra)
    muebles.append(G.caja(x,y,.328,.333,81.259-h))
(aqui/'mobiliario_sur24.json').write_text(json.dumps(muebles,indent=2),encoding='utf-8')
terminar(s,M,camaras,{'sustituye_visual':[751],'sobre_parte':[752,753,756,757],'requiere':'Casco_2025.glb',
    'mobiliario':'mobiliario_sur24.json','colision':'Huella DGC y dos soportes del paño contiguo a 19.',
    'lados_m':[round(f.W,3)for f in [A,B,C,D,E,F,G]],'planos_z_local_en_50_menos31':planos,
    'limites':'Alzado y huecos provisionales. Comprobar entrantes entre los portales 23 y 24, pilares 20 y 19 y vuelos sobre acera. Sin interiores, nombres, rótulos ni coches.'})
