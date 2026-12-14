"""Entrada al Teatro Bretón y cuerpo volado. Blender 4.3.2. Unidad = metro.
El paso se presenta en el diagnóstico de forma. La colisión de 0534 sigue íntegra.
"""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
sys.path.insert(0,str(aqui))
from contactos import proponer,escribir
import taller
taller.root=aqui
from taller import *
formas=read(aqui/'formas_teatro.json')
control=read(aqui/'control_teatro.json')
suelo=read(aqui.parent/'Nube'/'suelo2025.json')
def zsuelo(p):
    u=(152.5-p[1])*2;v=(152.5+p[0])*2;i=int(u);j=int(v);u-=i;v-=j
    if u+v<=1:return (1-u-v)*suelo[i][j]+u*suelo[i+1][j]+v*suelo[i][j+1]
    return (u+v-1)*suelo[i+1][j+1]+(1-u)*suelo[i][j+1]+(1-v)*suelo[i+1][j]
def P(q,h):return Vector((q[0],q[1],h))
def entre(a,b,t):return a+(b-a)*t
s,c,luces=setup('Subida El Salvador · El pie del Teatro')
s.render.resolution_x=1440;s.render.resolution_y=904
M=Model('Teatro_ensayo',(19.9,2.95,86.70),'Parte_0535 y Parte_0534, DGC 40227. Vuelo LiDAR PNOA de 13/09/2025. Lectura exterior de DGC 13/04/2015 y fotografía teatro02 del Ayuntamiento de Sepúlveda. Obra geométrica sin fotografías ni texturas externas. Vano lateral sin validación. Ver Arte/Subida/LEEME.md.')
rd=M.r
def tono(color,a=.91,b=1.07):return scale(color,rd.uniform(a,b))
crudo=col('e8d2bb');piedra=col('cab494');arena=col('decbac');muro=col('bcaa92')
hierro=col('303336');tubo=col('5e5853');sombra=col('302e28')
cera=col('483427');nogal=col('5e4630'); puerta=col('393433');cristal=col('4a5f69');teja=col('a1654a')
M.envelope(formas['535'],78.70,crudo,teja)
# El cuerpo 0534 vuela sobre el paso. La cota visible de su intradós es solo una hipótesis.
M.envelope(formas['534'],89.46,col('dec8b6'),teja)
q=list(map(Vector,parts[535][1][0]));A,B=q[3],q[2]
t=(B-A).normalized();normal=Vector((-t.y,t.x));L=(B-A).length
def frente(v):
    x,y,z=v
    return P(A+x*t+y*normal,86.70+z)
M.map=frente
# Parte_0535. La inclinación del remate sale del faldón de la nube.
def borde(x):
    p=frente((x,0,0))
    return min(C+a*p.x+b*p.y for C,a,b in control['535']['alturas_internas_m'])-86.70
for i in range(10):
    z=.426*i-.087
    M.box(.011,.379 if i%2==0 else .282,-.064,-.007,z,z+.412,tono(arena))
for i in range(10,12):
    z=.426*i-.087
    M.box(.011,.242,-.053,-.003,z,z+.412,tono(piedra))
M.box(.34,1.862,-.018,.005,-.225,.394,scale(crudo,.86))
M.box(3.663,L,-.018,.005,-.225,.394,scale(crudo,.86))
# Puerta de dos hojas desiguales sobre montante y dintel de piedra.
for a,b in [(1.794,1.966),(3.464,3.636)]:
    M.box(a,b,-.136,-.019,-.122,2.355,tono(piedra))
M.box(1.795,3.633,-.133,-.019,2.184,2.379,tono(piedra))
M.box(1.847,3.587,-.174,-.017,2.381,2.439,arena)
M.box(1.947,3.489,-.048,-.003,-.078,2.204,sombra,'Madera')
for a,b in [(1.983,2.936),(2.973,3.452)]:
    M.box(a,b,-.065,-.028,-.076,2.144,puerta,'Madera')
    for j in range(10):
        h=.026+j*.208
        M.box(a+.038,b-.039,-.068,-.054,h,h+.184,tono(puerta,.94,1.20),'Madera')
