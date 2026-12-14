"""Blender 4.3.2. Ensayo de dos viviendas junto a Victoriano de la Serna, antes del Teatro.
RENDER=1 MUESTRAS=6 blender -b --factory-startup --python-exit-code 1 --python modelo_fernan.py
"""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
from taller import *
dest=Path(os.environ.get('SALIDA_TALLER',aqui))
dest.mkdir(parents=True,exist_ok=True)
taller.root=dest
f=read(aqui/'formas_fernan.json')
d=read(aqui/'control_fernan.json')
z0=read(aqui.parent/'Nube'/'suelo2025.json')
def zsuelo(p):
    u=(152.5-p[1])*2;v=(152.5+p[0])*2;i=int(u);j=int(v);u-=i;v-=j
    if u+v<=1:return (1-u-v)*z0[i][j]+u*z0[i+1][j]+v*z0[i][j+1]
    return (u+v-1)*z0[i+1][j+1]+(1-u)*z0[i][j+1]+(1-v)*z0[i+1][j]
def P(q,h):return Vector((q[0],q[1],h))
s,c,luces=setup('Llegada al Teatro · dos casas de Fernán González')
s.render.resolution_x=1000;s.render.resolution_y=1440
M=Model('Fernan_ensayo',(14.98,-8.4,85.3),'Partes 0508 y 0509, DGC 40227, edición 21/08/2026. Cubiertas por LiDAR PNOA de 13/09/2025. Hechos visibles en comprobación exterior DGC, 13/04/2015. Geometría propia, sin imágenes catastrales. Ver Arte/Subida/LEEME.md.')
rd=M.r
def mult(c):return scale(c,rd.uniform(.89,1.08))
tufo=col('c3b39c');arenisca=col('cab592');dintel=col('d9bf92');crema=col('e8cd9e');ocre=col('c7965c')
tierra=col('9d7457');teja=col('a56343');leche=col('dfd1bd');hierro=col('313336');sombra=col('272627');aluminio=col('54615c')
cera=col('38271c');nogal=col('63402a');aliso=col('75553d');vidrio=col('46585d');verde=col('68afa8');laton=col('8c6b3f')
M.envelope(f['509'],81.74,col('b3ac9d'),col('9d5a40'))
M.envelope(f['508'],83.51,col('d5bc8d'),col('a46548'))
perfiles=[]
def caja(nombre,a,b,D,H):
    puntos=[tuple(round(k,5) for k in M.map((u,w,0)).xy) for u,w in [(a,-D),(b,-D),(b,.008),(a,.008)]]
    perfiles.append(dict(elemento=nombre,puntos=puntos,alto=H))
def base(n):
    q=d[str(n)]
    A=Vector(q['origen_xy']);u=Vector(q['eje_s']);v=Vector(q['eje_d'])
    def trans(t):
        x,y,h=t
        return P(A+u*x+v*y,h)
    M.map=trans
    return q['punto_direccion_en_ejes_frente_m'][0],q['longitud_visible_huella']
def placa(x,w,z,h,prof,color,tag='Piedra'):
    M.box(x-w*.5,x+w*.5,-prof,-max(.001,prof-.032),z,z+h,color,tag)
def moldura(x,w,z,Z,c,an=.105,g=.110):
    a=x-w/2;b=x+w/2
    for p in (a-an*.5,b+an*.5):placa(p,an,z-.01,Z-z+.02,g,mult(c))
    for p in [z-an,Z]:placa(x,w+an*2,p,an,g+.006,mult(c))
def panel(x,w,z,Z,c):
    M.box(x-w*.5,x+w*.5,-.076,-.004,z,Z,c,'Madera')
    placa(x,w-.035,z+.034,Z-z-.068,.089,mult(c),'Madera')
    placa(x,w-.117,z+.093,Z-z-.186,.096,mult(c),'Madera')
    for j in [-1,1]:
        placa(x+j*(w*.5-.064),.019,z+.072,Z-z-.144,.111,mult(c),'Madera')
    for H in (z+.064,Z-.083):
        placa(x,w-.109,H,.019,.112,mult(c),'Madera')
    placa(x,w-.175,z+.128,Z-z-.256,.108,mult(c),'Madera')
