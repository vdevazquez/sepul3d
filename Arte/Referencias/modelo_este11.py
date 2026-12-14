"""Portal de tres ejes y final del frente nordeste de la Plaza de España. Hipótesis de exterior."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Dos alturas de cornisa al final de la plaza','Este11_ensayo',(119,-31,79),
    'DGC 40227, 0799–0801. PNOA LiDAR 13/09/2025. Datos geométricos de estudio. Contraste institucional en consulta privada. Ver LEEME.md.',
    (119,-31),[('Desde la acera opuesta',(109.882,-42.129),(114.817,-32.344,85.091),18.592),
    ('Remate blanco',(121.227,-43.874),(124.742,-34.293,83.496),19.873),
    ('Último frente antes del giro',(115.422,-44.782),(119.663,-33.115,84.527),17.782)])
p10=[(.107554,.415949,84.919144),(-.079734,-.496308,99.405156)]
p11=[(-.035491,-.428641,93.898441),(.044518,.435184,87.096614)]
sillar=col('e8c995');revoco=col('e7e0cc');crudo=col('d6b586')
for i in [799,800]:faldones(M,i,p10,72.162,sillar,teja)
faldones(M,801,p11,70.901,revoco,teja)
a,b,c=[contorno(i) for i in [799,800,801]]
U=Frente(M,a[2],b[2]);V=Frente(M,c[7],c[5])
# La alineación del portal 10 recorre dos partes DGC unidas. Dos balcones corridos con ménsulas y uno central alto.
U.box(.002,U.W-.003,-.092,.13,78.156,91.248,sillar)
for j in range(24):
    z=78.861+j*.513
    x=0
    while x<U.W-.021:
        y=min(U.W,x+M.r.uniform(1.054,1.724))
        if U.W-y<.373:y=U.W
        U.box(x+.004,y-.004,-.104,-.074,z,z+.499,scale(sillar,M.r.uniform(.898,1.045)))
        x=y
for j,x in enumerate([1.972,5.189,8.514]):
    U.vano(x,[1.22,1.378,1.419][j],[79.128,79.057,78.984][j],81.531,'tablones' if j==0 else 'cristal',piedra)
    if j in [1,2]:
        for k in range(3):
            X=x+(k-1)*.349
            U.box(X-.017,X+.017,-.176,-.123,79.532,81.401,metal,'Metal')
    if not j:
        for i in range(4):
            for k in range(3):
                X=x-.542+i*.272;Z=79.463+k*.638
                U.box(X,X+.221,-.165,-.131,Z,Z+.477,scale(madera,M.r.uniform(.89,1.253)),'Madera')
    for k,(h,H,w) in enumerate([(82.703,84.763,1.234),(85.803,87.857,1.229),(88.438,90.481,1.145)]):
        U.vano(x,w,h,H,'doble',piedra,False,k==2 and j!=1)
        if (j==2 or j==1 and k!=1):
            c=col('445b41')
            bajo=h+(.761 if j==1 and k==0 else .094)
            U.box(x-.559,x+.562,-.164,-.119,bajo,H,c,'Madera')
            for n in range(round((H-bajo)/.057)):
                z=bajo+n*.057
                U.box(x-.556,x+.557,-.173,-.142,z,z+.011,scale(c,.56),'Madera')
for z in [82.696,85.788]:U.balcon(.044,U.W-.045,z,1.023,True,8)
U.balcon(4.112,6.311,88.444,.696,True,1)
U.tubo(.141,78.983,91.441);U.tubo(U.W-.182,78.696,91.395)
U.alero(91.396,.353)
U.pipe([(.003,-.196,87.748),(3.119,-.274,87.513),(7.324,-.187,87.713),(U.W,-.196,87.873)],.012,metal,'Metal',5)
U.pipe([(.003,-.192,87.861),(2.116,-.172,87.619),(4.142,-.179,87.667),(9.132,-.177,87.925),(U.W,-.161,87.884)],.01,forja,'Metal',5)
U.box(.724,1.424,-.171,-.101,80.547,81.247,sombra)
U.cyl((1.076,-.182,80.904),(1.076,-.218,80.904),.272,col('763635'),'Metal',16)
U.cyl((1.076,-.219,80.904),(1.076,-.231,80.904),.211,col('344765'),'Metal',16)
U.cyl((.932,-.243,81.052),(1.219,-.243,80.762),.026,col('843730'),'Metal',6)
# Esquina oriental de revoco claro. Dos puertas bajas, dos vanos estrechos, dos balconeras y dos respiraderos.
V.box(.004,V.W-.008,-.094,.019,77.073,88.984,revoco)
for j in range(13):
    x=V.W*j/13
    V.box(x+.004,x+V.W/13-.005,-.119,-.071,77.011,79.037-.054*j,scale(crudo,M.r.uniform(.754,1.155)))
for x,h,w in [(1.409,78.688,1.397),(5.329,78.384,1.321)]:
    V.vano(x,w,h,81.029,'tablones',piedra)
    for k in range(4):
        for j in range(3):
            X=x-w*.431+w*.216*k;Z=h+.329+.565*j
            V.box(X,X+w*.178,-.172,-.141,Z,Z+.398,scale(madera,M.r.uniform(.714,1.369)),'Madera')
    if x>3:
        V.box(x-.851,x+.854,-.482,-.151,78.091,78.383,tono)
        V.box(x-.867,x+.866,-.673,-.109,77.981,78.218,dintel)
        V.box(x-.854,x+.851,-.215,-.089,h-.006,81.183,piedra)
        V.box(x-.621,x+.617,-.233,-.146,h+.016,80.955,scale(madera,.697),'Madera')
        for k in range(4):
            for j in range(3):
                X=x-.529+.273*k;Z=h+.329+.565*j
                V.box(X,X+.221,-.248,-.17,Z,Z+.415,scale(madera,M.r.uniform(.767,1.173)),'Madera')
for z in [82.739,85.074]:V.vano(1.309,.602,z,z+.929,'cristal',piedra)
for z in [82.188,85.193]:
    V.vano(5.422,1.331,z,z+2.139,'doble',piedra)
    for j in range(13):
        Z=z+.049+.059*j
        V.box(4.778,6.055,-.169,-.129,Z,Z+.048,col('827d70'),'Madera')
V.balcon(3.622,7.326,82.181,.833,False,5)
V.balcon(4.641,6.227,85.172,.488,False,0)
V.box(4.345,6.543,-.318,-.088,84.489,84.642,tono)
V.box(4.172,6.711,-.387,-.093,84.618,84.704,dintel)
for x in [1.328,5.39]:V.vano(x,.408,88.154,88.579,'ventilacion',crudo)
V.alero(89.074,.271)
V.tubo(V.W-.128,77.891,89.087)
for j in range(31):
    X=.129+j*.286
    V.cyl((X-.063,-.149,88.924),(X+.063,-.149,88.924),.099,crudo,'Piedra',7)
for z in [84.384,84.473,84.569]:
    V.pipe([(.012,-.187,z+.452),(1.522,-.193,z+.247),(4.309,-.181,z+.422),(6.828,-.203,z+.489),(V.W-.069,-.177,z+.443)],.016,forja,'Metal',5)
for x,w in [(2.718,.393),(3.264,.455)]:
    V.box(x-w*.5,x+w*.5,-.153,-.086,80.017,80.514,scale(revoco,.787))
terminar(s,M,camaras,{'sustituye_visual':[799,800,801],'sobre_parte':[],
    'colision':'Huella DGC. Peldaños de acceso particular, sin entrada al interior.',
    'lados_m':[round(f.W,3)for f in [U,V]],'planos_z_local_en_50_menos31':{'799_y_800':p10,'801':p11},
    'limites':'Alzado provisional sin identificación comercial. Comprobar el quiebro entre 10 y 11, umbrales, vuelo, cableado y caída al extremo oriental de la plaza.'})
