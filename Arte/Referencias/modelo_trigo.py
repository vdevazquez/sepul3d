"""Casa Consistorial de Sepúlveda. Parte_0551. Faldones según LiDAR, ortofotos y contrastes de 2025 y 2026.
Escala en m. X de izq. a der. del alzado, Y hacia el interior. Sin texturas externas."""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *
s,c,l=setup('Plaza del Trigo · Casa Consistorial · alzado de ensayo')
s.render.resolution_x=1440;s.render.resolution_y=905
M=Model('Trigo_ensayo',(34.7,-45.3,77.2),'Parte_0551, DGC 40227. Vuelo LiDAR 13/09/2025. Interpretación de Casa consistorial de Sepúlveda, Rastrojo, 11/10/2025, Wikimedia Commons, CC BY-SA 4.0. Ver Fotografias.csv y LEEME.md. Estudio sujeto a medición.')
p=list(map(Vector,parts[551][1][0]))
A=p[2];W=(p[1]-A).length;t=(p[1]-A).normalized();n=Vector((-t.y,t.x))
q=[Vector(((v-A).dot(t),(v-A).dot(n))) for v in p]
def marco(v):
    x,y,z=v
    return Vector((*(A+x*t+y*n),77.2+z))
M.map=marco
g=read(aqui.parent/'Nube'/'suelo2025.json')
def piso(x,y):
    X,Y=marco((x,y,0)).xy
    i,j=(152.5-Y)*2,(152.5+X)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    # Apoyos conservados con diagonal NO–SE. Ver la prueba de sensibilidad en Trigo7/Apoyos_551.json.
    if u>v:return (1-u)*g[a][b]+(u-v)*g[a+1][b]+v*g[a+1][b+1]-77.2
    return (1-v)*g[a][b]+(v-u)*g[a][b+1]+u*g[a+1][b+1]-77.2
r=M.r
def varias(c,a=.92,b=1.09):return scale(c,r.uniform(a,b))
crudo=col('e8d8bc');cal=col('eadac3');mortero=col('ad9986');piedra=col('d7b998')
zocalo=col('c5a587');dintel=col('d2b798');filete=col('e6ceb1');sombra=col('a78b77')
teja=col('975f45');pizarra=col('5e6062');metal=col('343439');hierro=col('201e1c')
puerta=col('4b342b');pino=col('805e42');vidrio=col('7891a4')
# Planos sobre ejes locales de fachada. Reproducción del cálculo y acotaciones en control_trigo.py.
def F(x,y):return -.0004*x+.5142*y+84.9156-77.2
def B(x,y):return -.03134*x-.51193*y+90.4535-77.2
def corte(P,f):
    Q=[]
    for a,b in zip(P,P[1:]+P[:1]):
        u,v=f(*a),f(*b)
        if u>0:Q.append(a)
        if (u>0)!=(v>0):Q.append(a+(b-a)*(u/(u-v)))
    return [v for i,v in enumerate(Q) if (v-Q[i-1]).length>1e-4]
def bloque(P,b,h,c,tag='Piedra'):
    M.prism([(*v,b(*v)) for v in P],[(*v,h(*v)) for v in P],c,tag)
def dividir(P,fn):
    otra=B if fn==F else F
    return corte(P,lambda x,y:otra(x,y)-fn(x,y))
# Se recorta el contorno DGC para alojar los huecos físicos. Testero y trasera sin huecos inferidos.
for fn in [F,B]:
    Q=dividir(q,fn)
    bloque(corte(Q,lambda x,y:y-.35),lambda x,y:-10.32,lambda x,y:fn(x,y)-.12,crudo)
    bloque(Q,lambda x,y:fn(x,y)-.14,fn,teja,'Teja')
