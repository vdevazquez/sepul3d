"""Fotointerpretación de Trigo. Piel de ensayo sobre 0541, 0542 y 0539. No abre interiores."""
from pathlib import Path
import sys,csv
sys.path.insert(0,str(Path(__file__).parent))
from taller import *
s,c,l=setup('Plaza del Trigo · cárcel del concejo y frente contiguo')
D=read(root/'control_carcel.json')
P=list(map(Vector,D['control_xy_por_indice']))
M=Model('Carcel_ensayo',(*P[0],77.4),'0541, 0542 y 0539 · Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0, Catastro y LiDAR 2025. Interpretación propia.')
r=M.r
def system(a,b):
    T=(P[b]-P[a]).normalized()
    N=Vector((T.y,-T.x))
    def trans(pt):
        u,v,z=pt
        return Vector((*(P[a]+u*T+v*N),z))
    return trans
left=system(0,2);corner=system(2,3);front=system(3,4);upper=system(6,7)
M.map=left
F={}
with (root/'Carcel.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f,delimiter=';'):
        F[row['id']]=[float(row[k]) for k in ['d0_m_est','d1_m_est','z0_local_m_est','z1_local_m_est']]
cream=col('c8b49b');light=col('e8d0ab');pearl=col('d7c6ae');clay=col('996753')
wood=col('573c31');door=col('493029');iron=col('363238');window=col('34424f')
brown=col('996f4d');bruise=col('92775a');earth=col('6d5749')
def variation(color):return scale(color,r.uniform(.907,1.091))
def bands(x,X,z,Z,material):
    # La modulación y el aparejo se usan como indicación gráfica.
    M.box(x,X,-.059,.024,z,Z,material)
    rows=round((Z-z)/.295)
    for j in range(rows):
        a=z+(Z-z)*j/rows;b=z+(Z-z)*(j+1)/rows
        i=x
        while i<X-.012:
            stop=i+r.uniform(.284,.896)
            if stop>X-.133:stop=X
            M.box(i,stop,.023,r.uniform(.025,.034),a,b,variation(material))
            i=stop
def cornice(a,b,h):
    M.box(a,b,-.095,.184,h-.268,h-.178,cream)
    M.box(a,b,-.085,.211,h-.172,h-.083,pearl)
    M.box(a,b,-.119,.231,h-.082,h-.019,earth,'Madera')
    M.cyl((a,.217,h-.017),(b,.217,h-.017),.051,iron)
    n=round((b-a)/.19)
    for j in range(n):
        d=a+(j+.5)*(b-a)/n
        M.cyl((d,-.651,h+.233),(d,.22,h),.076,variation(clay),'Teja',6)
def drain(x,h):
    M.pipe([(x,.152,76.94),(x,.152,h-.253),(x,.273,h-.13),(x,.274,h-.02)],.053,iron,'Metal',8)
def casing(x,X,z,Z,w=.119):
    for d in [x-w,X]:
        M.box(d,d+w,.032,.123,z-.11,Z+.108,variation(cream))
        M.box(d,d+.028,.123,.149,z-.081,Z+.044,pearl)
    M.box(x-w,X+w,.031,.139,Z,Z+.154,cream)
    M.box(x-w,X+w,.038,.128,z-.083,z,pearl)
def grid(x,X,z,Z,n):
    M.box(x,X,.033,.06,z,Z,col('1e2128'),'Cristal')
    for j in range(n):
        d=x+(X-x)*(j+.5)/n
        M.cyl((d,.086,z),(d,.086,Z),.016,iron,'Metal',6)
    for j in range(3):
        h=z+.164+(Z-z-.324)*j/2
        M.cyl((x,.081,h),(X,.081,h),.014,iron,'Metal',6)
def glass(x,X,z,Z,m=wood):
    M.box(x,X,.033,.066,z,Z,variation(window),'Cristal')
    for d in (x+.034,(x+X)/2,X-.034):
        M.box(d-.038,d+.038,.061,.092,z,Z,m,'Madera')
    for h in (z+.043,Z-.045):
        M.box(x,X,.057,.091,h-.049,h+.049,m,'Madera')
def balcony(x,X,z,Z,kind):
    casing(x,X,z,Z,.179)
    glass(x,X,z,Z,col('72614f') if kind=='superior' else wood)
    a=x-.257;b=X+.257;v=.548 if kind=='superior' else .42
    M.box(a-.075,b+.075,.012,v+.068,z-.199,z-.097,cream)
    M.box(a-.034,b+.034,.023,v+.046,z-.102,z-.006,pearl)
    count=round((b-a)/.134)
    for j in range(count+1):
        d=a+(b-a)*j/count
        M.cyl((d,v,z),(d,v,z+.891),.014,iron,'Metal',5)
    for h in (z+.094,z+.812,z+.896):M.cyl((a,v,h),(b,v,h),.016,iron)
    for d in [a,b]:
        M.cyl((d,.086,z+.882),(d,v,z+.891),.021,iron)
        M.cyl((d,.081,z+.102),(d,v,z+.094),.015,iron)
        M.cyl((d,v,z),(d,v,z+.974),.019,iron)
        M.sphere((d,v,z+.984),.035,iron,'Metal',6,4)
        for q in range(3):
            y=.078+(v-.078)*q/3
            M.cyl((d,y,z),(d,y,z+.891),.013,iron,'Metal',5)
    if kind=='superior':return
    M.box(a+.083,b-.083,.117,.336,z,z+.146,clay,'Teja')
    for j in range(8):
        d=a+.114+(b-a-.228)*j/7
        M.sphere((d,.231,z+r.uniform(.159,.196)),r.uniform(.062,.092),variation(col('415139')),'Vegetación',6,3)
        if j%2==0:M.sphere((d,.286,z+.227),.053,variation(col('9a3f51')),'Vegetación',5,3)
def roundtop(a,b,z,Z,h,name):
    x=(a+b)/2;r0=(b-a)/2;spring=Z-h
    poly=[(a,z),(b,z)]+[(x+r0*cos(i*pi/18),spring+h*sin(i*pi/18)) for i in range(19)]
    M.plate(poly,.037,.089,door,'Madera')
    for x0 in [a-.208,b]:
        M.box(x0,x0+.208,.034,.169,z-.134,spring,cream)
    for i in range(15):
        t=i*pi/15;u=(i+1)*pi/15
        curve=lambda q,e:(x+(r0+e)*cos(q),spring+(h+e)*sin(q))
        M.plate([curve(t,0),curve(u,0),curve(u,.264),curve(t,.264)],.032,.178,variation(pearl))
    if name=='concejo':
        for i in range(12):
            xx=a+(i+.5)*(b-a)/12;w=(b-a)/24
            top=spring+h*sqrt(max(0,1-((abs(x-xx)+w)/r0)**2))
            M.box(xx-w+.004,xx+w-.004,.089,.111,z,top,variation(wood),'Madera')
        M.box(x-.014,x+.014,.102,.136,z,Z,door,'Madera')
        M.cyl((x+.056,.11,z+1.01),(x+.056,.16,z+1.01),.043,iron)
        # Leyenda pública de la cárcel. Trazado de lectura, sin carteles comerciales.
        glyph={
        'P':[[(0,0),(0,1),(.72,1),(1,.82),(1,.63),(.72,.5),(0,.5)]],
        'R':[[(0,0),(0,1),(.72,1),(1,.82),(1,.63),(.72,.5),(0,.5)],[(.44,.5),(1,0)]],
        'I':[[(.5,0),(.5,1)]],
        'S':[[(1,.881),(.7,1),(.2,1),(0,.75),(.2,.6),(.78,.416),(1,.26),(.81,0),(.25,0),(0,.129)]],
        'Ó':[[(0,.2),(0,.8),(.2,1),(.8,1),(1,.8),(1,.2),(.8,0),(.2,0),(0,.2)],[(.4,1.11),(.63,1.31)]],
        'N':[[(0,0),(0,1),(1,0),(1,1)]],
        'D':[[(0,0),(0,1),(.65,1),(1,.724),(1,.28),(.65,0),(0,0)]],
        'E':[[(1,0),(0,0),(0,1),(1,1)],[(0,.5),(.7,.5)]],
        'L':[[(0,1),(0,0),(1,0)]],
        'C':[[(1,.851),(.79,1),(.217,1),(0,.851),(0,.168),(.217,0),(.79,0),(1,.168)]],
        'O':[[(0,.2),(0,.8),(.2,1),(.8,1),(1,.8),(1,.2),(.8,0),(.2,0),(0,.2)]],
        'J':[[(.8,1),(.8,.218),(.6,0),(.15,0),(0,.218)]]}
        txt='PRISIÓN DEL CONCEJO'
        for i,char in enumerate(txt):
            for path in glyph.get(char,[]):
                line=[]
                for U,V in path:
                    q=pi*.5-(i-(len(txt)-1)*.5+(U-.5)*.695)*.098
                    d=.05+V*.136
                    line.append((x+(r0+d)*cos(q),.191,spring+(h+d)*sin(q)))
                M.pipe(line,.009,iron,'Metal',5)
        # Indicación de umbral, sin inventario ni colisión de peldaños.
        M.box(a-.159,b+.159,.039,.488,z-.85,z-.022,cream)
        for n in range(3):
            M.box(a-.151,b+.151,.461,.509,z-.30+.139*n-.026,z-.30+.139*n,pearl)
# Fachada izquierda. El paño recorre 0541 y la continuación alineada de 0542.
W=(P[2]-P[0]).length
bands(.002,W,76.99,87.813,cream)
cornice(0,W,87.96)
drain(9.704,87.96)
for j in range(16):
    M.box(.052,.396,.033,.068,76.964+j*.667,77.607+j*.667,variation(light))
x,X,z,Z=F['L_PB_puerta']
casing(x,X,z,Z,.214)
M.box(x,X,.036,.089,76.962,Z,wood,'Madera')
M.box(x+.041,X-.045,.084,.093,z+.717,Z-.146,window,'Cristal')
M.box(x,X,.092,.218,z+.693,z+.734,cream)
x,X,z,Z=F['L_PB_escaparate'];cx=F['L_PB_columna'][0]
M.box(x,X,.035,.092,76.93,Z,window,'Cristal')
M.box(x,X,.078,.115,76.93,z+.67,wood,'Madera')
for a,b in [(x,cx),(cx,X)]:
    for j in range(4):
        t=a+(b-a)*j/3
        M.box(t-.044,t+.044,.092,.143,76.98,Z,wood,'Madera')
for t in [z+.673,Z-.727,Z-.057]:
    M.box(x,X,.091,.143,t-.044,t+.044,wood,'Madera')
M.cyl((cx,.189,76.976),(cx,.189,80.897),.158,variation(bruise),'Piedra',10,.105)
M.box(cx-.185,cx+.185,.03,.337,80.716,80.91,pearl)
for i in range(17):
    q=i*pi/17;u=(i+1)*pi/17
    def arc(a,d):return (cx+((X-x)*.5+d)*cos(a),Z-.673+(.944+d)*sin(a))
    M.plate([arc(q,0),arc(u,0),arc(u,.207),arc(q,.207)],.035,.199,variation(cream))
for a in [x-.234,X]:M.box(a,a+.234,.035,.193,76.975,Z-.615,cream)
x,X,z,Z=F['L_PB_reja'];grid(x,X,z,Z,6);casing(x,X,z,Z,.186)
roundtop(*F['L_PB_portal'],.819,'lateral')
for key in ['L_P1_A','L_P1_B','L_P1_C','L_P1_D']:balcony(*F[key],'lateral')
for key in ['L_P2_A','L_P2_B','L_P2_C']:
    x,X,z,Z=F[key];grid(x,X,z,Z,4)
    if key=='L_P2_A':casing(x,X,z,Z,.136)
# Banderola y placa sin nombre. Hueco superior del último cartel sin texto.
M.box(12.391,13.276,.028,.088,81.71,84.393,light,'Lona')
M.box(8.76,9.015,.042,.109,80.236,80.648,pearl)
# Farol de hierro a la izquierda de la bajante.
x=9.18
M.box(x-.08,x+.08,.035,.136,81.343,81.854,iron,'Metal')
M.cyl((x,.119,81.551),(x,.778,81.773),.029,iron)
M.cyl((x,.775,81.721),(x,.775,81.875),.126,iron,'Metal',4,.151)
M.cyl((x,.775,81.856),(x,.775,82.314),.133,light,'Cristal',4,.187)
for j in range(4):
    a=tau*j/4
    M.cyl((x+.133*cos(a),.775+.133*sin(a),81.85),(x+.18*cos(a),.775+.18*sin(a),82.32),.018,iron)
M.cyl((x,.775,82.304),(x,.775,82.49),.229,iron,'Metal',4,.046)
for dx in [2.41,10.223]:
    M.cyl((dx,.194,77.35),(dx,.194,78.584),.046,iron)
    M.cyl((dx,.194,78.297),(dx,.194,78.813),.156,col('66665c'),'Metal',10,.183)
# Chaflán y arco ciego.
M.map=corner;W=(P[3]-P[2]).length
bands(0,W,76.924,87.859,cream);cornice(0,W,88.015)
for j in range(11):
    def curve(t,d):return (W*.5+(W*.5+d)*cos(t),80.985+(.671+d)*sin(t))
    q=j*pi/11;u=(j+1)*pi/11
    M.plate([curve(q,0),curve(u,0),curve(u,.179),curve(q,.179)],.035,.183,variation(pearl))
M.box(0,W,.033,.231,81.774,81.887,cream)
# Frente de la entrada de la cárcel.
M.map=front;W=(P[4]-P[3]).length
bands(0,W,76.8,87.81,pearl);cornice(0,W,87.978)
drain(.028,87.94)
for j in range(20):
    M.box(W-.282,W-.012,.038,.068,76.832+j*.542,77.369+j*.542,variation(light))
x,X,z,Z=F['F_PB_portal']
roundtop(x,X,z,Z,.949,'concejo')
for a,b in [(0,x-.221),(X+.217,W)]:
    M.box(a,b,.021,.113,76.934,77.772,cream)
    M.box(a,b,.088,.166,77.759,77.857,light)
balcony(*F['F_P1_balcon'],'lateral')
x,X,z,Z=F['F_P1_balcon']
M.box(x-.51,X+.51,.046,.277,Z+.176,Z+.302,pearl)
for key in ['F_P1_izquierda','F_P1_derecha','F_P2_izquierda','F_P2_derecha']:
    x,X,z,Z=F[key]
    if key=='F_P1_izquierda':grid(x,X,z,Z,5)
    elif key=='F_P2_derecha':glass(x,X,z,Z)
    else:M.box(x,X,.038,.091,z,Z,window,'Cristal')
    M.box(x-.074,X+.074,.082,.135,z-.083,z,cream)
    M.box(x-.074,X+.074,.082,.145,Z,Z+.06,light)
x,X,z,Z=F['F_placa'];M.box(x,X,.036,.061,z,Z,cream)
# Planta superior retirada, sobre el lado de 0539 y su prolongación directa.
M.map=upper;W=(P[7]-P[6]).length
bands(-1.834,W,89.036,94.783,pearl);cornice(-1.88,W,94.942)
for key in ['S_P1_A','S_P1_B','S_P1_C']:
    x,X,z,Z=F[key]
    grid(x,X,z,Z,6)
    M.box(x-.132,X+.132,.032,.129,Z,Z+.114,cream)
for key in ['S_P2_A','S_P2_D']:
    x,X,z,Z=F[key];casing(x,X,z,Z,.118)
    if key=='S_P2_D':glass(x,X,z,Z,col('989995'))
    else:M.box(x,X,.036,.091,z,Z,cream)
for key in ['S_P2_B','S_P2_C']:balcony(*F[key],'superior')
M.pipe([(1.1,.111,91.584),(4.31,.152,91.199),(7.22,.171,91.163),(10.58,.086,91.066)],.021,iron)
floor2025(s,l,(26,-38),30)
# Cámara oblicua calculada en carcel.py. No se corrige la distorsión de lente.
pose=D['variantes'][1]
X,Y,Z,a,b,h=pose['pose'];f=pose['focal_px']
from mathutils import Matrix
R=Matrix.Rotation(a,3,'Z')@Matrix.Rotation(h,3,'Y')@Matrix.Rotation(b,3,'X')
eye=Vector((X,Y,Z))
cam=camera(s,l,eye,eye+R@Vector((0,21,0)),36*f/1280)
cam.rotation_euler=(R@Matrix.Rotation(pi/2,3,'X')).to_euler()
s.render.resolution_x=1280;s.render.resolution_y=960
write(s,M,{'referencia':M.reference,'alcance':'Piel superpuesta en el ensayo. Se mantienen 0539, 0542, 0541 y Castillo. No desaparecen fachadas ni se abre circulación.',
    'limites':'Lectura exterior de 2016, sin interior, comercios identificables, jardineras de entonces ni personas. Dovelas, aparejos, texto institucional, rejería, placas y umbrales son interpretaciones simplificadas. La cubierta solo se indica en el borde. Sin mediciones de campo.',
    'ajuste':pose,'aleros':D['niveles_alero']})
