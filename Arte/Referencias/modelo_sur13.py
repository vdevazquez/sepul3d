"""Portal 13 de Plaza de España y su rincón. Se mantiene la menor cota de este extremo."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Dos cuerpos en el rincón del portal 13','Sur13_ensayo',(122,-60,77),
    'DGC 40227, 0706–0713. PNOA LiDAR 13/09/2025. Datos geométricos de estudio. Contraste institucional en consulta privada. Ver LEEME.md.',
    (121,-59),[('Desde la bocacalle',(132.941,-47.689),(123.006,-59.703,80.403),24.321),
    ('Arranque de la segunda cubierta',(117.223,-54.931),(115.521,-58.753,81.036),16.644),
    ('Acceso exterior al rincón',(128.838,-43.961),(122.651,-58.495,80.397),18.622)])
p6=[(.337594,-.040172,54.244462),(-.364174,.047184,114.479398)]
p7=[(-.014312,-.367494,74.923815),(-.013409,.406208,99.973730)]
p10=[(-.024597,-.354789,77.548269),(.022310,.342720,96.760603)]
hueso=col('d2c8b3');ocre=col('c8ab7f');castano=col('6d4c37');polvo=col('c0ad92')
faldones(M,706,p6,71.359,hueso,teja)
for i in [707,708,709]:faldones(M,i,p7,71.021,hueso,teja)
for i in [710,711,712,713]:faldones(M,i,p10,70.126,polvo,teja)
U=Frente(M,contorno(709)[2],contorno(707)[1])
V=Frente(M,contorno(707)[1],contorno(711)[2])
# Cuerpo con dos balconeras y un pequeño respiradero, banco y papelera junto al paramento.
U.box(.001,U.W-.001,-.095,.019,75.521,83.736,hueso)
for i in range(10):
    x=0
    z=76.002+.247*i
    while x<U.W-.021:
        X=min(U.W,x+M.r.uniform(.284,.814))
        if U.W-X<.138:X=U.W
        if M.r.random()<.874-i*.068:
            U.box(x+.008,X-.007,-.103,-.063,z,z+.235,scale(polvo,M.r.uniform(.746,1.093)))
        x=X
for j,x in enumerate([4.162,10.899]):
    h=77.516-.492*j
    U.vano(x,[1.484,1.246][j],h,h+2.402,'tablones',dintel)
    for k in range(6):
        X=x-.557+.189*k
        U.box(X,X+.172,-.164,-.131,h+.147,h+2.238,scale(castano,M.r.uniform(.698,1.152)),'Madera')
    U.vano(x,1.097,80.067-j*.416,82.314-j*.349,'doble',piedra,j==1)
    U.balcon(x-.968,x+.965,80.058-j*.401,.631,False,0 if j==0 else 2)
U.vano(10.906,.686,82.677,83.378,'ventilacion',ocre)
U.vano(14.023,1.043,76.402,78.481,'tablones',piedra)
U.vano(13.594,1.024,80.057,81.911,'ventilacion',dintel)
U.alero(83.883,.302);U.tubo(.211,77.482,83.827)
for j in range(47):
    x=.168+.312*j
    U.box(x-.078,x+.078,-.325,-.091,83.628,83.758,scale(piedra,M.r.uniform(.856,1.076)))
U.aplique(.041,81.845)
U.pipe([(.003,-.146,82.442),(3.221,-.165,82.409),(7.644,-.187,82.159),(11.837,-.142,82.304),(U.W,-.118,82.341)],.019,forja,'Metal',6)
U.box(.613,1.015,-.241,-.102,82.026,82.423,sombra,'Metal')
# Los retornos próximos al muro en z 77,55–77,75 sustentan la banda de altura del asiento.
muebles=[]
for x in [7.811,8.936]:
    U.box(x-.109,x+.111,-.518,-.192,U.suelo(x,-.358)-.14,77.561,dintel)
U.box(7.519,9.206,-.597,-.106,77.524,77.674,scale(tono,.931))
muebles.append(U.caja(8.363,-.351,1.687,.495,77.674-U.suelo(8.363,-.351)))
x=7.117;y=-.316
h=U.suelo(x,y)
U.cyl((x,y,h-.131),(x,y,h+1.123),.038,metal,'Metal',7)
U.cyl((x,y,h+.401),(x,y,h+1.034),.169,col('455049'),'Metal',12,.21)
U.cyl((x,y,h+1.023),(x,y,h+1.078),.215,metal,'Metal',12)
U.cyl((x,y,h+1.066),(x,y,h+1.084),.183,forja,'Metal',12)
muebles.append(U.caja(x,y,.423,.433,1.112))
# El extremo parcialmente visible conserva una balconera, varios huecos desiguales y la cornisa más alta.
V.box(.004,V.W-.007,-.092,.014,75.157,85.314,polvo)
for j in range(17):
    z=76.148+j*.368
    X=0
    while X<V.W-.01:
        Y=min(V.W,X+M.r.uniform(.429,1.225))
        if V.W-Y<.181:Y=V.W
        V.box(X+.004,Y-.005,-.098,-.084,z,z+.354,scale(polvo,M.r.uniform(.822,1.068)))
        X=Y
V.vano(1.376,.947,76.228,78.994,'tablones',dintel)
V.vano(3.393,1.184,76.166,78.829,'tablones',piedra)
V.vano(2.634,1.061,79.754,82.139,'doble',piedra)
V.balcon(1.512,3.713,79.752,.757,True,0)
V.vano(5.493,.783,80.041,81.786,'cristal',dintel)
for x,z in [(1.64,83.583),(3.346,83.43)]:V.vano(x,.693,z,z+.744,'ventilacion',dintel)
V.tubo(.212,76.009,85.427);V.alero(85.466,.421)
V.pipe([(.071,-.147,82.362),(3.272,-.183,82.006),(V.W-.018,-.179,82.315)],.016,forja,'Metal',5)
(aqui/'mobiliario_sur13.json').write_text(json.dumps(muebles,indent=2),encoding='utf-8')
terminar(s,M,camaras,{'sustituye_visual':list(range(706,714)),'sobre_parte':[],
    'mobiliario':'mobiliario_sur13.json','colision':'Huella DGC, banco y papelera de estudio. Sin acceso interior.',
    'lados_m':[round(f.W,3)for f in [U,V]],'planos_z_local_en_50_menos31':{'706':p6,'707_a_709':p7,'710_a_713':p10},
    'limites':'Portal 13. El punto de dirección supera 130 m. Menor cobertura visual del segundo cuerpo al fondo. Comprobar el mobiliario observado en 2015, el estado de los revestimientos y umbrales, el quiebro del rincón y las cubiertas posteriores.'})
