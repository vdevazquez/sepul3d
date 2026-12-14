"""Estudio volumétrico de Parte_0586 en el marco original, con las vistas exteriores de 2024."""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *
sys.path.insert(0,str(aqui))
from taller_plaza import zsuelo
s,c,l=setup('Santos Justo y Pastor · lectura de la envolvente')
s.render.resolution_x=1400
s.render.resolution_y=1080
M=Model('Museo_ensayo',(-12.74,105.39,80.),'Catastro 40227 · Parte_0586. Ver Arte/Referencias/LEEME.md · Arinaga, Commons, septiembre de 2024. Dimensiones de estudio.')
# La primera cara, hacia la calle, está descrita por los puntos [1] -> [0] de la huella.
p=list(map(Vector,parts[586][1][0]))
A=p[1];t=(p[0]-A).normalized();n=Vector((-t.y,t.x))
q=[Vector(((v-A).dot(t),(v-A).dot(n))) for v in p]
W=q[0].x
# Cotas guiadas por retornos PNOA LiDAR 2025. Ver LiDAR.csv y el criterio de cada banda.
# Ningún ajuste horizontal de la planta catastral. En tramos sin retornos utilizamos
# la relación de alturas de la serie fotográfica y la marcamos como provisional.
bandas=()
def altura(z):
    if not bandas:return z
    prev=bandas[0]
    for sig in bandas[1:]:
        if z<=sig[0]:return prev[1]+(z-prev[0])*(sig[1]-prev[1])/(sig[0]-prev[0])
        prev=sig
    return prev[1]+z-prev[0]
def marco(xyz):
    x,y,z=xyz
    z=altura(z)
    return Vector((*(A+x*t+y*n),80.+z))
M.map=marco
M.reference+=' · Ajuste Z parcial con PNOA LiDAR 2025. SCNE e ITACyL, vuelo 13/09/2025.'
def piso(x,y):return zsuelo(*marco((x,y,0)).xy)-80
r=M.r
def variacion(c,a=.92,b=1.09):return scale(c,r.uniform(a,b))
crudo=col('e8d8c6');remate=col('b99c82');cal=col('c6ae93');mortero=col('ad9986')
grafito=col('413d37');metal=col('353337');herrajes=col('4c4542');pino=col('472e23');tabla=col('5c3726');teja=col('9d6d50');vidrio=col('bfc3ad')
malla=col('604439');canteria=col('ccb18e')
def lamina(contorno,h,H,c,tag='Piedra'):
    M.prism([(*v,h) for v in contorno],[(*v,H) for v in contorno],c,tag)
def XY(a,b):
    e=(b-a).normalized()
    u=Vector((-e.y,e.x))
    def coord(v):
        x,y,z=v
        return marco((*(a+x*e+y*u),z))
    return coord
def arco(x,base,centro,rx,rz,y0,y1,color,tag='Piedra',mapper=None,n=18):
    line=[(x-rx,base),(x+rx,base)]+[(x+rx*cos(k*pi/n),centro+rz*sin(k*pi/n)) for k in range(n+1)]
    M.plate(line,y0,y1,color,tag,mapper)
def moldura(x,base,centro,rx,rz,grosor,y0,y1,c,mapper=None,n=13):
    for a in [-1,1]:
        M.box(x+a*rx,x+a*(rx+grosor),y0,y1,base,centro,c,mapper=mapper)
    for k in range(n):
        def punto(a,d):return (x+(rx+d)*cos(a),centro+(rz+d)*sin(a))
        a=k*pi/n+.002;b=(k+1)*pi/n-.002
        M.plate([punto(a,0),punto(b,0),punto(b,grosor),punto(a,grosor)],y0,y1,variacion(c),mapper=mapper)