def ventana(x,w,z,Z,c,mode='vidrio',reborde=True):
    a=x-w/2;b=x+w/2
    if reborde:moldura(x,w,z,Z,c,.126,.136)
    M.box(a,b,-.044,.011,z,Z,sombra,'Madera')
    placa(x,w-.068,z+.035,Z-z-.07,.059,vidrio,'Cristal')
    for p in [a+.028,b-.028,x]:placa(p,.052,z,Z-z,.078,nogal,'Madera')
    for p in [z,(z+Z)*.5,Z-.045]:placa(x,w,p,.045,.080,nogal,'Madera')
    if mode=='persiana':
        n=max(1,int((Z-z-.086)/.043));h=(Z-z-.086)/n
        for j in range(n):placa(x,w-.092,z+.042+j*h,h-.0035,.091,mult(verde),'Esmalte')
        placa(x,.014,z+.036,Z-z-.082,.097,aluminio,'Metal')
    if mode=='reja':
        for j in range(7):
            p=a+.075+j*(w-.15)/6
            M.cyl((p,-.17,z-.026),(p,-.18,Z+.055),.013,hierro,res=6)
        for h in (z+.064,z+.43,Z-.03):
            M.cyl((a,-.18,h),(b,-.18,h),.014,hierro,res=6)
            for p in [a,b]:M.cyl((p,-.18,h),(p,-.06,h),.012,hierro,res=6)
def hojas(x,y,z,radio,count):
    for j in range(count):
        a=j*2.39996;lon=rd.uniform(.69,1.25)*radio
        end=Vector((x+lon*sin(a),y+lon*cos(a),z+rd.uniform(.048,.21)))
        start=Vector((x+lon*.111*sin(a),y+lon*.111*cos(a),z))
        M.cyl(start,end,.014,mult(col('52603a')),'Vegetación',5,r2=.005)
        v=Vector((cos(a),-sin(a),.33))*.041
        q=.74*end+.26*start
        pts=[start,q+v,end,q-v]
        M.prism(pts,[p+Vector((.003,.003,.009)) for p in pts],mult(col(rd.choice(['6b7c36','416243','7c8a4c']))),'Vegetación')
def maceta(x,y,z,r):
    M.cyl((x,y,z),(x,y,z+r*1.61),.65*r,mult(tierra),'Piedra',10,r2=r)
    M.cyl((x,y,z+r*1.48),(x,y,z+r*1.66),1.11*r,mult(teja),'Piedra',10)
    hojas(x,y,z+r*1.665,r,13)
def balcon(x,w,z,ornamental=False,jardineras=False):
    a=x-w*.5;b=x+w*.5
    M.box(a-.044,b+.044,-.56,.004,z-.1,z,tufo)
    M.box(a-.061,b+.061,-.571,.004,z-.122,z-.1,hierro,'Metal')
    n=13 if ornamental else 11
    for j in range(n):
        X=a+j*w/(n-1)
        M.cyl((X,-.529,z),(X,-.529,z+.99),.011 if j not in (0,n-1) else .019,hierro,res=6)
        if ornamental and j%2==0:
            for H in [z+.289,z+.489]:
                M.cyl((X,-.529,H-.04),(X,-.529,H+.014),.018,hierro,res=6,r2=.049)
                M.cyl((X,-.529,H+.014),(X,-.529,H+.051),.049,hierro,res=6,r2=.02)
    for h in [z+.166,z+.991]:M.cyl((a,-.529,h),(b,-.529,h),.019,hierro)
    for sign,X in [(-1,a),(1,b)]:
        for j in range(4):M.cyl((X,-.429+j*.107,z),(X,-.429+j*.107,z+.988),.011,hierro,res=6)
        for h in (.18,.988):M.cyl((X,-.529,z+h),(X,-.038,z+h),.019,hierro)
        if ornamental:
            M.cyl((X,-.529,z+.991),(X,-.529,z+1.105),.037,hierro,res=8,r2=.012)
            M.cyl((X-sign*.153,-.066,z-.39),(X-sign*.153,-.424,z-.109),.041,hierro)
            M.pipe([(X,-.528,z+.732),(X+sign*.057,-.54,z+.671),(X,-.53,z+.609),(X-sign*.032,-.53,z+.65)],.011,hierro,res=6)
    if jardineras:
        for j,c in enumerate([col('396454'),teja,col('576c58')]):
            X=x+(j-1)*.477
            M.box(X-.192,X+.192,-.712,-.53,z+.77,z+.935,c,'Esmalte')
            M.box(X-.201,X+.201,-.718,-.53,z+.917,z+.952,mult(c),'Esmalte')
            for side in (-1,1):
                M.pipe([(X+.12*side,-.55,z+.979),(X+.12*side,-.71,z+.927),(X+.12*side,-.72,z+.756),(X+.12*side,-.53,z+.756)],.008,hierro,res=6)
                hojas(X+.084*side,-.613,z+.958,.118,5)