bloque(corte(corte(q,lambda x,y:.35-y),lambda x,y:x-W),lambda x,y:-10.32,lambda x,y:F(x,y)-.11,cal)
bloque([Vector(v) for v in [(0,0),(0,.35),(W,.35),(W,0)]],lambda x,y:7.13,lambda x,y:F(x,y)-.11,cal)
bloque([Vector(v) for v in [(0,0),(0,-.235),(W,-.235),(W,0)]],lambda x,y:F(x,y)-.12,F,teja,'Teja')
# Canales marcados y cumbrera oblicua registradas respecto al alzado. Piezas estilizadas sin cotejar.
for k in range(75):
    x=(k+.5)*W/75
    yr=(B(x,0)-F(x,0))/(.5142+.51193)
    yb=q[4].y+(x-q[4].x)*(q[5].y-q[4].y)/(q[5].x-q[4].x)
    for fn,y0,y1 in [(F,-.238,yr),(B,yb,yr)]:
        M.cyl((x,y0,fn(x,y0)-.02),(x,y1,fn(x,y1)-.02),.055,varias(teja,.78,1.31),'Teja',6)
def arista(x):
    y=(B(x,0)-F(x,0))/(.5142+.51193)
    return (x,y,F(x,y)-.025)
M.cyl(arista(.04),arista(15.10),.12,col('935d42'),'Teja',10)
# Bases de luz y coordenadas medidas en la foto, tabla Trigo.csv.
ejes=[1.945,4.534,7.358,10.158,12.713]
C=ejes[2]
anchos=[[1.095,1.088,1.678,1.106,1.182],[1.132,1.109,1.402,1.104,1.124]]
def perfil(x0,x1,y,z0,z1,a,b,c,tag='Piedra',umbral=True):
    M.box(x0-a,x0,y-b,y,z0,z1,c,tag)
    M.box(x1,x1+a,y-b,y,z0,z1,c,tag)
    M.box(x0-a,x1+a,y-b,y,z1,z1+a,c,tag)
    if umbral:M.box(x0-a,x1+a,y-b,y,z0-a,z0,c,tag)
for j in range(2):
    previo=0
    z0,z1,z2=(-10.32,2.77,3.713) if not j else (3.713,6.374,7.13)
    for i,x in enumerate(ejes):
        w=anchos[j][i];a=x-.5*w;b=x+.5*w
        h=3.713 if j else .097 if i==2 else .754
        M.box(previo,a,0,.35,z0,z2,cal)
        if not j:M.box(a,b,0,.35,z0,h,cal)
        M.box(a,b,0,.35,z1,z2,cal)
        previo=b
        # Molduras escalonadas de caliza con retorno interior.
        M.box(a-.033,a+.009,-.016,.226,h,z1,piedra)
        M.box(b-.009,b+.033,-.016,.226,h,z1,piedra)
        M.box(a,b,-.016,.226,z1-.018,z1+.04,piedra)
        M.box(a,b,-.025,.226,h-.05,h+.017,piedra)
        perfil(a,b,.006,h,z1,.265,.042,piedra,umbral=False)
        perfil(a-.117,b+.117,-.027,h,z1+.117,.029,.022,filete,umbral=False)
        perfil(a-.211,b+.211,-.034,h,z1+.211,.036,.034,dintel,umbral=False)
        perfil(a-.247,b+.247,-.015,h,z1+.247,.025,.025,sombra,umbral=False)
        if not j and i==2:continue
        # Vidrio con reflejos y contraventanas según la orientación de la foto.
        M.box(a,b,.231,.30,h,z1,puerta,'Madera')
        M.box(a+.009,b-.009,.20,.24,h+.01,z1-.01,pino,'Madera')
        for side in (-1,1):
            xm=x+side*w*.237;u=xm-.5*(w*.44-.068);v=xm+.5*(w*.44-.068)
            zt=z1-.133;zh=h+.70 if j else h+.11;paso=(zt-zh)/3
            cristal=(col('827155') if i<2 else vidrio if i==2 else col('b6baa9')) if j else col('49463a')
            for k in range(3):
                M.box(u,v,.173,.206,zh+k*paso+.018,zh+(k+1)*paso-.013,varias(cristal,.82,1.17),'Cristal')
            if j:
                M.box(u,v,.166,.208,h+.115,h+.56,varias(pino),'Madera')
                perfil(u,v,.194,h+.115,h+.56,.021,.047,puerta,'Madera')
            M.box(xm-.015,xm+.015,.126,.177,h+.562,h+.66,hierro,'Metal')
        M.box(x-.034,x+.034,.142,.206,h+.02,z1-.017,puerta,'Madera')
        if not j:
            # Siete hierros y dos travesaños por ventana. Se cuentan en el original de 2025.
            for k in range(1,8):
                a0=a+w*k/8
                M.cyl((a0,.020,h),(a0,.020,z1),.0123,metal,'Metal',6)
                for fr in (.302,.701):
                    z=h+(z1-h)*fr
                    M.box(a0-.015,a0+.015,-.018,.032,z-.017,z+.017,metal,'Metal')
            for fr in (.302,.701):
                z=h+(z1-h)*fr
                M.box(a,b,-.012,.025,z-.012,z+.012,metal,'Metal')
    M.box(previo,W,0,.35,z0,z2,cal)