M.box(2.932,2.974,-.073,-.031,-.04,2.225,hierro,'Metal')
M.cyl((2.972,-.064,.994),(2.972,-.152,.994),.019,hierro)
M.cyl((2.784,-.153,.994),(2.987,-.153,.994),.021,hierro)
# Recercado de dintel y basamento, sin interiores asignados al edificio real.
M.box(2.61,2.836,-.166,-.122,2.266,2.338,col('a6a394'),'Metal')
M.box(2.183,3.261,-.038,-.012,3.541,4.496,cera,'Madera')
M.box(2.212,3.235,-.046,-.034,3.572,4.447,cristal,'Cristal')
for a,b in [(2.006,2.170),(3.267,3.429)]:M.box(a,b,-.101,-.017,3.55,4.46,tono(arena))
M.box(2.04,3.393,-.115,-.018,4.459,4.708,tono(arena))
M.box(2.166,3.283,-.129,-.018,3.512,3.562,tono(arena))
# Silueta del relieve municipal entre ambos vanos. Motivo interior a verificar.
def escudo(x,z,k,c,y):
    p=[(-.257,.19),(-.249,-.063),(-.18,-.21),(0,-.303),(.18,-.21),(.249,-.063),(.257,.19)]
    M.plate([(x+k*i,z+k*j) for i,j in p],y,y+.072,c)
    M.box(x-.25*k,x+.25*k,y-.02,y+.016,z+.216*k,z+.254*k,c)
    for i in [-2,-1,0,1,2]:
        M.box(x+(i*.096-.036)*k,x+(i*.096+.036)*k,y-.02,y+.036,z+.25*k,z+(.299+(.067 if i%2==0 else 0))*k,c)
escudo(2.72,2.957,1.08,piedra,-.132)
M.box(2.706,2.745,-.153,-.076,2.762,3.145,arena)
M.box(2.51,2.942,-.151,-.081,2.930,2.965,arena)
M.box(.628,1.042,-.067,-.02,2.39,3.348,col('e2e4de'),'Metal')
escudo(.835,2.812,.292,col('9f3927'),-.084)
# Trazo propio y legible del rótulo cívico. Los textos pequeños permanecen pendientes.
letras=dict(T=['041424','1410'],E=['24040020','0222'],A=['0003142320','0222'],R=['000424221202','1220'],O=['0004242000'],B=['000424221202','02222000'],N=['00042024'])
def linea(txt,z):
    for j,k in enumerate(txt):
        x=.835-.5*(len(txt)-1)*.056+j*.056
        for tr in letras[k]:
            pts=[(x+(int(tr[i])-1)*.018,-.073,z+int(tr[i+1])*.016)for i in range(0,len(tr),2)]
            M.pipe(pts,.0039,hierro,'Esmalte',6)