def arco(x,r,z,Z):
    def punto(r,a):return (x+r*cos(a),Z+r*sin(a))
    for j in range(11):
        u=(j+.012)*pi/11;v=(j+.988)*pi/11
        R=r+.302 if j==5 else r+.263
        M.plate([punto(r,u),punto(R,u),punto(R,v),punto(r,v)],-.141,-.031,mult(arenisca))
    for sign in (-1,1):
        for j in range(7):
            h=(Z-z)/7;X=x+sign*(r+.128)
            M.box(X-.126,X+.126,-.142,-.013,z+h*j,z+h*(j+1)-.009,mult(tufo))
    M.plate([(x-r,z),(x+r,z)]+[punto(r,j*pi/22) for j in range(23)],-.043,.006,cera,'Madera')
    for k in range(4):
        X=x+(k-1.5)*.443
        panel(X,.418,z+.096,z+.641,nogal)
        if k in [0,3]:panel(X,.415,z+.709,Z-.03,nogal)
    for q in (-1,1):
        placa(x+q*.889,.068,z+.064,Z-z-.084,.126,mult(nogal),'Madera')
        M.cyl((x+q*.339,-.121,z+.923),(x+q*.339,-.166,z+.923),.045,laton,'Metal',8,r2=.034)
    ventana(x,.531,z+.86,Z+.227,nogal,'reja',False)
    placa(x,.95,z+.655,.116,.118,nogal,'Madera')
    placa(x,.803,Z+.233,.082,.10,cera,'Madera')
def escudo(x,z):
    # Relieve indicativo sin atribución ni reproducción de armas familiares.
    M.box(x-.61,x+.61,-.153,-.016,z,z+.901,dintel)
    M.box(x-.699,x+.699,-.24,-.014,z+.9,z+.999,mult(tufo))
    for k in (-1,1):
        U=x+k*.157
        M.plate([(U-.151,z+.653),(U+.15,z+.653),(U+.14,z+.29),(U,z+.143),(U-.143,z+.29)],-.209,-.144,mult(arenisca))
        for j in range(3):
            X=x+k*(.326+.027*j);h=z+.257+j*.18
            path=[(X,-.201,h),(X+k*.106,-.209,h+.064),(X+k*.128,-.207,h+.133),(X+k*.098,-.191,h+.145)]
            M.pipe(path,.029,mult(dintel),'Piedra',6)
        M.cyl((x+k*.15,-.201,z+.72),(x+k*.15,-.201,z+.78),.064,mult(arenisca),'Piedra',8,r2=.042)
    placa(x,.675,z+.654,.054,.226,mult(arenisca))
