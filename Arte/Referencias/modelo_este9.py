"""Esquina de la salida este de Plaza de España. Frente exterior de los portales 8 y 9."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Cuerpo de esquina y tres balconeras','Este9_ensayo',(100,-26,79),
    'DGC 40227, 0797 y 0798. PNOA LiDAR 13/09/2025. Testero según vista de Luis Rogelio HM, Sepulveda - 032, 31/10/2015, Commons CC BY-SA 4.0. Ver LEEME.md.',
    (100,-26),[('Desde la plaza',(82.461,-24.051),(95.193,-23.446,84.513),22.643),
    ('Los tres ejes del 9',(98.763,-36.375),(105.592,-29.399,85.497),17.151),
    ('En el giro',(96.554,-37.797),(101.441,-27.802,84.814),17.772)])
p8=[(.122554,.362507,83.335234),(-.086480,-.401391,99.367116),(.465714,-.183633,71.426390)]
p9=[(-.183729,-.496894,106.650580),(.150355,.445342,82.991853)]
arena=col('cfb78c');pardo=col('c09a64');revoco=col('e8dfce');blanco=col('ebe9d7')
faldones(M,797,p8,74.393,arena,teja)
faldones(M,798,p9,72.544,revoco,teja)
a,b=contorno(797),contorno(798)
T=Frente(M,a[2],a[1]);U=Frente(M,a[1],a[0]);V=Frente(M,b[0],b[3])
# El testero hacia la plaza. Balcones anclados a las bandas de ecos en z local 82,7 y 85,9.
T.box(.003,T.W-.003,-.093,.014,76.68,90.637,col('d5c7ac'))
T.balcon(.141,T.W-.098,82.742,.682,True,5)
T.vano(3.017,1.197,82.775,84.922,'doble',piedra,True)
T.balcon(2.167,3.892,85.943,.594,True,0)
T.vano(3.026,1.237,85.967,87.979,'doble',piedra,True)
T.vano(3.012,.548,88.941,89.546,'ventilacion',piedra)
# Se observa la parte alta de un hueco. No se asigna esta puerta como destino de navegación.
T.vano(3.051,1.001,78.963,81.362,'tablones',tono)
T.alero(90.726,.305)
for j in range(21):
    z=79.039+j*.543
    w=.474 if j%2==0 else .312
    T.box(T.W-w,T.W+.007,-.131,-.057,z,z+.527,scale(pardo,M.r.uniform(.76,1.11)))
    U.box(-.008,.774-w,-.134,-.044,z,z+.527,scale(pardo,M.r.uniform(.78,1.094)))
for h in [82.312,82.395]:
    T.pipe([(.003,-.139,h-.134),(3.699,-.154,h-.174),(5.475,-.149,h),(T.W,-.176,h)],.016,metal,'Metal',6)
# Frente principal. Las dos puertas de tablero quedan a cotas próximas, con dos filas de huecos diferentes.
U.box(.006,U.W-.003,-.092,.014,78.381,90.561,col('d8c69b'))
U.box(.003,U.W-.005,-.101,-.048,78.492,82.177,col('d8b478'))
for j in range(98):
    x=M.r.uniform(.132,7.663);z=M.r.uniform(82.322,90.31)
    w=M.r.uniform(.093,.489)
    U.box(max(.041,x-w*.5),min(U.W-.061,x+w*.5),-.096,-.071,z,z+M.r.uniform(.043,.197),scale(arena,M.r.uniform(.846,1.199)))
for x,h in [(2.637,79.325),(5.897,79.308)]:
    U.vano(x,1.392,h,81.833,'tablones',pardo)
    for k in range(4):
        for j in range(3):
            X=x-.596+.297*k;Z=h+.329+.601*j
            U.box(X,X+.236,-.173,-.142,Z,Z+.465,scale(madera,M.r.uniform(.91,1.41)),'Madera')
for h,H in [(82.869,84.927),(85.947,88.002)]:
    U.vano(2.792,1.135,h,H,'doble',piedra,h<84)
    U.balcon(1.913,3.644,h,.637,True,1)
for w,h,H in [(.719,83.875,84.914),(.851,86.656,87.923)]:
    U.vano(5.961,w,h,H,'cristal',pardo,True)
for x in [2.786,5.904]:U.vano(x,.648,89.112,89.746,'cristal',pardo,True,True)
U.aplique(.34,85.012)
U.tubo(U.W-.161,79.024,90.611)
U.alero(90.702,.262)
for h in [84.934,85.031]:
    U.pipe([(.001,-.156,h-.054),(3.056,-.194,h-.448),(4.953,-.177,h+.041),(7.941,-.197,h+.327)],.017,forja,'Metal',6)
U.pipe([(.001,-.137,82.352),(4.522,-.173,82.057),(7.946,-.156,82.229)],.014,forja,'Metal',6)
# Señal mural presente en el ángulo, sin letras ni símbolos comerciales.
U.cyl((.702,-.151,81.485),(.702,-.194,81.485),.313,col('8b3531'),'Metal',16)
U.cyl((.702,-.195,81.485),(.702,-.201,81.485),.245,col('32425a'),'Metal',16)
U.pipe([(.511,-.213,81.664),(.893,-.213,81.314)],.035,col('8b3531'),'Metal',6)
# Portal 9. Una galería corrida y seis balcones independientes, persianas verdes y alero oscuro.
V.box(.004,V.W-.008,-.089,.01,77.57,92.038,revoco)
V.box(.016,V.W-.025,-.103,-.057,77.496,79.924,piedra)
for x in [.246,V.W-.247]:
    for j in range(24):
        z=79.14+.533*j
        V.box(x-.231,x+.231,-.101,-.057,z,z+.527,scale(pardo,M.r.uniform(.863,1.094)))
for j,x in enumerate([1.764,4.653,7.576]):
    V.vano(x,[1.133,1.394,1.557][j],[79.383,79.27,79.197][j],81.744,['tablones','escaparate','tablones'][j],pardo,False)
    if j==1:
        for i in range(29):
            z=79.618+.062*i
            V.box(x-.667,x+.663,-.172,-.127,z,z+.049,col('775948'),'Metal')
    for k,(h,H) in enumerate([(82.932,85.259),(86.106,88.272),(89.256,91.248)]):
        V.vano(x,1.264,h,H,'doble',piedra,False)
        if k>0:V.balcon(x-.952,x+.957,h,.724,True,0)
        if (j==2 or k==1 or k==2):
            c=col('40604b') if k<2 else col('bfb7a2')
            y=.056 if k==1 or j==2 else 1.015
            V.box(x-.593,x+.593,-.159,-.141,h+y,H,c,'Madera')
            for n in range(round((H-h-y)/.066)):
                z=h+y+n*.066
                V.box(x-.591,x+.591,-.168,-.151,z,z+.014,scale(c,.56),'Madera')
            if k==1 and j==2:V.box(x-.021,x+.014,-.184,-.117,h+.008,H,scale(c,.519),'Madera')
        else:
            V.box(x-.548,x+.548,-.146,-.109,h+.126,H-.126,col('415849'),'Cristal')
            for X in [x-.586,x,x+.586]:V.box(X-.022,X+.022,-.164,-.131,h+.125,H-.118,blanco,'Madera')
            for Hh in [h+.699,H-.529]:V.box(x-.592,x+.592,-.166,-.133,Hh,Hh+.046,blanco,'Madera')
V.balcon(.002,V.W-.002,82.905,.927,True,7)
V.aplique(V.W-.163,85.941);V.tubo(.192,79.008,92.192)
V.alero(92.257,.248)
for z in [85.581,85.673,85.812,86.009]:
    V.pipe([(.193,-.154,z+.091),(4.164,-.121,z-.163),(8.806,-.159,z+.034),(V.W,-.181,z+.111)],.013,forja,'Metal',5)
V.cyl((2.264,.471,92.282),(2.264,.471,93.895),.016,metal,'Metal',5)
V.cyl((1.731,.471,93.763),(2.924,.471,93.763),.014,metal,'Metal',5)
for j in range(8):
    x=1.829+j*.123
    V.cyl((x,.274,93.754),(x,.631,93.754),.008,metal,'Metal',5)
terminar(s,M,camaras,{'sustituye_visual':[797,798],'sobre_parte':[],
    'colision':'Huella DGC sin entrada al interior. Sin obstáculos exentos.',
    'lados_m':[round(f.W,3)for f in [T,U,V]],'planos_z_local_en_50_menos31':{'797':p8,'798':p9},
    'limites':'Lectura exterior de los portales 8 y 9. Testero hacia la plaza parcialmente oculto en la fuente de 2015. Verificar el uso del hueco bajo, la señal, las carpinterías, los aleros, los cables y el color del revoco antes de cerrar los alzados.'})
