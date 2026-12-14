"""Frente de Plaza de España 5–7 y quiosco. Los pasos de la galería requieren cotejo de rasantes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Galería de siete arcos y quiosco','Soportales_ensayo',(86,-14,79),
    'DGC 40227, 0829–0832. PNOA LiDAR 13/09/2025. Lectura de Sepulveda - 032, Luis Rogelio HM, 31/10/2015, Commons CC BY-SA 4.0. Contraste institucional de los vanos. Ver LEEME.md.',
    (87,-13),[('Siete arcos',(75.412,-20.655),(86.106,-14.971,82.64),25.827),
    ('Frente del quiosco',(83.122,-27.963),(84.125,-18.761,80.829),38.112),
    ('Portales 5 al 7',(79.235,-29.592),(87.863,-14.622,83.031),21.872)])
# Los planos se refieren a (50,−31) en metros locales. La parte 0831 sigue en Casco_2025.
planos5=[(-.152797,-.470871,106.897561),(.1804,.473764,73.575395)]
planos7=[(-.142452,-.435514,105.834853),(.150628,.395198,76.05386)]
siena=col('d7af71');marfil=col('e8d6b3');oro=col('d4ab69');polvo=col('dcc699')
faldones(M,832,planos5,70.071,siena,teja)
faldones(M,830,planos7,69.829,marfil,teja)
faldones(M,829,planos7,82.274,marfil,teja)
def frente(i,a,b):
    p=contorno(i)
    return Frente(M,p[b],p[a])
def avance(F,d):
    return Frente(M,F.a-F.n*d,F.a+F.t*F.W-F.n*d)
U,V,W=frente(832,4,0),frente(831,3,0),frente(830,0,1)
A,B,C=avance(U,2.214),avance(V,2.214),frente(829,1,2)
muebles=[]
# Los dos primeros vuelos se sitúan por debajo de los faldones medidos, en continuidad con el cuerpo trasero.
for F,P,H0,H1,h,f in [(U,A,88.33,88.356,89.058,siena),(V,B,88.371,88.433,89.185,polvo)]:
    P.box(.003,P.W-.005,-.083,2.259,81.817,88.169,f)
    P.box(.002,P.W-.003,-.115,2.247,81.746,81.918,dintel)
    for z,b,t in [(88.135,-.089,piedra),(88.213,-.131,tono),(88.256,-.174,dintel)]:
        P.box(.001,P.W-.004,b,.026,z,z+.104,t)
    base=[(x,y,z) for x,y,z in [(0,-.198,H0),(P.W,-.198,H1),(P.W,2.245,h+.04),(0,2.245,h-.044)]]
    M.prism([(x,y,88.105)for x,y,z in base],[(x,y,z-.072)for x,y,z in base],f,'Piedra',P)
    M.prism([(x,y,z-.08)for x,y,z in base],base,teja,'Teja',P)
    F.box(.008,F.W-.009,-.092,.007,75.72,81.771,col('bd9e75'))
# Los huecos en sombra son de estudio. La cara del muro respeta las huellas, la rasante no se corrige.
for x,h in [(1.775,77.379),(5.313,77.32),(8.844,77.105)]:
    U.vano(x,1.336,h,81.333,'tablones',sombra)
V.vano(1.462,1.133,76.981,81.084,'tablones',sombra)
V.vano(4.702,1.186,76.811,81.068,'cristal',sombra)
W.box(.007,W.W-.009,-.086,.017,75.261,82.279,marfil)
W.vano(2.162,.963,79.371,81.093,'cristal',dintel,False,True)
W.aplique(.79,80.642)
# Soportes de sillería y dovelas. Flecha, directriz y profundidad provisionales, diferentes para cada paño.
def arcada(F,n,arr,rise,ancho,cima,tinte,hondo,redondo=False,ajena=False):
    a=ancho*.5
    ejes=[a+(F.W-2*a)*i/n for i in range(n+1)]
    if ajena:ejes[0]=-.107
    for i,x in enumerate(ejes):
        if ajena and i==0:continue
        y=hondo*.5-.051
        h=F.suelo(x,y)
        F.box(x-a,x+a,-.117,hondo,h-.334,arr+.104,tinte)
        piezas=max(3,round((arr-h)/.426))
        for k in range(piezas):
            z=h+(arr-h)*k/piezas
            F.box(x-a-.014,x+a+.014,-.131,hondo+.012,z,z+(arr-h)/piezas-.008,scale(tinte,M.r.uniform(.858,1.062)))
        for b,w,t in [(0,.048,.132),(.13,.027,.059),(arr-h-.136,.025,.073),(arr-h-.066,.062,.084)]:
            F.box(x-a-w,x+a+w,-.132-w,hondo+w,h+b-.013,h+b+t,scale(tinte,.951))
        muebles.append(F.caja(x,y,ancho+.071,hondo+.168,max(1.85,arr-h+.089)))
    for i,(l,r) in enumerate(zip(ejes,ejes[1:])):
        inicio=l+a;fin=r-a
        x=(inicio+fin)*.5;rx=(fin-inicio)*.5
        R=(rx*rx+rise*rise)/(2*rise)
        ang=math.asin(min(rx/R,1.0));o=arr+rise-R
        def punto(t,d):return (x+(R+d)*sin((t*2-1)*ang),o+(R+d)*cos((t*2-1)*ang))
        nna=17 if redondo else 13
        for k in range(nna):
            v0=k/nna;v1=(k+1)/nna
            p,q=punto(v0,0),punto(v1,0)
            M.plate([p,q,(q[0],cima),(p[0],cima)],-.091,hondo,scale(tinte,.877),'Piedra',F)
            t=.359 if redondo else .329
            M.plate([punto(v0+.0007,0),punto(v1-.0007,0),punto(v1-.0007,t),punto(v0+.0007,t)],-.145,hondo+.024,scale(tinte,M.r.uniform(.877,1.049)),'Piedra',F)
            for d,D,y in [(t+.011,t+.068,-.189),(.002,.037,-.162)]:
                M.plate([punto(v0,d),punto(v1,d),punto(v1,D),punto(v0,D)],y,-.086,scale(tinte,1.063),'Piedra',F)
        F.box(max(.002,l-a),max(.01,inicio)+.003,-.111,hondo,arr-.065,cima,tinte)
        if i==n-1:F.box(fin-.004,F.W-.002,-.112,hondo,arr-.069,cima,tinte)
arcada(A,3,80.908,.389,.672,81.832,oro,.516)
arcada(B,2,80.894,.397,.588,81.832,polvo,.501,False,True)
arcada(C,2,80.051,1.262,.609,82.318,tono,.643,True)
# Portal 5. Balcón corrido, dos pequeños relieves y coronación de tres remates.
for k in range(13):
    z=82.021+k*.471
    for j in range(11):
        x=j*A.W/11
        A.box(x+.004,x+A.W/11-.003,-.095,-.048,z,z+.464,scale(siena,M.r.uniform(.88,1.057)))
for x in [1.931,5.309,8.678]:
    A.vano(x,1.254,82.089,84.483,'doble',siena,True)
    A.vano(x,1.154,85.252,87.552,'doble',siena,True)
    A.balcon(x-1.071,x+1.071,85.211,.631,False,0)
for x in [3.574,6.967]:
    ancho=.361
    M.plate([(x-ancho,83.958),(x+ancho,83.958),(x+.248,83.625),(x,83.419),(x-.248,83.625)],-.192,-.068,scale(dintel,.896),'Piedra',A)
    for y in [x-.363,x+.363]:
        A.cyl((y,-.153,83.805),(y,-.181,83.954),.066,piedra,'Piedra',8,.113)
for x in [1.889,5.31,8.704]:
    A.box(x-.101,x+.101,-.173,.047,88.236,88.503,dintel)
    A.cyl((x,-.071,88.482),(x,-.071,88.626),.116,piedra,'Piedra',8,.082)
    A.cyl((x,-.071,88.597),(x,-.071,88.761),.105,piedra,'Piedra',8,.041)
A.balcon(.021,A.W-.013,82.066,.342,False,0)
A.aplique(A.W-.071,84.614);A.tubo(A.W-.094,78.107,88.374)
A.box(6.43,7.173,-.406,-.091,84.613,84.872,metal,'Metal')
for x in [3.434,6.661]:
    A.pipe([(x,-.151,84.164),(x,-.188,84.66),(x-.123,-.216,84.806),(x-.244,-.423,84.83),(x-.381,-.511,84.617)],.018,metal,'Metal',6)
for x in [0.376,3.546,6.995,10.148]:
    for z,Z in [(82.119,84.748),(85.162,87.765)]:
        for xx in [x-.493,x+.493]:
            if .26<xx<A.W-.26:A.box(xx-.021,xx+.021,-.131,-.089,z,Z,dintel)
        A.box(max(.036,x-.483),min(A.W-.026,x+.483),-.125,-.089,Z,Z+.046,dintel)
# Portal 6. Dos balconeras por piso, ocho ménsulas de la solana alta y antena.
for x in [1.861,5.182]:
    B.vano(x,1.216,82.033,84.278,'doble',polvo)
    B.vano(x,1.154,85.177,87.231,'doble',piedra)
    for h in [84.091,87.083]: B.box(x-.599,x+.599,-.183,-.132,h,h+.127,col('73654f'),'Madera')
B.balcon(.021,B.W-.023,82.044,.349,True,0);B.balcon(.178,B.W-.117,85.167,.841,True,5)
B.tubo(B.W-.077,77.728,88.386)
B.cyl((5.159,.418,88.419),(5.159,.418,89.98),.016,metal,'Metal',5)
B.cyl((4.83,.418,89.949),(5.478,.418,89.949),.013,metal,'Metal',5)
# Portal 7. Cuatro balconeras independientes con ménsulas y cerrajería oscura.
C.box(.003,C.W-.003,-.095,.02,82.223,87.896,col('efe4cc'))
for x in [1.701,4.981]:
    for j,z in enumerate([82.414,85.242]):
        C.vano(x,1.421,z,z+2.139,'doble',tono,True)
        C.balcon(x-1.131,x+1.131,z,.593,True,2 if j else 0)
C.alero(88.019,.289);C.tubo(.176,78.212,88.073)
for z in [84.523,84.604]:
    C.pipe([(.044,-.111,z),(3.616,-.138,z-.061),(4.713,-.144,z-.217),(6.598,-.119,z-.151)],.016,metal,'Metal',6)
# Quiosco de la plaza. Ajuste independiente del alero y los cuatro faldones con clase 4.
datos=read(aqui/'Quiosco.json')
p=Vector(datos['centro_xy_m']);r=datos['angulo_x_este_radianes']
Q=Frente(M,p,p+Vector((cos(r),sin(r))))
z=datos['cota_central_m'];a=1.692;b=a*datos['pendiente_x']/datos['pendiente_y']
h=z-a*datos['pendiente_x']
chapa=col('48423a');castano=col('4f3e32');hierro=col('62594c')
Q.box(-1.36,1.36,-1.318,1.318,78.852,h-.015,chapa,'Metal')
Q.box(-1.397,1.397,-1.354,1.354,79.163,79.931,castano,'Madera')
Q.box(-1.411,1.411,-1.361,1.361,79.939,79.994,hierro,'Metal')
Q.box(-a,a,-b,b,h-.145,h+.013,chapa,'Metal')
base=[(x,y,h)for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
M.prism(base,[(x*.018,y*.018,z-.008)for x,y,w in base],col('776d5e'),'Metal',Q)
Q.cyl((0,0,z-.01),(0,0,z+.125),.062,metal,'Metal',8,.014)
for x,y,w in base:Q.cyl((x,y,w),(0,0,z),.018,hierro,'Metal',6)
for x in [-1.334,-.445,.445,1.334]:
    for y in [-1.331,1.331]:
        Q.box(x-.047,x+.047,y-.042,y+.042,79.1,h-.136,castano,'Madera')
for y in [-1.317,-.441,.441,1.317]:
    for x in [-1.372,1.372]:
        Q.box(x-.047,x+.047,y-.042,y+.042,79.1,h-.136,castano,'Madera')
for x in [-.892,0,.892]:
    Q.box(x-.388,x+.388,-1.338,-1.295,80.005,h-.206,col('302f2b'),'Cristal')
    Q.box(x-.388,x+.388,-1.347,-1.301,80.592,80.627,castano,'Madera')
    for j in range(3):
        X=x-.327+j*.224
        Q.box(X,X+.184,-1.346,-1.337,80.096,80.451,scale(col('765836'),M.r.uniform(.575,1.128)),'Madera')
    Q.box(x-.372,x+.379,-1.362,-1.335,80.123,80.158,hierro,'Metal')
    Q.box(x-.377,x+.373,-1.362,-1.335,80.431,80.469,hierro,'Metal')
for x,X in [(-1.363,-1.397),(1.363,1.397)]:
    for y in [-.879,0,.879]:
        Q.box(x,X,y-.374,y+.374,80.014,h-.162,col('302f2b'),'Cristal')
        for k in range(4):
            for j in range(3):
                Y=y-.329+.226*j;Z=80.057+.321*k
                # Muestras de color sin reproducir cubiertas, publicaciones, precios ni logotipos.
                Q.box(X,1.004*X,Y,Y+.188,Z,Z+.242,M.r.choice([col('74604e'),col('514d39'),col('98916c'),col('866550'),col('526560')]),'Madera')
Q.box(-1.423,1.423,-1.561,-1.281,79.994,80.078,castano,'Madera')
M.prism([(-1.318,y,w) for y,w in [(-1.445,81.541),(-2.154,81.273),(-2.154,81.218),(-1.445,81.481)]],[(1.318,y,w) for y,w in [(-1.445,81.541),(-2.154,81.273),(-2.154,81.218),(-1.445,81.481)]],col('b99552'),'Madera',Q)
muebles.append(Q.caja(0,-.092,2.833,2.871,round(z-Q.suelo(0,0),3)))
(aqui/'mobiliario_soportales.json').write_text(json.dumps(muebles,indent=2),encoding='utf-8')
terminar(s,M,camaras,{'sustituye_visual':[829,830,832],'sobre_parte':[831],'requiere':'Casco_2025.glb',
    'mobiliario':'mobiliario_soportales.json','colision':'Huella DGC, apoyos y quiosco. Conservar 0829 como límite mientras no se verifique el paso bajo arcos.',
    'lados_m':[round(f.W,3)for f in [A,B,C]],'planos_z_local_en_50_menos31':{'832':planos5,'829_y_830':planos7},
    'quiosco':'Ver Quiosco.json. El ajuste es del techo. Los paños inferiores son aproximados.',
    'limites':'Lectura provisional. Los 64,042 m² de la galería carecen de retornos de suelo. Consultar Soportales_sin_suelo_observado.json. Verificar posición y anchura de pilares, cotas de los umbrales, forma de los arcos y alturas de cornisas. Sin interiores ni rótulos.'})