# Hiladas de zócalo de granito y juntas abiertas, sin duplicar la pendiente.
for a,b in [(0,C-.862),(C+.862,W)]:
    M.box(a,b,-.030,.015,-.56,.74,mortero)
    for k,(h,H) in enumerate([(-.56,.098),(.109,.751)]):
        x=a
        while x<b-.01:
            u=min(b,x+r.uniform(.72,1.27))
            if b-u<.45:u=b
            M.box(x+.006,u-.006,-.047,-.021,h,H,varias(zocalo,.85,1.11))
            x=u
for a,b in [(0,.143),(W-.177,W)]:
    for k in range(8):M.box(a,b,-.045,.012,.774+k*.784,1.161+k*.784,varias(piedra))
for z,w,u,c0 in [(3.38,.053,.08,piedra),(3.433,.103,.057,dintel),(3.536,.032,.082,filete),(3.568,.072,.097,piedra),(3.640,.073,.105,filete),(7.13,.061,.084,dintel),(7.191,.094,.133,piedra),(7.285,.092,.218,dintel),(7.377,.075,.262,piedra),(7.452,.057,.277,dintel)]:
    M.box(-.008,W+.008,-u,.025,z,z+w,c0)
# Puerta de dos hojas, ocho cuarterones pequeños y dos mayores. Placa sin nombres.
M.box(C-.837,C+.837,.17,.31,.095,2.77,col('2a211e'),'Madera')
for d in (-1,1):
    x=C+d*.414
    M.box(x-.398,x+.398,.131,.201,.105,2.75,puerta,'Madera')
    for h,H,w0,dx in [(.345,.99,.328,0),(1.112,1.304,.328,0),(1.421,2.31,.139,-.18),(1.421,2.31,.139,.18),(2.441,2.659,.325,0)]:
        u=x+dx-w0;v=x+dx+w0
        M.box(u,v,.105,.162,h,H,varias(puerta,.79,.97),'Madera')
        perfil(u,v,.140,h,H,.022,.066,col('342622'),'Madera')
        perfil(u+.014,v-.014,.113,h+.014,H-.014,.014,.026,col('593e2c'),'Madera')