linea('TEATRO',3.192);linea('BRETON',3.084)
M.cyl((.857,-.074,3.16),(.887,-.074,3.179),.0035,hierro,'Esmalte',6)
# Farol de brazo y desagües en los bordes de la vista.
M.box(-.033,.056,-.073,.018,3.497,3.883,hierro,'Metal')
M.pipe([(.011,-.066,3.73),(-.185,-.252,3.806),(-.477,-.442,3.888),(-.572,-.454,3.86)],.018,hierro)
M.pipe([(.01,-.066,3.589),(-.183,-.24,3.694),(-.369,-.365,3.85)],.014,hierro)
def anillo(r,h):return [(-.541+u*r,-.448+v*r,h) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
M.prism(anillo(.117,3.869),anillo(.191,4.268),col('babcae'),'Cristal')
M.prism(anillo(.216,4.263),anillo(.019,4.414),hierro,'Metal')
M.prism(anillo(.125,3.897),anillo(.035,3.841),hierro,'Metal')
for a,b in zip(anillo(.121,3.877),anillo(.197,4.271)):M.cyl(a,b,.012,hierro)
M.pipe([(-.021,-.077,-.137),(-.021,-.077,3.991),(-.238,-.078,4.28),(-.238,-.077,borde(0)-.055)],.047,tubo,res=10)
M.pipe([(L-.042,-.079,-.198),(L-.042,-.079,3.814),(L-.085,-.063,4.186),(L-.082,-.063,5.63)],.046,tubo,res=10)
for h in [.713,2.66,4.1]:M.cyl((L-.042,-.079,h),(L-.042,-.079,h+.037),.056,hierro,res=10)
M.cyl((0,-.043,borde(0)-.063),(L,-.043,borde(L)-.063),.054,tubo,res=10)
M.pipe([(-.24,-.109,borde(0)-.052),(-.13,-.109,borde(0)-.021),(.009,-.06,borde(0)-.032)],.064,tubo)
# Papelera frente a la esquina derecha. Estudio de volumen, sin emblemas comerciales.
px=4.29;py=-.307
M.cyl((px,py,.55),(px,py,1.036),.14,hierro,'Metal',16,r2=.172)
for h in [.57,.625,1.036]:M.cyl((px,py,h),(px,py,h+.019),.176 if h>1 else .154,tubo,'Metal',16)
M.pipe([(L,-.02,.37),(px+.205,-.29,.37),(px+.205,-.29,1.024)],.025,hierro)
M.cyl((px+.207,py,.719),(px+.077,py,.719),.031,hierro)
M.box(px-.055,px+.055,py-.163,py-.154,.789,.823,col('847a62'),'Metal')
papelera=[[round(k,4) for k in frente((px+d*.18,py+e*.18,0)).xy] for d,e in [(-1,-1),(1,-1),(1,1),(-1,1)]]
# Paso lateral comprobado solo visualmente. No convierte el cuerpo en ruta.
a,b,c0,d0=list(map(Vector,parts[534][1][0]))
def cuerpo(t):
    x,y,z=t
    return P(entre(entre(b,c0,y),entre(a,d0,y),x),z)
M.map=cuerpo
M.box(0,.122,.001,.999,85.89,89.475,piedra)
M.box(.966,.999,.001,.999,85.78,89.469,crudo)
for j in range(9):M.box(.003,.128,-.003,.064,86.471+j*.333,86.785+j*.333,tono(muro))
for j in range(13):
    p=j*(.97/12)
    M.box(.067,.979,p,p+.025,89.301,89.457,tono(nogal),'Madera')
M.box(.116,.997,-.002,.03,89.256,89.473,cera,'Madera')
for j in range(13):
    x=(j+.5)/13
    M.cyl((x,-.029,92.408),(x,.044,92.575),.075,tono(teja),'Teja',8,r2=.064)
M.map=Vector
camera(s,luces,(18.404,-2.729,zsuelo((18.404,-2.729))+1.65),(21.291,2.68,89.79),24)
floor2025(s,luces,(20,4),16)
info=dict(proyecto='Subida El Salvador · Teatro Bretón',sustituye_visual=[534,535],sobre_parte=[],mobiliario='mobiliario_teatro.json',formas='formas_teatro.json',control='control_teatro.json',descripcion='Dos envolventes. Entrada actual del Teatro y vista del vuelo lateral. Sin enlace probado. En juego se mantienen las dos colisiones originales.',provisional='Vanos, relieve municipal, rótulo a mano, farol, bajantes, papelera, carpintería, gálibo e intradós, aleros y unión de las cubiertas. Mantener sin navegación. Los paños no visibles permanecen lisos.',escala_m=1,lectura_pie_camara_m=1.65,creditos=read(aqui/'control.json')['credito'])
escribir(proponer(dict(puntos=papelera,alto=1.13)))
(aqui/'Capturas').mkdir(exist_ok=True)
write(s,M,info)
