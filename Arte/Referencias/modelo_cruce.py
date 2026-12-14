"""Cruce ante el Museo. Mallas propias sobre 0566 y 0570. No altera el arco ni el jardín."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from taller_plaza import *
s,M,camaras=preparar('Cruce ante el Museo','Cruce_ensayo',(-27,100,81),
    'DGC 40227 de 21/08/2026 y LiDAR PNOA de 13/09/2025. Geometría provisional de las fachadas públicas. '
    'Comprobación de vanos en consulta institucional del 14/12/2026. Documentación en LEEME.md.',
    (-27,101),[('Fondo desde el término de la ruta blanca',(-12.91,89.27),(-29.82,88.39,87.629),41.0),
    ('Esquina desde el eje de Santos',(-17.39,96.14),(-25.08,103.62,85.431),20.31),
    ('Desde el frente del Museo',(-16.79,102.91),(-26.27,108.34,84.668),20.42)])
cubiertas=read(aqui/'Techo_cruce.json')
marga=col('beb39d');arenisca=col('b99e73');clara=col('d2c19f')
caliza=col('beb298');junta=col('bcb3a0');revoque=col('e8e2d2');buho=col('544638')
M.envelope(cubiertas['566'],79.211,junta,col('865f4a'))
M.envelope(cubiertas['570'],82.271,revoque,col('90624a'))
def frente(i,j):
    a=contorno(i);return Frente(M,a[j+1],a[j])
# La posición de cada piedra y el relieve del mortero son recursos de material,
# no lecturas de unidades reales de cantería.
def guijarros(F,h,H,az,lista):
    r=M.r;z=h
    while z<H-.105:
        alto=r.uniform(.254,.437)
        x=r.uniform(.018,.19)
        while x<F.W-.268:
            w=min(F.W-x-.024,r.uniform(.304,.725))
            if w<=.146:break
            b=x+w
            if any(x<v and b>u and z+alto>y and z<Y for u,v,y,Y in lista):
                x=b+.031;continue
            # Mampuestos de contorno desigual con la altura de junta limitada por la hilada.
            pol=[(x+.016,z+alto*r.uniform(.09,.58)),(x+w*r.uniform(.19,.62),z+.009),
                (b-.022,z+alto*r.uniform(.076,.398)),(x+w*r.uniform(.66,.96),z+alto-.018),
                (x+w*r.uniform(.037,.456),z+alto*r.uniform(.644,.94))]
            if r.random()<.30:
                pol.insert(3,(b-.009,z+alto*r.uniform(.49,.72)))
            color=r.choice(az);M.plate(pol,-r.uniform(.031,.044),-.009,scale(color,r.uniform(.824,1.072)),'Piedra',F)
            x=b+r.uniform(.004,.056)
        z+=alto
def remate(F,z,Z,v=.359):
    # Alero en pendiente, con los cabios que sí se leen hacia la calle.
    def cota(x):return z+(Z-z)*x/F.W
    for h,H,fondo,tinte,mat in [(-.185,-.053,v-.041,buho,'Madera'),(-.053,.068,v+.014,teja,'Teja')]:
        M.plate([(0,z+h),(F.W,Z+h),(F.W,Z+H),(0,z+H)],-fondo,.138,tinte,mat,F)
    for k in range(round(F.W/.746)):
        x=(k+.5)*F.W/round(F.W/.746)
        F.box(x-.078,x+.078,-v-.083,.007,cota(x)-.299,cota(x)-.111,viga,'Madera')
def bloques(F,x0,x1,h,H,colores):
    n=round((H-h)/.399);paso=(H-h)/n
    for j in range(n):
        X=x1 if j%2==0 else x1-.118
        F.box(x0,X,-.081,-.009,h+j*paso,h+(j+1)*paso-.009,M.r.choice(colores))
def balcon_forja(F,x,h,w,v,anclas):
    a=x-w/2;b=x+w/2
    F.box(a,b,-v-.014,-.033,h-.097,h,forja,'Metal')
    for i in range(anclas):
        X=a+.09+(w-.18)*i/(anclas-1)
        F.pipe([(X,-.158,h-.405),(X,-.218,h-.397),(X,-v+.187,h-.148),(X,-v+.028,h-.082)],.026,metal,'Metal',5)
        F.cyl((X,-.133,h-.412),(X,-.212,h-.412),.056,metal,'Metal',6)
    F.reja(a+.017,b-.017,-v,h,.977,False)
    for xx in [a+.011,b-.011]:
        for zz in [h+.041,h+.978]:F.box(xx-.021,xx+.021,-v,-.104,zz-.019,zz+.019,metal,'Metal')
        for k in range(1,4):
            y=-v+(.993*v-.085)*k/4
            F.cyl((xx,y,h+.013),(xx,y,h+.975),.017,metal,'Metal',5)
def marco(F,x,h,H,w):
    for k,t in enumerate([arenisca,clara,caliza]):
        v=w/2+.24+.056*k
        F.box(x-v,x+v,-.191-.036*k,-.045,H+.113*k,H+.092+.113*k,t)
    for signo in [-1,1]:
        X=x+signo*(w/2+.068)
        F.box(X-.135,X+.135,-.084,-.014,h-.149,H+.047,clara)
def mirador(F,x,ancho):
    F.vano(x,ancho,84.294,86.636,'doble',arenisca)
    marco(F,x,84.286,86.629,ancho)
    balcon_forja(F,x,84.28,1.623,.53,2)
def control(F,i,k,txt):
    return {'tramo':f'F{i:04d}-00-{k:03d}','ancho_m':round(F.W,3),'alcance':txt}
# Dos paños quebrados hacia la calle de los Santos Justo y Pastor.
U=frente(566,2);V=frente(566,3);T=frente(566,4)
piedras=[caliza,caliza,marga,clara,col('b9b1a3'),col('a89b81'),col('b5ada4')]
for F in [U,V,T]:F.box(.004,F.W-.004,-.027,.007,80.14,89.642,junta)
guijarros(U,80.553,89.445,piedras,[(3.195,7.559,80.44,89.319),(11.869,13.511,81.408,89.44)])
guijarros(V,80.583,89.51,piedras,[(.003,.486,80.391,89.793),(5.295,7.24,84.138,87.075)])
guijarros(T,80.712,89.272,piedras,[(T.W-.555,T.W,80.74,89.687)])
bloques(V,-.015,.544,80.568,89.655,[arenisca,marga,clara])
bloques(T,T.W-.488,T.W+.036,80.57,89.554,[marga,piedra,arenisca])
remate(U,89.881,90.056);remate(V,89.739,89.889);remate(T,89.84,89.77)
# El vano de retorno es parcial. El ancho se marca como pendiente de levantamiento.
T.vano(T.W-1.339,.924,84.423,86.632,'doble',arenisca,False,True)
xv=6.364;xu=12.712
mirador(V,xv,1.073);mirador(U,xu,1.074)
V.vano(6.441,.67,88.127,89.136,0,marga)
# Eje de la portada anclado en el grupo de retornos de la cornisa a z 87,73–87,82.
c=5.393
U.vano(c,1.417,80.619,83.044,'tablones',marga)
for j in range(2):
    X=c+(-1 if j==0 else 1)*.924
    for k in range(5):U.box(X-.169,X+.171,-.144,-.016,80.54+.497*k,81.029+.497*k,M.r.choice([marga,arenisca,caliza]))
    U.box(X-.274,X+.272,-.185,-.032,82.874,83.116,arenisca)
for k in range(9):
    x=c-1.353+k*.301
    U.box(x,x+.292,-.161,-.029,83.092,83.678,M.r.choice([marga,clara,arenisca]))
U.box(c-1.597,c+1.609,-.219,-.021,83.673,83.814,arenisca)
U.box(c-1.686,c+1.686,-.282,-.065,83.809,83.914,marga)
U.box(c-1.668,c+1.661,-.119,-.048,83.903,87.527,clara)
for X in [c-1.763,c+1.763]:U.box(X-.114,X+.114,-.216,-.025,85.206,87.673,marga)
# Los dos relieves laterales y el del tímpano se marcan sin reproducir blasones ilegibles.
for X in [c-1.162,c+1.162]:
    M.plate([(X-.34,87.101),(X+.34,87.101),(X+.29,86.172),(X,85.978),(X-.29,86.172)],-.169,-.096,caliza,'Piedra',U)
    for S in [-1,1]:
        x=X+S*.32
        U.pipe([(x,-.179,86.048),(x+S*.092,-.179,86.261),(x,-.179,86.781),(x+S*.071,-.175,86.982)],.042,marga,'Piedra',6)
U.vano(c,.998,84.194,86.396,'doble',arenisca)
balcon_forja(U,c,84.185,1.659,.723,4)
for h,H,w,d,tint in [(87.458,87.577,1.978,.214,marga),(87.573,87.679,2.067,.277,arenisca),(87.677,87.771,2.134,.361,caliza)]:
    U.box(c-w,c+w,-d,-.063,h,H,tint)
M.plate([(c-1.571,87.735),(c+1.571,87.735),(c,89.373)],-.164,-.043,clara,'Piedra',U)
for signo in [-1,1]:
    def pico(w,h):
        return [(c+signo*(1.598+w),87.719),(c+signo*1.479,87.719),(c,89.252),(c,89.419+h)]
    M.plate(pico(0,.0),-.189,-.093,marga,'Piedra',U)
    M.plate([(c+signo*1.806,87.756),(c+signo*1.626,87.756),(c,89.342),(c,89.535)],-.252,-.104,arenisca,'Piedra',U)
U.box(c-.115,c+.118,-.209,-.122,88.079,88.274,marga)
U.vano(xu,.867,81.685,83.142,'cristal',caliza)
U.reja(xu-.426,xu+.429,-.208,81.672,1.479,False)
for x in [c-2.283,c+2.202,10.433,14.831]:
    U.vano(x,.624,88.149,89.141,0,marga)
# Caballeros Pardos, lado ascendente. Dos ventanas enrejadas, acceso inferior y vuelo de madera.
E=frente(570,4)
E.box(.005,E.W-.006,-.043,.056,82.487,86.326,caliza)
guijarros(E,83.458,86.222,piedras,[(1.134,2.65,84.612,86.188),(3.477,4.975,84.408,86.159),(5.791,7.099,83.041,86.176)])
E.box(.003,E.W-.004,-.328,.027,86.283,91.624,revoque)
E.box(.007,E.W-.007,-.351,.004,86.139,86.362,buho,'Madera')
for j in range(16):
    x=.267+j*(E.W-.566)/15
    E.box(x-.087,x+.086,-.325,.009,86.038,86.228,viga,'Madera')
c1,c2,c3=1.932,4.252,6.508
for x,b in [(c1,84.797),(c2,84.611)]:
    E.vano(x,.866,b,85.914,'cristal',marga)
    E.reja(x-.431,x+.43,-.221,b-.025,85.926-b,False)
b=E.suelo(c3,-.24)
E.vano(c3,.983,b-.021,85.892,'tablones',marga)
E.box(c3+.647,c3+.898,-.111,-.024,b+.905,b+1.348,metal,'Metal')
V2=Frente(M,E.a-E.n*.293,E.a+E.t*E.W-E.n*.293)
for x in (c1,c2):
    V2.vano(x,.899,86.433,88.707,'doble',revoque,False,True)
for x,b,t in [(c3,87.306,88.442),(c1,89.809,90.986),(c3,89.858,90.958)]:
    V2.vano(x,.821,b,t,'cristal',revoque)
    V2.reja(x-.422,x+.422,-.208,b,.513,False)
remate(V2,91.644,91.836,.303)
V2.pipe([(0,-.372,91.676),(V2.W,-.372,91.871),(V2.W+.048,-.13,91.736)],.049,pizarra,'Metal',7)
tramos=[control(U,566,2,'Portada y reja, balcón sobre portada y otra balconera. Cuatro aperturas superiores estimadas.'),
    control(V,566,3,'Balconera, hueco bajo cubierta y esquina de sillar.'),
    control(T,566,4,'Retorno del sillar y parte de un hueco alto. Resto por comprobar.'),
    control(E,570,4,'Dos rejas y puerta. En vuelo de madera, dos balconeras al ras y ventana. Dos ventanas superiores.')]
terminar(s,M,camaras,{'sustituye_visual':[566,570],'sobre_parte':[],'sector':'Cruce ante el Museo',
    'tramos':tramos,'cubiertas':'Techo_cruce.json. Conservar patio interior en 0566.',
    'eje_portada_ensayo':[round(x,4)for x in U((c,0,80.646))[:2]],
    'colision':'Huella DGC. Sin acceso al interior ni obstáculos exentos nuevos. El murete y las bolas pertenecen al ensayo del Museo.',
    'limites':'Lectura exterior por contraste de abril de 2015. Confirmar distancias a esquina y puerta, perfil del frontón, escudos, vuelos, huecos y materiales. La cubierta de 0566 contiene retornos rotulados como suelo. Comprobar interferencias en trasera. Caras ocultas sin detalle.'})