def luces(fn,centros,rad,h0,h1,h2,w,y0,y1,color,subdiv=10):
    """Muro con vanos de medio punto completos y fábrica sobre cada arco."""
    x0=0.
    for x in centros:
        M.box(x0,x-rad,y0,y1,h0,h2,color,mapper=fn)
        for k in range(subdiv):
            a=k*pi/subdiv;b=(k+1)*pi/subdiv
            u,v=x+rad*cos(a),x+rad*cos(b)
            M.plate([(u,h1+rad*sin(a)),(v,h1+rad*sin(b)),(v,h2),(u,h2)],y0,y1,variacion(color),mapper=fn)
        x0=x+rad
    M.box(x0,w,y0,y1,h0,h2,color,mapper=fn)
def luminaria(x,z,mapper=None):
    M.box(x-.08,x+.08,-.13,-.04,z-.71,z-.42,metal,'Metal',mapper)
    M.pipe([(x,-.12,z-.61),(x,-.57,z-.50),(x,-.57,z-.34)],.026,metal,mapper=mapper)
    M.cyl((x,-.57,z-.34),(x,-.57,z+.17),.19,col('e3dbbd'),'Cristal',4,.28,mapper)
    M.cyl((x,-.57,z+.17),(x,-.57,z+.33),.32,metal,'Metal',4,.036,mapper)
    for i in range(4):
        a=i*pi/2
        M.cyl((x+.19*cos(a),-.57+.19*sin(a),z-.34),(x+.28*cos(a),-.57+.28*sin(a),z+.17),.019,metal,mapper=mapper)
def faldon(cara,color,hileras=0):
    M.prism([(x,y,z-.11) for x,y,z in cara],cara,color,'Teja')
    if hileras:
        a,b,c,d=map(Vector,cara)
        for i in range(hileras):
            k=(i+.5)/hileras
            M.cyl(a.lerp(b,k),d.lerp(c,k),.067,variacion(color,.71,1.3),'Teja',6)
def sillares(mapper,ancho,z0,z1,offset,fila=.36,piedra=cal):
    n=max(1,round((z1-z0)/fila))
    for j in range(n):
        z=z0+j*(z1-z0)/n
        x=0
        while x<ancho-.02:
            fin=min(x+r.uniform(.48,1.06),ancho)
            if ancho-fin<.24:fin=ancho
            M.box(x+.008,fin-.008,offset-r.uniform(.012,.036),offset,z+.007,z+(z1-z0)/n-.007,variacion(piedra,.83,1.1),mapper=mapper)
            x=fin
# Un cuerpo continuo reproduce la planta completa incluso al pie de la pendiente.
lamina(q,-6.124,2.426,mortero)
lamina(q[:11]+q[16:],2.392,4.23,mortero)
lamina([q[0],q[1],q[2],q[5],q[6],q[10],(12,16.9),(13.25,5.25)],4.20,6.12,crudo)
bandas=((-6.,-6.),(.0,.14),(5.33,6.36),(6.84,8.26),(7.23,8.48),(8.36,9.84),(16.02,18.82),(17.14,20.31))
M.box(0,W,-.055,.03,-.33,5.23,crudo)
M.box(0,W,-.098,.02,5.05,5.23,remate)
M.box(0,W,-.087,.01,-.44,.22,cal)
M.box(.03,.31,-.092,.02,-.24,5.15,remate)
for j in range(11):
    M.box(.015,.39,-.11,-.04,5.11*j/11,5.11*(j+1)/11-.017,variacion(remate))
# Tres ventanas altas de medio punto. La de la esquina se trata por separado.
for x,ancho in [(3.89,.81),(6.93,.89),(9.96,.97)]:
    arco(x,2.96,4.14,ancho/2,.435,-.101,-.04,vidrio,'Cristal')
    moldura(x,2.89,4.14,ancho/2,.435,.194,-.155,-.045,remate)
    M.box(x-ancho/2-.20,x+ancho/2+.20,-.169,-.08,2.77,2.97,variacion(remate))