M.box(C+.072,C+.20,.044,.162,1.02,1.064,metal,'Metal')
M.box(C-1.11,C+1.11,-.086,-.012,3.083,3.341,piedra)
# Letras lineales de la denominación institucional visible. Sin fuente externa.
trazos={
    'A':[[(0,0),(.5,1),(1,0)],[(.23,.46),(.77,.46)]],
    'C':[[(.96,.81),(.78,.97),(.42,1),(.14,.84),(.03,.54),(.09,.26),(.30,.056),(.71,0),(.94,.16)]],
    'I':[[(.5,0),(.5,1)]], 'L':[[(.08,1),(.08,0),(.9,0)]],
    'N':[[(.08,0),(.08,1),(.93,0),(.93,1)]],
    'O':[[(.5,1),(.19,.89),(.03,.57),(.09,.26),(.28,.047),(.64,.014),(.88,.16),(.97,.54),(.83,.859),(.5,1)]],
    'R':[[(.08,0),(.08,1),(.64,1),(.81,.939),(.94,.778),(.89,.625),(.716,.506),(.08,.506)],[(.4,.51),(.98,0)]],
    'S':[[(.92,.8),(.74,.956),(.43,1),(.13,.852),(.089,.723),(.20,.586),(.81,.417),(.956,.287),(.843,.105),(.649,0),(.223,.050),(.07,.17)]],
    'T':[[(.03,1),(.97,1)],[(.5,1),(.5,0)]],' ':[]}
leyenda='CASA CONSISTORIAL'
for i,letra in enumerate(leyenda):
    for trazo in trazos[letra]:
        M.pipe([(C-1.024+.121*i+.105*u,-.088,3.126+.165*v) for u,v in trazo],.0042,col('755f4e'),'Piedra',5)
# Número institucional de la casa, con doble cerco cerámico y cifra azul marino.
M.box(C-.083,C+.083,-.077,-.047,2.827,2.993,col('936248'))
M.box(C-.076,C+.076,-.084,-.076,2.834,2.986,col('f2e0cc'))
M.box(C-.069,C+.069,-.089,-.082,2.841,2.979,col('9f7a68'))
M.box(C-.064,C+.064,-.096,-.087,2.846,2.974,col('fff5e0'))
M.plate([(C+x,2.91+z) for x,z in [(-.019,-.041),(.019,-.041),(.019,-.032),(.010,-.031),(.009,.041),(-.003,.041),(-.023,.022),(-.018,.015),(-.010,.018),(-.010,-.031),(-.019,-.032)]],-.102,-.095,col('101340'))
M.box(C-.866,C+.866,-.179,.197,-.167,.098,varias(zocalo))
# Barandillas de forja en cinco ejes, incluidos retornos del balcón principal.
def reja(x,w,y,h,b,n):
    M.box(x-w*.5-.02,x+w*.5+.02,y-.021,y+.021,b+h-.017,b+h+.017,hierro,'Metal')
    for z in [b+.04,b+.211]:M.box(x-w*.5,x+w*.5,y-.018,y+.018,z-.012,z+.012,hierro,'Metal')
    for k in range(n):
        X=x+w*(k/(n-1)-.5)
        M.cyl((X,y,b+.208),(X,y,b+h),.0103,hierro,'Metal',6)
        for z,rad in [(.488,.039),(.55,.024),(.63,.021)]:
            M.cyl((X,y,b+z),(X,y,b+z+.048),rad,hierro,'Metal',5,.011)
        if k+1<n:
            u=w/(n-1)
            M.pipe([(X+.14*u,y,b+.205),(X+.7*u,y,b+.15),(X+.76*u,y,b+.096),(X+.48*u,y,b+.049)],.009,hierro,'Metal',5)
for i,x in enumerate(ejes):
    if i!=2:reja(x,anchos[1][i]-.045,-.027,.968,3.718,9)
# Frente central. Los nueve ecos bajos del vuelo no fijan por separado la cara acabada.
# Se adopta Z 80,930 m al labio. Alero, huecos, cornisa corrida y volumen principal permanecen.
ci=5.978;cd=8.802;centro=(ci+cd)*.5;b=3.73;tope=4.738
anchof=cd-ci
def forja(x0,x1,y,B,H,n):
    M.box(x0-.018,x1+.018,y-.013,y+.013,H-.011,H+.011,hierro,'Metal')
    for z in [B+.042,B+.252]:M.box(x0-.018,x1+.018,y-.012,y+.012,z-.010,z+.010,hierro,'Metal')
    for j in range(n):
        X=x0+(x1-x0)*j/(n-1)
        M.cyl((X,y,B+.242),(X,y,H),.0085,hierro,'Metal',6)
        for z,rad in [(.401,.016),(.553,.028),(.611,.021),(.765,.015)]:
            M.cyl((X,y,B+z),(X,y,B+z+.027),rad,hierro,'Metal',5,.010)
        if j==n-1:continue
        u=(x1-x0)/(n-1)
        # Volutas enfrentadas entre el zócalo y la varilla superior.
        for lado in (-1,1):
            M.pipe([(X+u*(.5+lado*a),y,B+v)for a,v in [(0,.048),(.39,.073),(.43,.11),(.10,.203),(.14,.237),(.34,.227),(.304,.207)]],.0045,hierro,'Metal',5)
