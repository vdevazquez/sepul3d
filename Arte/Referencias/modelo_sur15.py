"""Frente de dos inmuebles de la acera opuesta a los portales 10 y 11 de España."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Cambio de rasante en la acera de los portales 14 y 15','Sur15_ensayo',(112,-45,79),
    'DGC 40227, 0807 y 0808. PNOA LiDAR 13/09/2025. Datos geométricos de estudio. Contraste institucional en consulta privada. Ver LEEME.md.',
    (112,-45),[('Desde el 11',(118.821,-34.031),(115.899,-45.611,85.482),19.368),
    ('Bajo el cableado',(107.614,-33.259),(108.447,-44.031,85.493),18.368),
    ('La acera sur',(109.452,-32.792),(112.607,-44.742,85.374),18.167)])
a,b=contorno(808),contorno(807)
U=Frente(M,a[2],a[1]);V=Frente(M,b[4],b[3])
polvo=col('e3d6c3');ante=col('c3a97b');crema=col('dbbf87');verde=col('507463')
# Portal 14. Dos balconeras por piso, losa continua en primera y cuatro balcones aislados.
U.box(.002,U.W-.003,-.096,.008,78.316,91.956,polvo)
U.box(.012,U.W-.002,-.107,-.048,78.359,82.787,col('c5ad8b'))
for j,x in enumerate([3.398,7.511]):
    h=79.548+j*.275
    U.vano(x,[1.443,1.235][j],h,82.338,'tablones',piedra)
    for k in range(3):
        X=x-.531+k*.387
        U.box(X,X+.291,-.159,-.137,h+.191,82.239,scale(madera,.562),'Madera')
    for k,(h,H) in enumerate([(83.153,85.546),(86.239,88.426),(89.082,91.212)]):
        X=x+.03-.107*k
        U.vano(X,1.322,h,H,'doble',piedra,True)
        U.box(X-.612,X+.616,-.153,-.132,h+.112,H-.11,scale(verde,1-.054*k),'Madera')
        for n in range(27):
            z=h+.132+.069*n
            U.box(X-.609,X+.615,-.159,-.146,z,z+.012,scale(verde,.683),'Madera')
        if k:U.balcon(X-1.071,X+1.076,h,.797,True,0)
U.balcon(.003,U.W-.003,83.128,1.144,True,9)
U.alero(92.057,.469)
U.aplique(.371,86.091);U.tubo(.144,79.212,92.049)
for z in [85.987,88.775,91.804]:U.box(.013,U.W-.006,-.152,-.089,z,z+.106,tono)
for x in [.424,U.W-.317]:
    U.box(x-.144,x+.144,-.128,-.078,83.069,91.887,ante)
for z in [86.086,88.891]:
    U.pipe([(.156,-.177,z+.186),(4.551,-.179,z-.069),(U.W,-.192,z+.049)],.014,forja,'Metal',6)
for x,h,w in [(1.273,80.619,.198),(1.618,80.625,.261),(1.643,81.224,.248)]:
    U.box(x-.5*w,x+.5*w,-.227,-.108,h,h+.247,metal,'Metal')
U.cyl((5.959,-.113,81.781),(5.959,-.193,81.781),.335,col('823b32'),'Metal',16)
U.cyl((5.959,-.197,81.781),(5.959,-.206,81.781),.264,col('444956'),'Metal',16)
U.cyl((5.741,-.221,81.987),(6.16,-.221,81.561),.036,col('8a3932'),'Metal',6)
# Portal 15. Continuidad aparente de cornisa, distinta cota de balcones y pequeñas ventanas en el extremo.
V.box(.003,V.W-.012,-.093,.01,78.539,91.955,crema)
V.box(.009,V.W-.008,-.104,-.041,78.522,83.458,col('baa885'))
V.vano(1.379,.969,80.046,82.536,'tablones',dintel)
V.vano(3.819,1.432,80.049,82.572,'cristal',dintel)
for x in [3.436,4.228]:
    for k in range(4):
        for j in range(3):
            X=x-.303+j*.203;Z=80.26+.529*k
            V.box(X,X+.164,-.166,-.122,Z,Z+.387,scale(madera,M.r.uniform(.714,1.216)),'Madera')
V.box(2.447,5.437,-.318,-.117,82.496,82.906,scale(madera,.613),'Madera')
V.balcon(.136,V.W-.034,83.649,1.201,True,6)
V.vano(3.602,1.282,83.667,85.835,'doble',piedra,True)
for z,Z in [(86.447,88.584),(89.34,91.401)]:
    V.vano(3.489,1.232,z,Z,'doble',piedra)
    V.balcon(2.465,4.462,z,.833,True,0)
    V.vano(5.739,.647,z+1.019,Z-.064,'cristal',piedra)
V.tubo(V.W-.163,79.714,92.168);V.alero(92.078,.293)
for z in [85.774,85.867,89.078]:
    V.pipe([(.064,-.123,z+.158),(1.692,-.167,z-.117),(2.984,-.175,z-.041),(V.W-.134,-.177,z+.093)],.015,forja,'Metal',6)
for F,x in [(U,3.719),(V,3.553)]:
    F.cyl((x,.363,92.061),(x,.363,93.428),.019,metal,'Metal',6)
    F.cyl((x-.51,.363,93.259),(x+.531,.363,93.259),.014,metal,'Metal',5)
    for j in range(5):F.cyl((x-.305+j*.157,.193,93.254),(x-.305+j*.157,.603,93.254),.008,metal,'Metal',5)
terminar(s,M,camaras,{'sustituye_visual':[],'sobre_parte':[807,808],'requiere':'Casco_2025.glb',
    'colision':'Huella DGC sin entrada al interior. Sin obstáculos exentos.',
    'lados_m':[round(f.W,3)for f in [U,V]],
    'limites':'Lectura exterior de los portales 14 y 15. Sin volúmenes móviles de terraza, rótulos ni coches. Contrastar estado de puertas, posición de señales, alturas de bordillo y material.'})