# Jambas, arquitrabe, remates, cruz. Los cuarterones se ajustan al tramo visible.
xc=6.9
M.box(4.82,8.98,-.154,-.03,-.08,2.74,cal)
arco(xc,-.075,2.02,1.075,.30,-.24,-.13,pino,'Madera')
for lado in [-1,1]:
    u=xc+lado*1.35
    M.box(u-.245,u+.245,-.28,-.11,-.04,2.46,variacion(remate))
    for dx in [-.17,0,.17]:
        M.box(u+dx-.042,u+dx+.042,-.308,-.27,.20,2.36,variacion(remate))
    for k in range(3):
        h=2.37+k*.086;a=.31+.054*k
        M.box(u-a,u+a,-.33-k*.026,-.081,h,h+.079,variacion(cal))
    M.box(u-.17,u+.17,-.28,-.10,2.73,2.86,cal)
    M.sphere((u,-.19,3.012),.157,variacion(mortero))
for i in range(6):
    for j in range(5):
        h=.07+.377*j
        u=xc-1.026+i*.345
        M.box(u,u+.32,-.26,-.227,h,h+.348,variacion(tabla,.75,1.17),'Madera')
        M.box(u+.042,u+.28,-.269,-.242,h+.04,h+.315,variacion(pino,.68,1.09),'Madera')
M.box(xc-.016,xc+.016,-.275,-.24,.05,2.31,metal,'Metal')
for side in [-.84,.84]:
    M.box(xc+side-.154,xc+side+.154,-.28,-.25,1.11,1.15,metal,'Metal')
arco(xc,1.92,2.02,1.07,.3,-.252,-.22,tabla,'Madera')
M.box(4.75,9.05,-.348,-.042,2.53,2.69,mortero)
M.box(6.76,7.04,-.26,-.01,2.39,2.56,col('f2ebdd'))
M.box(6.736,6.821,-.255,-.12,2.73,3.55,mortero)
M.box(6.52,7.06,-.255,-.12,3.30,3.38,mortero)
# Cable, farol, bajantes, banderola informativa y terminal actual. Sin logotipo ni dirección.
for x in [.68,12.93]:
    M.pipe([(x,-.135,-.18),(x,-.135,4.91),(x,-.23,5.232)],.045,col('744635'),'Metal')
    for j in [1.32,2.94,4.46]:
        M.cyl((x,-.135,j-.035),(x,-.135,j+.035),.056,metal)
M.cyl((-.03,-.20,5.22),(W+.04,-.20,5.22),.082,col('685348'))
luminaria(.45,4.19)
M.box(11.15,12.65,-.121,-.055,1.06,5.02,col('383735'),'Lona')
for h in [1.045,5.015]:
    M.cyl((11.11,-.14,h),(12.715,-.14,h),.025,metal)
for j in range(15):
    z=1.28+j*.227
    M.box(11.26,r.uniform(11.98,12.54),-.133,-.118,z,z+.034,col('666158'),'Lona')