forja(ci,cd,-.757,b,tope,22)
for d in (-1,1):
    u=6.17 if d<0 else 8.55
    M.cyl((u,-.523,3.728),(u,-.523,3.969),.107,col('a15d3f'),'Teja',11,.134)
    M.cyl((u,-.523,3.965),(u,-.523,4.012),.148,col('a86043'),'Teja',11)
    M.cyl((u,-.523,4.010),(u,-.523,4.014),.131,col('473326'),'Teja',11)
    for k in range(7):
        a=k*2.39
        M.pipe([(u,-.523,4.011),(u+.06*cos(a),-.52+.069*sin(a),4.082),(u+.12*cos(a),-.523+.135*sin(a),4.108+.073*(k%3))],.005,col('674637'),'Madera',5)
    x=ci if d<0 else cd
    for j in range(6):M.cyl((x,-.757+.142*j,b),(x,-.757+.142*j,tope),.014,hierro,'Metal',6)
    for h in [b+.042,b+.252,tope]:M.box(x-.015,x+.015,-.771,.032,h-.011,h+.011,hierro,'Metal')
    x=C+1.295*d
    for i in range(12):
        h=2.558+.064*i
        M.box(x-.113,x+.113,-.16-(i/11)**3*.48,.027,h,h+.064,varias(dintel))
    for k in (-1,0,1):
        M.box(x+.059*k-.013,x+.059*k+.013,-.179,.011,2.667,3.218,filete)
    M.cyl((x,-.161,2.63),(x,-.199,2.63),.081,dintel,'Piedra',9,.04)
for h,H,w,y,k in [(3.324,3.416,1.416,-.755,zocalo),(3.416,3.45,1.461,-.805,piedra),(3.45,3.523,1.433,-.786,dintel),(3.523,3.557,1.485,-.831,filete),(3.557,3.617,1.464,-.815,zocalo),(3.617,3.730,1.487,-.84,dintel)]:
    M.box(C-w,C+w,y,.021,h,H,k)
