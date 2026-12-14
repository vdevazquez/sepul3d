"""Fotointerpretación de ensayo. No se asigna a la capa de correcciones topográficas."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from taller import *
s,c,l=setup('Azogue · investigación de los dos frentes')
M=Model('Azogue_ensayo',(.33,75.5,76.938),'Parte_0591 · ecce.jpg y azogue2025.jpg, contraste municipal, ver Geometria.md')
A,D,C,E,B=map(Vector,parts[591][1][0])
# Los puntos catastrales se conservan en planta, incluido el pequeño quiebro del norte.
T=(B-E).length/((B-E).length+(E-C).length)
def frame(pt):
    u,t,z=pt
    # t = 0 frente al borde de la plaza, t = 1 frente al museo.
    right=B.lerp(E,t/T) if t<T else E.lerp(C,(t-T)/(1-T))
    q=A.lerp(D,t).lerp(right,u)
    return Vector((*q,z))
M.map=frame
r=M.r
brick=lambda:col(r.choice(['afa184','bca68d','b19e88','998c7c','a49585','a89784','baa580']),r.uniform(.78,1.19))
cal=col('b3a28c')
mort=col('83776a');ocre=col('c6ab8e')
metal=col('393739');glass=col('35424e');framec=col('87898b');wood=col('574334')
foot=75.80
cap=87.68
c0=.402;radius=.365;xL=c0-radius;xR=c0+radius
kick=82.42;roof=kick+1.62
# Perímetros visuales de los apoyos para comprobar contacto. El recorte
# de colisión deliberadamente más estrecho se conserva aparte.
sides=[]
for a,b in [(0,xL),(xR,1)]:
    sides.append([[round(float(u),6) for u in frame((x,t,foot)).xy] for x,t in [(a,0),(b,0),(b,T),(b,1),(a,1),(a,T)]])
(root/'azogue_pies_visuales.json').write_text(json.dumps(sides),encoding='utf-8')
# Paños independientes del intradós. Hacia la plaza se retranquea el arco bajo.
for a,b in [(0,T),(T,.18),(.18,1)]:
    support=85.332 if b<=.18 else roof
    M.box(0,xL,a,b,foot,support,mort)
    M.box(xR,1,a,b,foot,support,mort)
    M.box(0,1,a,b,support,cap,ocre)
def arco(start,end,z,h,n,outer):
    for i in range(n):
        def xy(theta,r,h):
            return c0+r*cos(theta),z+h*sin(theta)
        a,b=i*pi/n,(i+1)*pi/n
        u,w=xy(a,radius,h);v,q=xy(b,radius,h)
        M.plate([(u,w),(v,q),(v,roof),(u,roof)],start,end,mort)
        # Franjas de dovelas y caras intradós. El despiece es gráfico.
        for j in range(7):
            t0=start+(end-start)*j/7+.001
            t1=start+(end-start)*(j+1)/7-.001
            M.plate([xy(a+.002,radius-.003,h-.018),xy(b-.002,radius-.003,h-.018),
                     xy(b-.002,radius+.002,h+.018),xy(a+.002,radius+.002,h+.018)],t0,t1,brick())
        # Perfil visible en un extremo.
        face=end if outer else start
        t1=face+(.012 if outer else -.012)
        M.plate([xy(a+.002,radius-.002,h-.002),xy(b-.002,radius-.002,h-.002),
                 xy(b-.002,radius+.055,h+.276),xy(a+.002,radius+.055,h+.276)],face,t1,col(r.choice(['ba9c74','cbb593','beac93','a49784','bda987'])))
arco(.18,.40,79.66,1.56,17,False)
arco(.40,1,kick,1.59,21,True)
def blocks(x0,x1,h0,h1,t,ts,width,rows):
    for i in range(rows):
        z0=h0+(h1-h0)*i/rows;z1=h0+(h1-h0)*(i+1)/rows
        x=x0
        while x<x1-.006:
            w=min(x1,x+width*r.uniform(.65,1.42))
            if x1-w<.031:w=x1
            if w-x>.004:
                a=x+.001;b=w-.001
                v=z0+.005;V=z1-.005
                if t>.5 or v>=V-.06:
                    M.box(a,b,t,t+ts*r.uniform(.7,1.4),v,V,brick())
                else:
                    # Canto irregular de los sillares. La dimensión de cada piedra es gráfica.
                    dx=lambda:min((b-a)*.22,r.uniform(.0015,.0085))
                    dz=lambda:min((V-v)*.22,r.uniform(.009,.042))
                    outline=[(a,v+dz()),(a+dx(),v),(b-dx(),v),(b,v+dz()),(b,V-dz()),(b-dx(),V),(a+dx(),V),(a,V-dz())]
                    M.plate(outline,t,t+ts*r.uniform(.66,1.61),brick())
            x=w
for a,b in [(0,xL),(xR,1)]:
    blocks(a,b,77.4,kick,1,.005,.112,14)
    blocks(a,b,76.94,85.20,0,-.006,.095,22)
# Sillería lateral bajo la bóveda y línea de imposta observada.
for x,side in [(xL,1),(xR,-1)]:
    for i in range(15):
        a,b=77.4+(kick-77.4)*i/15,77.4+(kick-77.4)*(i+1)/15
        t=0
        while t<.997:
            d=t+r.uniform(.076,.147)
            if d>.96:d=1
            M.box(x,x+side*r.uniform(.002,.006),t+.0008,d-.0008,a+.006,b-.006,brick())
            t=d
    M.box(x,x+side*.015,.395,1.01,kick-.08,kick+.04,cal)
# Entradas con aparejo cubriendo el trasdós, sin mantener un tabique bajo el arco.
for a,b,t,ts,z,h in [(0,1,1,.004,kick,1.59),(xL,xR,.18,-.004,79.66,1.56)]:
    for i in range(15):
        x0=a+(b-a)*i/15;x1=a+(b-a)*(i+1)/15
        Z=z+h*sqrt(max(0,1-(max(0,min(abs(x0-c0),abs(x1-c0))-.003)/radius)**2))+.23
        top=85.295 if t==.18 else roof+.26
        if Z+0.03<top:blocks(x0,x1,Z,top,t,ts,.1,max(1,round((top-Z)/.39)))
# Ensayo de textura volumétrica de la mampostería alta occidental. Sin ajuste de juntas individuales.
for j in range(17):
    a=roof+.26+(cap-roof-.26)*j/17
    b=roof+.26+(cap-roof-.26)*(j+1)/17
    x=0
    while x<.998:
        w=min(1,x+r.uniform(.034,.12))
        if w>.97:w=1
        color=col(r.choice(['b6a48b','ae9b85','b4a28b','bcaa92','b8a58d']),r.uniform(.918,1.04))
        M.box(x,w,1.0001,1.0+r.uniform(.001,.0035),a,b,color)
        x=w
# Sobre el arco exterior queda un hueco hasta la viga y el cuerpo alto de la vivienda.
M.box(xL-.018,xR+.018,-.012,.18,85.12,85.36,wood,'Madera')
M.box(xL-.018,xR+.018,-.015,.01,85.049,85.228,wood,'Madera')
# Esgrafiado de dos tonos observado en la fotografía de febrero de 2025.
# El tamaño y la modulación de los trazos no son mediciones de obra.
M.box(0,1,-.002,.007,85.3,87.6,col('e3d6c1'))
def crescent(x,z):
    poly=[]
    for j in range(5):
        a=j/4
        poly.append((x+.018*sin(a*2.7),z+.23*a))
    for j in range(4,-1,-1):
        a=j/4
        poly.append((x+.027*sin(a*2.7)+.0015,z+.23*a))
    M.plate(poly,-.0033,-.0017,col('b7a283'))
for j in range(9):
    for i in range(20):
        x=.006+.049*i+.021*(j%2);z=85.345+.248*j
        if .168<x<.33 and z>86.1 and z<86.94:continue
        if .65<x<.917 and z<87.24:continue
        if x+.029<1:crescent(x,z)
for i in [0,.28,.58,.87]:
    M.box(i,i+.025,-.049,.011,87.475,87.611,wood,'Madera')
for i in range(6):
    t=(i+.5)*.18/6
    M.box(xL,xR,t-.014,t+.014,85.001,85.133,col('5a4533',r.uniform(.71,1.087)),'Madera')
# Cables de la cara interior y estribos sobre los que se apoyan.
for delta in [0,.057]:
    M.pipe([(xL,.165,82.176+delta),(.23,.175,82.169+delta),(.48,.169,82.139+delta),(.69,.17,82.158+delta),(xR,.157,82.179+delta),(xR-.008,.066,81.97+delta),(xR+.005,-.012,81.791+delta),(.868,-.012,81.761+delta),(.917,-.021,81.737+delta),(1,-.017,81.786+delta)],.014,metal,'Metal',5)
M.pipe([(.352,.168,82.173),(.526,.162,81.79),(.623,.163,81.715),(.718,.166,81.772),(xR,.162,82.197)],.011,metal,'Metal',5)

# Ventana occidental y dos huecos orientales. Posiciones aproximadas en el plano visible.
def window(x0,x1,t,side,z0,z1,bars):
    M.box(x0,x1,t,t+side*.012,z0,z1,glass,'Cristal')
    for j in range(bars+1):
        a=x0+(x1-x0)*j/bars
        M.box(a-.004,a+.004,t+side*.011,t+side*.017,z0,z1,framec,'Metal')
    for z in [z0,z1]:
        M.box(x0-.005,x1+.005,t+side*.006,t+side*.017,z-.021,z+.021,framec,'Metal')
window(.19,.317,1,1,85.51,86.12,4)
window(.219,.314,0,-1,86.43,86.93,2)
window(.716,.886,0,-1,85.365,87.208,2)
for i in range(2):
    x=.72+i*.084
    for j in range(3):
        z=85.419+j*.573
        M.box(x,x+.078,-.015,-.009,z,z+.549,col('61727d'),'Madera')
        M.box(x+.009,x+.07,-.016,-.014,z+.073,z+.493,col('6e7c86'),'Madera')
M.box(.205,.325,-.025,-.002,86.368,86.444,col('73665a'))
M.box(.674,.928,-.04,.01,85.278,85.365,cal)
M.box(.688,.918,-.019,0,87.19,87.302,col('e3ded8'),'Metal')
for i in range(8):
    x=.69+.22*i/7
    M.cyl((x,-.036,85.348),(x,-.036,86.191),.015,metal)
for z in [85.44,86.106,86.21]:
    M.cyl((.681,-.036,z),(.915,-.036,z),.023,metal)
# Dos faldones según el plano robusto de las muestras de cubierta 2025. El
# tablero mantiene el quiebro del borde norte. Despiece gráfico de teja.
obs=read(root/'Techos'/'singulares.json')['Azogue']
M.reference+=' · cubierta ajustada a PNOA LiDAR 2025 · IGN e ITACyL'
U=(B-A).normalized();V=Vector((-U.y,U.x))
a,b,c0_,d,e,f=obs['ajuste']
def level(x,t):
    v=frame((x,t,0)).xy-A
    return (a+b*v.dot(U)+c0_*v.dot(V),d+e*v.dot(U)+f*v.dot(V))
def ridge(x):
    l,r=0.,1.
    for _ in range(24):
        t=(l+r)/2;y,z=level(x,t)
        if y>z:r=t
        else:l=t
    return (r+l)/2
for t0_,t1_ in [(lambda x:0,lambda x:T),(lambda x:T,ridge),(ridge,lambda x:1)]:
    poly=[(0,t0_(0)),(1,t0_(1)),(1,t1_(1)),(0,t1_(0))]
    M.prism([(x,t,cap-.12) for x,t in poly],[(x,t,min(level(x,t))-.043) for x,t in poly],cal)
    M.prism([(x,t,min(level(x,t))-.052) for x,t in poly],[(x,t,min(level(x,t))-.015) for x,t in poly],col('865945'),'Teja')
for t,sign in [(0,-1),(1,1)]:
    M.box(-.008,1.008,t,t+sign*.028,cap-.08,cap+.053,wood,'Madera')
    for i in range(26):
        x=(i+.5)/26;mid=ridge(x)
        M.cyl((x,mid,min(level(x,mid))-.039),(x,t+sign*.031,min(level(x,t+sign*.031))-.032),.062,col('885948',r.uniform(.85,1.17)),'Teja',8)
M.cyl((0,ridge(0),min(level(0,ridge(0)))),(1,ridge(1),min(level(1,ridge(1)))),.091,col('996749'),'Teja',10)
# Placa sin texto, cableado y farol observados, no hay datos personales.
M.box(xL+.003,xL+.012,.703,.77,81.63,82.08,col('cec5ad'))
for dh in [0,.054]:
    M.pipe([(1,1.015,82.60+dh),(.954,1.014,82.59+dh),(.901,1.018,82.57+dh)],.018,metal)
# La lámpara, el tendido y la silueta de la placa se leen en la toma de 2025.
# El grosor del cable y los perfiles se exageran para que se lean a escala del jugador.
x=.875
M.cyl((x,-.01,81.37),(x,-.107,81.93),.031,metal)
M.pipe([(x,-.099,81.846),(x+.036,-.089,81.651),(x+.056,-.056,81.582),(x+.063,-.021,81.621)],.014,metal)
M.cyl((x,-.11,81.857),(x,-.11,82.04),.054,metal,'Metal',8,.078)
def lamp_ring(v,z):return [(x+i*v,-.11+j*(v*.875),z)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
M.prism(lamp_ring(.031,81.995),lamp_ring(.045,82.484),col('c3b790'),'Cristal')
M.prism(lamp_ring(.038,81.952),lamp_ring(.036,82.015),metal,'Metal')
M.prism(lamp_ring(.053,82.468),lamp_ring(.051,82.537),metal,'Metal')
M.prism(lamp_ring(.052,82.535),lamp_ring(.009,82.707),metal,'Metal')
for p,q in zip(lamp_ring(.031,81.996),lamp_ring(.046,82.479)):M.cyl(p,q,.017,metal,'Metal',5)
M.cyl((x,-.11,82.689),(x,-.11,82.803),.031,metal,'Metal',6,.017)
for dx,y,c in [(0,-.013,metal),(.005,-.015,col('d8cbb1'))]:
    M.plate([(.872+dx,79.371+dx*4),(.966-dx,79.371+dx*4),(.966-dx,80.054-dx),(.919,80.183-dx*5),(.872+dx,80.054-dx)],-.002,y,c)
for j in range(5):
    u=.042-r.uniform(.009,.023)
    z=79.531+j*.092
    M.box(.919-u,.919+u,-.0157,-.015,z,z+.015,col('605649'))
M.pipe([(.891,-.016,79.993),(.919,-.016,80.087),(.947,-.016,79.993)],.013,col('4d5774'),'Piedra',5)
# Plantilla de prueba. Muestras transversales de la caja de colisión y holgura a lo largo del eje.
roads={r[-1]:r[2] for r in read(src/'Base_Sepulveda/Calles_OSM.json')}
aa,bb=map(Vector,roads['31729919'][1:3])
d=(bb-aa).normalized();normal=Vector((-d.y,d.x))
widths=[]
for i in range(101):
    t=i/100
    L,R=[frame((x,t,0)).xy for x in [xL+.015,xR-.015]]
    widths.append([(L-aa).dot(normal),(R-aa).dot(normal)])
clearance=min(min(abs(a-1.13),abs(b-1.13)) for a,b in widths)
print('holguras',widths[0],widths[-1],clearance)
floor2025(s,l,(0,75),25)
camera(s,l,(-15.9,82.7,82.15),(-1.1,75.2,82.72),42)
s.render.resolution_y=1180
write(s,M,{'origen':'EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'cubierta':obs,'paso':'Rasante 2025, interpolación bajo la bóveda de 6,57 m entre apoyos observables. Altura y anchura de las bocas provisionales.',
    'luz_teorica_cara_plaza_m':round(2*radius*(B-A).length,3),
    'semiholgura_minima_hasta_imposta_desde_centro_ensayo_m':round(clearance,4),
    'ref_caja':'Desplazamiento de 1,13 m en la normal del eje. Cota de colisión 80,48. Consultar control_restitucion.json.',
    'lectura':'La sección, el aparejo, la altura y el reparto de la cara este entre 0590 y 0591 son provisionales. Conservar la envolvente rectangular para colisión.',
    'limite_arquitectonico':'Sin medición de campo. Las dimensiones anteriores describen únicamente la maqueta.'})