M.box(11.37,12.48,-.14,-.12,4.29,4.39,col('b0ab9b'),'Lona')
M.box(3.21,3.57,-.23,-.05,.78,1.19,grafito,'Metal')
M.box(3.59,3.65,-.27,-.06,.02,1.57,metal,'Metal')
# Chaflán y hastial de los pies de iglesia. Se conserva el quiebro del Catastro.
for a,b in [(q[2],q[1]),(q[5],q[2]),(q[6],q[5])]:
    fn=XY(a,b); w=(b-a).length
    M.box(0,w,-.067,.03,-1,5.25,crudo,mapper=fn)
    if a==q[5]:
        M.box(0,1.45,-.09,.02,5.02,5.25,remate,mapper=fn)
        M.box(w-1.45,w,-.09,.02,5.02,5.25,remate,mapper=fn)
        M.plate([(0,5.2),(1.6,5.22),(1.55,7.28)],-.04,.57,crudo,mapper=fn)
        M.plate([(w-1.6,5.22),(w,5.2),(w-1.55,7.28)],-.04,.57,crudo,mapper=fn)
    else:
        M.box(0,w,-.09,.02,5.02,5.25,remate,mapper=fn)
    M.box(.01,.25,-.086,.03,-.66,5.19,remate,mapper=fn)
    if a==q[2]:
        arco(w*.61,2.95,4.08,.42,.46,-.123,-.05,vidrio,'Cristal',fn)
        moldura(w*.61,2.88,4.08,.42,.46,.17,-.169,-.01,remate,fn)
    if a==q[5]:
        # La altura completa de este frente está inferida de la foto lateral.
        M.plate([(1.45,5.04),(w-1.45,5.04),(w-1.45,7.32),(w*.50,8.31),(1.45,7.32)],-.042,.51,crudo,mapper=fn)
        M.plate([(1.34,7.28),(w-1.34,7.28),(w*.50,8.38)],-.118,.35,remate,mapper=fn)
        M.plate([(1.88,7.38),(w-1.88,7.38),(w*.50,8.16)],-.13,-.105,crudo,mapper=fn)
        arco(w*.52,3.45,4.83,.48,.54,-.135,-.07,vidrio,'Cristal',fn)
        moldura(w*.52,3.38,4.83,.48,.54,.25,-.19,-.05,remate,fn)
        arco(w*.52,.31,1.75,1.035,1.,-.19,-.065,pino,'Madera',fn)
        moldura(w*.52,.19,1.75,1.035,1.,.276,-.248,-.055,remate,fn)
        for side in [-.52,.52]:
            j=w*.52+side
            M.box(j-.478,j+.478,-.208,-.17,.39,1.74,tabla,'Madera',fn)
            M.box(j-.03,j+.03,-.22,-.19,.52,1.52,pino,'Madera',fn)
            M.box(j-.32,j+.32,-.22,-.19,1.265,1.325,pino,'Madera',fn)
        luminaria(.14,3.12,fn)
# Faldones según cambios de pendiente en la nube de septiembre de 2025.
# Se trabajan ahora a cotas directas relativas a 980 m. Evitar la doble conversión.
lineas_altura=bandas
bandas=()
def techo(vertices,base,material,tono=crudo,n=0):
    cara=[(*v,material(*v)) for v in vertices]
    M.prism([(*v,base) for v in vertices],[(x,y,h-.074) for x,y,h in cara],tono)
    faldon(cara,teja,n)
# Vestíbulo. El faldón entra bajo el resalte de la nave.
frente=lambda x,y:6.36+.428*y-.012*x
techo([(-.10,-.23),(13.28,-.23),(13.28,5.78),(-.08,4.07)],5.947,frente,crudo,68)
techo([(-4.57,2.27),(-.08,-.23),(-.08,4.07),(-4.78,3.57)],5.82,lambda x,y:6.28+.206*x+.444*y,crudo,24)
# Nave principal y hastial de los pies. La cubierta oriental sobresale 95 cm.
for a,b,h,ancho in [(-5.18,.13,9.79,26),(.08,13.445,10.719,71)]:
    def linea(x):return 7.184+.115*x
    v1=(a,linea(a))
    v2=(b,linea(b))
    for signo in [-1,1]:
        t1=a-signo*.36
        t2=b-signo*.36
        vertices=[(t1,linea(a)+signo*3.277),(t2,linea(b)+signo*3.277),v2,v1]
        techo(vertices,5.97,lambda x,y:h-.417*abs(y-linea(x)),crudo,ancho)
    M.cyl((*v1,h+.014),(*v2,h+.014),.115,col('996044'),'Teja')