M.box(C-.0035,C+.0035,-.844,-.838,3.616,3.73,sombra)
# Pareja observada de cartelas de piedra coronadas. El reverso oculto se deja como masa.
for d in (-1,1):
    x=C+d*1.472
    M.box(x-.419,x+.419,-.054,.011,5.015,6.022,dintel)
    for sc,y,k in [(1,-.114,sombra),(.931,-.141,filete),(.822,-.151,piedra)]:
        M.plate([(x+i*sc,5.578+z*sc) for i,z in [(-.267,.221),(.267,.221),(.267,-.111),(.216,-.222),(.140,-.292),(0,-.331),(-.140,-.292),(-.216,-.222),(-.267,-.111)]],y,-.042,k)
    M.box(x-.214,x+.214,-.174,-.108,5.551,5.569,filete)
    M.box(x-.009,x+.009,-.174,-.114,5.32,5.762,filete)
    for lado in (-1,1):
        X=x+.33*lado
        M.pipe([(X-.049*lado,-.127,5.903),(X+.035*lado,-.106,5.95),(X+.042*lado,-.103,5.826),(X-.025*lado,-.107,5.743),(X-.037*lado,-.123,5.479),(X+.017*lado,-.109,5.371),(X-.033*lado,-.138,5.246),(X-.145*lado,-.145,5.176),(X-.271*lado,-.13,5.118)],.043,piedra,'Piedra',6)
        for z,xx in [(5.812,X-.033*lado),(5.482,X),(5.349,X),(5.091,x+.068*lado)]:
            M.cyl((xx,-.095,z),(xx,-.175,z),.053,filete,'Piedra',8,.025)
            M.cyl((xx,-.174,z),(xx,-.180,z),.015,sombra,'Piedra',6)
        M.box(X-.055*lado-.013,X-.055*lado+.013,-.178,-.118,5.46,5.80,dintel)
    # Torres alternadas con relieve zoomorfo resumido, sin calcar ornamentos ni completar leyendas.
    for a,h in [(-.109,5.597),(.089,5.397)]:
        X=x+a
        M.box(X-.066,X+.066,-.184,-.14,h,h+.078,filete)
        for i in [-1,0,1]:
            M.box(X+i*.044-.016,X+i*.044+.016,-.191,-.151,h+.074,h+.106+(.02 if i==0 else .0),filete)
        M.box(X-.014,X+.014,-.195,-.18,h,h+.045,col('89705a'))
        M.cyl((X,-.185,h+.045),(X,-.195,h+.045),.014,col('89705a'),'Piedra',7)
    for a,h in [(-.093,5.457),(.113,5.658)]:
        X=x+a
        M.plate([(X+i,h+z)for i,z in [(-.061,.043),(-.020,.067),(.004,.045),(-.001,.018),(.041,-.015),(.04,-.045),(.073,-.055),(.052,-.066),(.007,-.048),(-.023,-.067),(-.052,-.059),(-.015,-.033),(-.025,.001),(-.075,.026),(-.064,.037),(-.026,.028)]],-.191,-.142,filete)
        M.pipe([(X+.02,-.181,h-.012),(X+.056,-.18,h+.01),(X+.065,-.18,h+.059),(X+.049,-.18,h+.042)],.009,filete,'Piedra',5)
    M.cyl((x,-.096,5.806),(x,-.096,5.88),.119,piedra,'Piedra',8,.174)
    for i in range(-2,3):
        X=x+.071*i
        M.cyl((X,-.137,5.867),(X,-.137,5.944+.023*(i%2)),.031,filete,'Piedra',7,.013)
        M.cyl((X,-.12,5.961+.019*(i%2)),(X,-.158,5.961+.019*(i%2)),.024,piedra,'Piedra',6)
# Tres paños estáticos. Los extremos del asta se contrastaron en el original a 4000 px.
for i,(u0,u1,h,k) in enumerate([(ci,6.015,6.475,col('f4eeeb')),(7.365,6.975,6.717,col('f2bd19')),(cd,8.692,6.60,col('8e1e36'))]):
    M.cyl((u0,-.749,b+.068),(u1,-.959,h),.017,col('969795'),'Metal',7)
    M.cyl((u1,-.959,h-.037),(u1,-.959,h+.004),.021,col('9e9d8e'),'Metal',7,.014)
    M.pipe([(u1,-.959,h-.027),(u1+.022,-.963,h-.068),(u1+.007,-.949,h-.098)],.0046,col('eceae0'),'Tela',5)
    def pano(u,v):
        # La rama central se abre con más vuelo debajo del extremo fijo.
        a=[.214,.532,.179][i]
        anchura=a*(.068+1.082*v**.72)
        uu=u1+(u0-u1)*v*.53+u*anchura+.017*sin(2.4*pi*v+u*1.87)
        if i==1:uu-=.113*sin(pi*v)
        return (uu,-.972+.064*v+.049*(1+v)*sin(5.1*u+v*5.7+i),
            h-.069-(1-v)*abs(u)*.024-v*([1.981,2.253,2.033][i]+.116*u+.043*sin(u*4+i)))
    for a in range(10):
        for j in range(11):
            P=[pano(-.5+u/10,v/11) for u,v in [(a,j),(a+1,j),(a+1,j+1),(a,j+1)]]
            tinta=col('c32133') if (i==1 and (a<3 or a>=8)) or (i==0 and j<4) else col('76254e') if i==0 and ((a in [3,4,5] and 5<=j<8)or(7<=j<=8 and a in [6,7])) else k
            M.prism(P,[(x,y+.008,z) for x,y,z in P],tinta,'Tela')