def fachada509():
    x,L=base(509)
    z=84.35
    arco(x,.906,z,86.126)
    caja('arco y puerta',x-1.18,x+1.18,.192,2.83)
    ventana(.438,.66,84.86,85.695,tufo,'reja',True)
    caja('reja',.078,.796,.201,1.72)
    ventana(x,1.143,87.395,89.229,arenisca,'persiana')
    balcon(x,1.822,87.395,True)
    escudo(x,89.351)
    ventana(x+.088,.584,90.88,91.87,tufo)
    ventana(x-1.21,.565,90.84,91.86,tufo,'persiana')
    ventana(.53,.608,88.36,89.48,tufo,'persiana',False)
    for j in range(6):M.cyl((.269+j*.103,-.129,88.37),(.269+j*.103,-.129,88.99),.008,hierro,res=5)
    M.cyl((.212,-.129,88.99),(.843,-.129,88.99),.013,hierro)
    # Placa de calle y tendido visto. El texto y los emblemas menores se omiten.
    placa(.726,.422,86.572,.422,.075,col('c0d0d5'),'Esmalte')
    for j in [0,1,2]:placa(.726,.311-.04*j,86.80-.061*j,.025,.089,aluminio,'Esmalte')
    for j in [0,1]:
        path=[(0,-.071,88.21+.023*j),(1.263,-.087,88.17+.028*j),(1.436,-.116,88.259+.03*j),(1.481,-.11,90.37+.03*j),(3.25,-.107,90.49+.03*j),(4.79,-.118,90.399+.03*j)]
        M.pipe(path,.012,hierro,res=6)
    M.pipe([(x,-.084,86.98),(x,-.091,87.178),(x+.131,-.096,87.239),(3.627,-.067,87.236),(5.173,-.072,87.384)],.014,hierro)
    placa(3.964,.221,90.185,.104,.129,col('d4d7d2'),'Esmalte')
    for X,H in [(4.79,90.40),(5.173,87.384)]:
        M.cyl((X,-.121,H),(X,-.002,H),.027,aluminio,res=8)
def fachada508():
    x,L=base(508)
    # Lecho de mampostería bajo el revoco. Modulación sintética a partir de las dos zonas materiales.
    M.box(.015,L-.008,-.021,.001,85.048,89.313,col('b7a283'))
    huecos=[(.20,1.074,85.16,87.151),(1.166,2.221,85.96,88.985),(x-.88,x+.88,86.27,89.123)]
    z=85.145
    while z<89.20:
        h=min(89.313-z,rd.uniform(.187,.316));X=.019
        while X<L-.09:
            w=min(L-X-.016,rd.uniform(.285,.59))
            if not any(X+w>lo and X<hi and z+h>h0 and z<h1 for lo,hi,h0,h1 in huecos):
                g=rd.uniform(.039,.065)
                M.plate([(X+.011,z+.03),(X+w-.047,z+.009),(X+w-.008,z+.043),(X+w-.016,z+h-.034),(X+.052,z+h-.011),(X+.008,z+h-.051)],-g,-.015,mult(rd.choice([arenisca,dintel,tufo])))
            X+=w
        z+=h
    placa(.62,.711,85.332,1.713,.077,cera,'Madera')
    for j in range(4):M.cyl((.374+j*.16,-.107,85.338),(.374+j*.16,-.107,87.02),.014,hierro,res=6)
    M.cyl((.258,-.11,86.519),(.984,-.11,86.519),.016,hierro,res=6)
    placa(1.663,.892,85.943,1.102,.081,cera,'Madera')
    for j in range(11):
        for side in [-1,1]:placa(1.666+.197*side,.354,86.047+j*.065,.051,.098,mult(nogal),'Madera')
    ventana(1.67,.95,87.361,88.729,dintel,'reja')
    ventana(1.63,.95,89.966,91.113,crema)
    ventana(1.73,.914,92.66,93.821,crema)
    ventana(x,1.171,89.519,91.157,crema)
    ventana(x,.899,92.536,93.684,crema)
    balcon(x,1.464,89.519,jardineras=True)
    M.cyl((1.11,-.301,92.809),(4.307,-.367,92.767),.007,hierro,res=6)
    for X in [1.112,4.307]:M.cyl((X,-.07,92.77),(X,-.371,92.78),.013,hierro,res=6)
    a=x-.648;b=x+.648;H=86.665
    M.box(a,b,-.07,.006,H,88.993,cera,'Madera')
    for side in [-1,1]:
        for j in range(3):panel(x+side*.314,.56,H+.031+.741*j,H+.701+.741*j,nogal)
        for j in range(7):
            X=x+side*.749;h=(88.969-H)/7
            M.box(X-.104,X+.104,-.109,-.006,H+j*h,H+(j+1)*h-.008,mult(arenisca))
    M.box(x-.859,x+.859,-.118,-.022,88.984,89.17,arenisca)
    for k in (-1,1):
        M.cyl((x+k*.105,-.107,H+1.1),(x+k*.105,-.161,H+1.1),.027,hierro,'Metal',8,r2=.031)
        M.cyl((x+k*.105,-.161,H+1.012),(x+k*.105,-.161,H+1.16),.017,laton,'Metal',8)
        placa(x+k*.645,.055,H+.014,2.273,.129,mult(nogal),'Madera')
    for j in range(3):
        y=-.899+.287*j
        M.box(x-.901,x+.877,y,-.021,85.718,H-.171*(2-j),mult(col('b4a58c')))
    maceta(x-.759,-.708,H-.342,.135);maceta(x-.745,-.419,H-.171,.102)
    maceta(1.397,-.183,87.344,.083)
    M.box(.052,.336,-.116,-.042,89.26,89.633,col('949389'),'Metal')
    M.pipe([(.19,-.119,89.286),(.156,-.108,89.12),(.018,-.111,89.075),(.018,-.116,91.387)],.016,hierro)
    caja('zócalo de piedra y paño bajo',.011,L-.01,.066,3.8)
    caja('ventana baja y reja',.21,2.22,.209,3.27)
    caja('acceso elevado y macetas',x-.919,x+.894,.91,.76)