# Cubierta septentrional y dos retornos más bajos. Las fachadas quedan lisas.
norte=lambda x,y:12.125+.069*x-.362*y
techo([(-5.1,9.42),(13.05,11.46),(12.48,17.47),(-2.78,15.10),(-5.77,11.70)],4.22,norte,mortero)
techo([(.49,15.58),(11.07,17.13),(10.37,22.72),(9.70,22.58),(.53,19.20),(-.07,18.27)],2.36,lambda x,y:11.26+.066*x-.33*y,mortero)
techo([(11.03,17.11),(14.36,17.58),(13.66,23.48),(10.34,22.74)],2.19,lambda x,y:3.85-.061*y,mortero)
# Pendientes entre campanario y ábsides, visibles en los retornos del trasdós.
techo([(13.03,5.42),(19.21,5.68),(19.79,6.95),(17.16,12.58),(13.02,12.23)],4.09,lambda x,y:8.57-.344*(x-13)-.178*(y-7),mortero)
techo([(12.18,11.95),(16.80,12.45),(15.39,17.45),(12.05,17.13)],4.1,lambda x,y:6.75-.18*(x-13)-.365*(y-12),mortero)
bandas=lineas_altura
# Torre. El perímetro encaja en el saliente SE de la parte. Las cotas son de silueta provisional.
torre=[q[42],q[41],q[39],q[42]+q[39]-q[41]]
# Capa de revoco de 8 mm sobre la huella y dos parejas de huecos visibles.
centro_t=sum(torre,Vector((0.,0.)))/4
lamina([v+(v-centro_t)*.0024 for v in torre],1.71,13.43,col('bdaa91'))
for i,(a,b) in enumerate(zip(torre,torre[1:]+torre[:1])):
    fn=XY(a,b)
    w=(b-a).length
    # En los dos pares visibles de la foto hay vanos muy oscuros y campana en el de la derecha.
    if i in (0,1,3):
        luces(fn,[w*.343,w*.656],.472,13.422,14.48,15.92,w,-.008,.61,col('bdaa91'),14)
        for j in [w*.343,w*.656]:
            moldura(j,13.39,14.48,.47,.535,.144,-.091,.025,cal,fn)
            M.box(j-.545,j+.545,-.10,.01,13.32,13.45,variacion(mortero),mapper=fn)
            if i==0 and j>w*.5:
                M.cyl((j,.241,13.65),(j,.241,14.17),.325,col('625849'),'Metal',12,.132,fn)
                M.cyl((j,.241,13.62),(j,.241,13.72),.368,metal,'Metal',12,.32,fn)
                M.cyl((j,.241,13.51),(j,.241,13.69),.035,metal,'Metal',8,mapper=fn)
                M.box(j-.61,j+.61,.105,.385,14.16,14.27,pino,'Madera',fn)
    else:
        M.box(0,w,-.008,.61,13.411,15.92,col('bdaa91'),mapper=fn)
    M.box(-.127,w+.127,-.175,.15,15.71,15.89,remate,mapper=fn)
    M.box(-.174,w+.174,-.20,.12,15.89,15.98,teja,'Teja',fn)
    if i==0:
        # Contrafuerte con reloj de sol y zócalo escalonado.
        M.box(2.25,4.38,-.659,.1,-.7,7.60,mortero,mapper=fn)
        M.box(2.195,4.44,-.827,-.07,2.0,2.14,mortero,mapper=fn)
        # Marcas de humedad bajo los vanos. No son las manchas actuales a escala.
        for j in range(88):
            x=r.uniform(1.70,4.7);y=r.uniform(11.9,13.33);d=r.uniform(.012,.065)
            M.box(x,x+d,-.022,-.006,y,y+r.uniform(.07,.38),variacion(mortero,.39,.69),mapper=fn)
        for j in range(213):
            x=r.triangular(.72,5.86,3.8);z=r.triangular(10.11,13.18,13.08);a=r.uniform(.01,.099)
            M.plate([(x-a,z),(x,z+a*.98),(x+a*.8,z+.013),(x+.012,z-a*.44)],-.024,-.004,variacion(mortero,.35,.92),mapper=fn)
        M.box(2.19,4.45,-.76,.08,-.72,2.09,cal,mapper=fn)
        for j in range(22):
            corte=3.21+(-.19 if j%2 else .21)
            for x0,x1 in [(2.26,corte),(corte+.009,4.37)]:
                M.box(x0,x1,-(.789 if j<6 else .678),-.43,j*.348,j*.348+.339,variacion(canteria,.77,1.17),mapper=fn)
        M.box(2.28,4.39,-.698,-.625,7.61,7.70,remate,mapper=fn)
        M.box(2.82,3.89,-.751,-.621,6.65,6.72,malla,'Metal',fn)
        M.cyl((3.35,-.67,6.69),(3.36,-1.,7.11),.037,grafito,'Metal',mapper=fn)
