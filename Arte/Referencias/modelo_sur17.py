"""Portal 17. Dos frentes en el ángulo de la plaza, cuerpo alto y hastial sobre testero."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Esquina del portal 17','Sur17_ensayo',(87,-39,79),
    'DGC 40227, 0802–0805. PNOA LiDAR 13/09/2025. Datos geométricos de estudio. Contraste institucional en consulta privada. Ver LEEME.md.',
    (87,-39),[('Desde el quiosco',(88.732,-23.426),(88.651,-36.903,84.296),23.461),
    ('Esquina hacia los soportales',(75.264,-36.356),(85.728,-40.363,84.567),21.300),
    ('Desde la plaza',(80.077,-27.233),(86.762,-38.272,84.141),23.802)])
p3=[(.189007,.371840,87.062680)];p5=[(-.190469,-.369537,94.575230)]
claro=col('e8e4d7');marfil=col('dbd4bc');crema=col('dac49e')
faldones(M,803,p3,75.471,claro,teja);faldones(M,805,p5,76.312,claro,teja)
a,b=contorno(805),contorno(802)
U=Frente(M,a[3],a[2]);V=Frente(M,a[2],b[2])
# Portal orientado al nordeste. Una ventana enrejada abajo y un leve vuelo del cuerpo superior.
U.box(.003,U.W-.001,-.097,.02,78.462,82.431,marfil)
U.box(.005,U.W-.001,-.247,.018,82.358,89.089,claro)
U.vano(1.307,.946,80.164,81.791,'cristal',crema,False,True)
for j in range(7):
    x=.909+j*.133
    U.cyl((x,-.21,80.179),(x,-.21,81.767),.014,forja,'Metal',6)
F=Frente(M,U.a-U.n*.177,U.a+U.t*U.W-U.n*.177)
F.vano(1.479,1.072,82.935,84.936,'doble',marfil,True,True)
for x in [1.029,2.994]:F.vano(x,.648,86.378,87.246,'cristal',marfil)
for j in range(4):
    x=.481+j*1.017
    U.box(x-.109,x+.114,-.328,-.064,82.217,82.443,crema)
    U.box(x-.129,x+.132,-.344,-.048,82.394,82.493,piedra)
for z in [82.438,85.514,88.934]:
    F.box(.001,F.W-.002,-.147,.023,z,z+.146,marfil)
F.alero(89.154,.311);F.tubo(.136,79.494,89.201);F.aplique(F.W-.262,85.291)
F.box(F.W-.278,F.W+.018,-.093,.204,82.387,89.193,crema)
# El hastial sigue cuatro piezas catastrales. Perfil de cubierta desde los dos planos opuestos y la malla de Casco_2025.
W=V.W;cumbrera=4.212
arranque=89.184;alto=90.683
M.plate([(.001,78.182),(W-.002,78.182),(W-.002,89.089),(cumbrera,alto),(.001,arranque)],-.097,.072,claro,'Piedra',V)
for A,B,h,H in [(0,cumbrera,arranque,alto),(cumbrera,W,alto,89.089)]:
    M.plate([(A,h-.309),(B,H-.309),(B,H-.113),(A,h-.113)],-.169,-.071,marfil,'Piedra',V)
    M.plate([(A,h-.112),(B,H-.112),(B,H+.017),(A,h+.017)],-.192,-.064,dintel,'Piedra',V)
V.box(.004,.334,-.112,.062,78.429,89.073,crema)
V.box(.002,W-.013,-.106,-.074,78.073,79.663,piedra)
V.box(.002,W-.013,-.123,-.079,85.409,85.553,marfil)
V.vano(2.269,1.116,79.044,81.563,'tablones',piedra)
V.vano(5.572,1.269,78.973,81.518,'tablones',piedra)
V.vano(5.538,1.066,82.697,84.913,'doble',marfil)
V.vano(5.058,1.069,85.966,88.037,'doble',marfil,False,True)
for x in [3.847,4.499]:V.vano(x,.336,89.043,89.553,'ventilacion',marfil)
V.balcon(3.606,7.144,82.681,.967,True,4)
for z in [82.389,82.523]:
    V.pipe([(.003,-.128,z+.112),(2.201,-.181,z-.012),(3.897,-.147,z-.213),(6.305,-.153,z-.143),(W-.041,-.131,z+.106)],.013,forja,'Metal',5)
V.pipe([(.256,-.136,85.007),(.542,-.139,84.239),(.539,-.147,82.441),(1.282,-.141,82.395)],.018,forja,'Metal',6)
V.box(.782,1.281,-.156,-.077,82.267,82.706,scale(tono,.89))
V.box(1.514,3.124,-.189,-.129,81.807,82.18,scale(madera,1.573),'Madera')
V.box(3.106,3.441,-.143,-.088,80.427,81.218,scale(marfil,.633))
terminar(s,M,camaras,{'sustituye_visual':[803,805],'sobre_parte':[802,804],'requiere':'Casco_2025.glb',
    'colision':'Huella DGC, sin acceso al interior ni objetos exentos.',
    'lados_m':[round(f.W,3)for f in [U,V]],'planos_z_local_en_50_menos31':{'803':p3,'805':p5},
    'limites':'Lectura exterior de la esquina de España 17. El hastial rectifica desviaciones pequeñas entre cuatro aristas. Sin terraza ni rótulos. Contrastar vuelos, posición de placa, reja y huecos.'})