fachada509();fachada508();M.map=Vector
floor2025(s,luces,(14,-9),21)
vistas=[('Esquina',(15.823,-15.08),(13.451,-12.743,87.112),15),('Balcon',(19.514,-7.504),(16.31,-4.713,88.97),17),('Camino',(17.92,-10.28),(15.744,-7.401,88.25),15)]
cams=[]
for nom,xy,obj,fl in reversed(vistas):
    cam=camera(s,luces,P(xy,zsuelo(xy)+1.65),obj,fl);cam.name=nom;cams.append(cam)
info=dict(proyecto='Acceso al Teatro · Fernán González',sustituye_visual=[508,509],sobre_parte=[],mobiliario='mobiliario_fernan.json',formas='formas_fernan.json',control='control_fernan.json',descripcion='Dos envolventes. Llegada al Teatro desde Victoriano de la Serna. Localizadores de las entradas por proyección del registro de dirección. Relieves y huecos interpretados, sin acceso interior.',provisional='Partes superiores, encuentros de cubierta, medidas de aperturas, peldaños de acceso particular, persianas, relieve heráldico indicativo, vegetación y acabados. Paños no vistos sin huecos. En 509 el ajuste global tiene p95 de reserva de 1,33 m por ecos altos de borde.',escala_m=1,lectura_pie_camara_m=1.65,creditos=read(aqui/'control.json')['credito'])
(dest/'mobiliario_fernan.json').write_text(json.dumps(perfiles,ensure_ascii=False,indent=2)+'\n')
render=os.environ.pop('RENDER',None);write(s,M,info)
if render:
    (dest/'Capturas').mkdir(exist_ok=True)
    s.cycles.samples=int(os.getenv("MUESTRAS",4))
    s.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
    for cam in cams:
        s.camera=cam;s.render.filepath=str(dest/'Capturas'/('Fernan_'+cam.name+'.png'))
        bpy.ops.render.render(write_still=True)