for a,b in zip(torre,torre[1:]+torre[:1]):
    med=sum(torre,Vector((0.,0.)))/4
    M.prism([(*a,15.86),(*b,15.86),(*med,16.98)],[(*a,16.02),(*b,16.02),(*med,17.14)],teja,'Teja')
    M.cyl((*a,16),(*med,17.14),.09,teja,'Teja')
bandas=()
# Ábsides. Radios tomados del ajuste circular de vértices 16–28 y 29–38.
for first,last,cx,cy,rad,alto in [(16,28,15.07,14.663,3.007,4.432),(29,38,16.693,9.014,3.733,6.132)]:
    grupo=q[first:last+1]
    lamina([*grupo,Vector((cx,cy))],4.16,alto,cal)
    for a,b in zip(grupo,grupo[1:]):
        if (b-a).length<.05:continue
        fn=XY(b,a);w=(b-a).length
        sillares(fn,w,-2.62,alto-.16,-.018,.382,canteria)
        M.box(-.023,w+.023,-.157,.13,alto-.16,alto,cal,mapper=fn)
        M.box(.44*w,.56*w,-.248,.04,alto-.37,alto-.07,canteria,mapper=fn)
        M.prism([(*a,alto-.01),(*b,alto-.01),(cx,cy,alto+1.1)],
                [(*a,alto+.11),(*b,alto+.11),(cx,cy,alto+1.22)],teja,'Teja')
    for k in [2,7]:
        x,y=grupo[k]
        M.cyl((x,y,-3.11),(x,y,alto-.28),.162,canteria,'Piedra',12)
        for zz in [-1.77,alto-.41]:
            M.cyl((x,y,zz),(x,y,zz+.19),.24,cal,'Piedra',12,.296)
    u=grupo[4];v=grupo[6];fn=XY(v,u);w=(v-u).length
    arco(w*.5,alto-2.95,alto-1.92,.36,.48,-.34,-.03,remate,mapper=fn)
    moldura(w*.5,alto-2.95,alto-1.92,.421,.48,.18,-.422,-.10,canteria,fn)
# Mobiliario observado al pie de la entrada, posiciones relativas provisionales.
obstaculos=[]
def obst(xa,xb,ya,yb):obstaculos.append([[round(v,3) for v in marco((x,y,0))[:2]] for x,y in [(xa,ya),(xa,yb),(xb,yb),(xb,ya)]])
xa,xb,ya,yb=4.01,9.88,-2.93,-2.29
obst(xa,xb,ya,yb)
z=1.659
M.box(xa,xb,ya,yb,-.53,z,col('776e64'))
for i in range(3):
    x=xa
    while x<xb-.1:
        w=min(x+r.uniform(.34,.80),xb)
        if xb-w<.15:w=xb
        M.box(x+.01,w-.01,ya-.061,ya+.04,z-.925+.282*i,z-.653+.282*i,variacion(col('948775'),.68,1.12))
        x=w
for k in range(12):
    u=xa+(xb-xa)*k/12;v=xa+(xb-xa)*(k+1)/12
    M.box(u+.006,v-.006,ya-.054,yb+.054,z-.11,z+.04,variacion(col('a49b8b')))
for j in [xa+.2,6.95,xb-.2]:
    M.box(j-.2,j+.2,ya-.071,yb+.071,z-.64,z+.15,mortero)
    M.sphere((j,(ya+yb)/2,z+.362),.212,col('8f8170'))