# Apliques sobre brazo de hierro recortado y tapa escalonada.
for x0,x in [(3.307,3.25),(11.452,11.507)]:
    M.box(x0-.037,x0+.037,-.084,-.016,2.836,3.175,hierro,'Metal')
    M.pipe([(x0,-.055,2.846),(x0,-.159,3.011),(x,-.478,3.139),(x,-.563,3.189)],.024,hierro,'Metal',7)
    M.pipe([(x0,-.065,3.146),(x0,-.203,3.072),(x,-.309,3.110),(x,-.257,3.172),(x0,-.135,3.146)],.015,hierro,'Metal',6)
    for z in [2.858,3.079,3.163]:M.cyl((x0,-.077,z),(x0,-.120,z),.042,hierro,'Metal',7,.024)
    def aro(w,z):return [(x+u*w,-.563+v*w,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    M.prism(aro(.105,3.293),aro(.188,3.677),col('e8dfcd'),'Cristal')
    M.prism(aro(.205,3.671),aro(.121,3.797),hierro,'Metal')
    M.prism(aro(.086,3.793),aro(.033,3.871),hierro,'Metal')
    M.prism(aro(.112,3.268),aro(.12,3.301),hierro,'Metal')
    for a,b0 in zip(aro(.105,3.293),aro(.188,3.677)):
        M.cyl(a,b0,.013,hierro,'Metal',6)
        M.pipe([(x,-.563,3.185),(a[0],a[1],3.206),a],.006,hierro,'Metal',5)
    M.cyl((x,-.563,3.864),(x,-.563,3.883),.072,hierro,'Metal',8)
    M.cyl((x,-.563,3.878),(x,-.563,3.930),.072,hierro,'Metal',8,.022)
# Recogida de aguas y cajas técnicas vistas, sin marcas ni documentación privada.
M.cyl((-.03,-.264,7.539),(W+.034,-.264,7.539),.07,pizarra,'Metal',10)
for x in [.167,W-.17]:
    M.pipe([(x,-.126,-.31),(x,-.126,3.363),(x,-.192,3.455),(x,-.145,3.739),(x,-.091,3.823),(x,-.091,7.18),(x,-.279,7.538)],.059,pizarra,'Metal',10)
    for h in [.66,2.98,3.319,5.71,7.183]:M.cyl((x,-.102,h),(x,-.102,h+.05),.072,metal,'Metal',8)
for k in range(3):
    x=W-.24-.066*k
    M.cyl((x,-.117,-.331),(x,-.117,2.94),.024,col('7e8183'),'Metal',7)
for a,b,h,H in [(W-.662,W-.291,2.87,3.303),(W-.236,W-.119,3.065,3.296),(.988,1.103,2.511,2.768)]:
    M.box(a,b,-.157,-.025,h,H,col('babfc2'),'Metal')
    M.box(a+.021,b-.022,-.172,-.147,h+.022,H-.026,col('e2dfd5'),'Metal')
# Asientos y jardineras de la serie de 2025. El contacto con el suelo se fija en los apoyos.
muebles=[]
def caja(x,y,w,b,h):
    P=[]
    for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
        p=marco((x+w*.5*i,y+b*.5*j,0))
        P.append([round(p.x,3),round(p.y,3)])
    muebles.append({'puntos':P,'alto':h})
for x,y in [(3.237,-.395),(11.474,-.392)]:
    h=piso(x,y)
    caja(x,y,1.377,.516,.491)
    for d in (-1,1):
        X=x+.445*d
        M.box(X-.114,X+.114,y-.197,y+.20,piso(X,y)-.12,h+.362,piedra)
    M.box(x-.602,x+.602,y-.206,y+.206,h+.325,h+.411,zocalo)
    M.box(x-.688,x+.688,y-.255,y+.255,h+.406,h+.476,col('a89982'))
    M.box(x-.672,x+.672,y-.239,y+.239,h+.472,h+.492,col('b4a58c'))
for x,y in [(5.319,-.69),(9.287,-.704)]:
    h=piso(x,y)
    caja(x,y,1.103,1.103,1.264)
    for a,b,ra,rb,k in [(-.084,.093,.379,.412,sombra),(.093,.155,.557,.557,piedra),(.155,.514,.531,.523,zocalo),(.511,.573,.547,.557,piedra),(.57,.578,.48,.48,col('42392e'))]:
        M.cyl((x,y,h+a),(x,y,h+b),ra,k,'Piedra',18,rb)
    for j in range(24):
        ang=tau*j/24
        M.cyl((x,y,h+.554),(x+.28*cos(ang),y+.28*sin(ang),h+.765),.016,pino,'Madera',5)
    for j in range(137):
        ang=tau*r.random();H=r.uniform(.627,1.23);rad=.32*(1-(abs(H-.658)/.72)**1.56)
        u=x+rad*cos(ang);v=y+rad*sin(ang)
        M.cyl((u-.053*cos(ang),v-.053*sin(ang),h+H-.093),(u+.048*cos(ang),v+.048*sin(ang),h+H+.023),.083,varias(col('324022'),.47,1.79),'Hoja',5,.025)
    M.cyl((x,y,h+.579),(x,y,h+1.224),.287,col('28301f'),'Hoja',11,.042)
(aqui/'mobiliario_trigo.json').write_text(json.dumps(muebles,indent=2),encoding='utf-8')
# Cinco paños claros en el faldón hacia la plaza. No desplazan alero, cumbrera o mobiliario.
sys.path.insert(0,str(aqui/'Lucernarios'))
from aporte import agregar
agregar(M,F,col)
M.reference+=' · Cinco paños en el faldón delantero. PNOA 2023 y 2025, CC BY 4.0 scne.es. Lectura provisional en Lucernarios/LEEME.md.'
floor2025(s,l,(34,-46),30)
def camara(local,objetivo,lente,nombre):
    x,y=local
    cam=camera(s,l,marco((x,y,piso(x,y)+1.65)),marco(objetivo),lente)
    cam.name=nombre+' · 1,65 m'
    return cam
oblicua=camara((1.129,-8.179),(6.143,-.04,3.862),21.8,'Desde la embocadura de la plaza')
detalle=camara((8.327,-5.988),(7.318,-.21,3.959),21,'Acceso')
principal=camara((7.119,-10.778),(7.362,0,3.781),22.78,'Casa Consistorial')
# Cielo de estudio. Iluminación difusa reflejada en el alzado noroeste.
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
    'sustituye_visual':[551],'colision':'Huella 0551 y polígonos mobiliario_trigo.json. Sin acceso interior.',
    'ancho_frente_m':round(W,3),'espesor_alzado_m':.35,'ejes_desde_extremo_este_m':ejes,'cota_local_umbral_m':77.298,
    'cubierta':read(aqui/'Lucernarios/Ajuste.json')['propuesta'],
    'limites':'Lectura de una foto del alzado y otros contrastes de cubierta. Material, canto y función de los paños pendientes. Heráldica y enseñas simplificadas. Véase Optica551/LEEME.md para los controles de fotografía y LiDAR. Alzado, materiales, despiece y mobiliario pendientes de medición. Testeros y trasera sin desarrollar.'})
if os.getenv('RENDER') and not os.getenv('UNICA'):
    for idx,cam in [('detalle',detalle),('oblicua',oblicua)]:
        s.camera=cam
        s.render.filepath=str(root/'Capturas'/('Trigo_'+idx+'.png'))
        bpy.ops.render.render(write_still=True)