# Arinaga, septiembre de 2024. Placa y ranura del cerco, sin función ni texto deducidos.
M.box(5.70,5.795,-.352,-.272,1.575,1.845,col('a69e95'),'Metal')
M.box(5.707,5.787,-.357,-.35,1.708,1.834,col('494244'),'Metal')
M.cyl((5.748,-.36,1.635),(5.748,-.35,1.635),.016,metal,'Metal',8)
M.box(8.586,8.94,-.19,-.12,1.655,1.785,col('4b3b32'),'Metal')
M.box(8.62,8.908,-.197,-.189,1.7,1.741,col('1d1b19'),'Metal')
# El macetero antiguo se hundía en el nuevo suelo. La observación de 2025
# tiene tres ecos compatibles con vegetación baja en el emplazamiento de ensayo.
acceso=read(aqui/'Acceso_museo.json')
obst(2.25,2.77,-1.38,-.86)
ph=acceso['maceta']['z_suelo_m']-80
M.box(2.25,2.77,-1.38,-.86,ph-.07,ph+.36,grafito,'Metal')
for i in range(26):
    x=r.uniform(2.339,2.681);y=r.uniform(-1.29,-.95);h=ph+r.uniform(.45,.651)
    M.cyl((2.51,-1.12,ph+.31),(x,y,h),.023,col('4b5a31'),'Hoja',6,.08)
    if i%5==1:M.sphere((x,y,h),.045,col('ad4b4c'),'Hoja',6,3)
# Tapa cuadrada sin leyendas. Altura visual respecto del paño M01, sin colisión.
registro=acceso['registro']
elev=registro['angulo_desde_este_grados']*pi/180
def tapa(p):
    a,b,z=p
    X,Y=registro['centro_xy_m']
    X+=a*cos(elev)-b*sin(elev)
    Y+=a*sin(elev)+b*cos(elev)
    return Vector((X,Y,zsuelo(X,Y)+z))
R=registro['lado_m']/2
D=R-.032
for xa,xb,ya,yb in [(-R,-D,-R,R),(D,R,-R,R),(-D,D,-R,-D),(-D,D,D,R)]:
    M.box(xa,xb,ya,yb,-.021,.014,col('53443c'),'Metal',mapper=tapa)
M.box(-D,D,-D,D,-.021,.016,col('604f45'),'Metal',mapper=tapa)
c01,c02=torre[:2];e=(c02-c01).normalized();u=Vector((-e.y,e.x))
obstaculos.append([[round(v,3)for v in marco((*(c01+e*x+u*y),0))[:2]] for x,y in [(2.19,0),(2.19,-.79),(4.45,-.79),(4.45,0)]])
(aqui/'mobiliario_museo.json').write_text(json.dumps(obstaculos),encoding='utf-8')
# Un suelo en la mesa de escala solo visible en Blender.
floor2025(s,l,(-15,107),40)
def camara(local,objetivo,lente):
    return camera(s,l,marco(local),marco(objetivo),lente)
primaria=camara((9.236,-10.497,piso(9.236,-10.497)+1.65),(6.211,0,3.386),28)
primaria.name='Acceso · lectura desde la calle · 1,65 m'
posterior=camara((34,19,piso(34,19)+1.65),(14,10,5.2),23)
posterior.name='Cabecera · torre y ábsides · 1,65 m'
general=camara((4.8,-19.9,piso(4.8,-19.9)+1.65),(8.2,1.5,9.9),21)
general.name='Estudio de silueta · 1,65 m'
s.cycles.use_denoising=False
s.cycles.max_bounces=2
s.cycles.adaptive_threshold=.031
M.reference+=' · Dimensiones de trabajo, sin restitución métrica.'
write(s,M,{'origen':'EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'sustituye_visual':[586],'colision':'Huella 0586 y polígonos mobiliario_museo.json. Sin acceso interior.',
    'ancho_frente_m':round(W,3),'espesor_alzado_m':.26,'cota_local_torre_m':100.31,
    'acceso':'Acceso_museo.json',
    'limites':'Cotas y materiales provisionales. Distribución por fotos. Tapa sin colisión, centro por perspectiva. Planta móvil propuesta a partir de tres ecos de 2025. Tejados, despiece, torre, apéndices y mobiliario pendientes de medición. La cara norte mantiene masa neutra.'})

if os.getenv('RENDER'):
    for idx,cam in [('principal',primaria),('posterior',posterior)]:
        s.camera=cam
        s.render.filepath=str(root/'Capturas'/('Museo_'+idx+'.png'))
        bpy.ops.render.render(write_still=True)
