"""Iglesia de El Salvador, Partes_0394 a 0396. Ensayo de silueta desde la Subida."""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *

s,c,l=setup('El Salvador · estudio del remate de la Subida')
s.render.resolution_x=1440
s.render.resolution_y=1120
M=Model('Salvador_ensayo',(-80,53,110),'Catastro 40227 · Partes 0394 a 0396 · ver Arte/Referencias/LEEME.md · Windwhistler, Borjaanimal, Marlene VD, Commons. Escala nominal. Alturas por fotointerpretación.')
p=list(map(Vector,parts[394][1][0]))
A=p[1];t=(p[0]-A).normalized();n=Vector((-t.y,t.x))
def local(v):return Vector(((v-A).dot(t),(v-A).dot(n)))
q,T,G=([local(Vector(v)) for v in parts[k][1][0]]for k in (394,395,396))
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
    return Vector((*(A+x*t+y*n),110.+z))
M.map=marco
M.reference+=' · Ajuste Z parcial con PNOA LiDAR 2025. SCNE e ITACyL, vuelo 13/09/2025.'
def piso(x,y):return ground(*marco((x,y,0)).xy)-110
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
# Asientos y relieves de ensayo. El taller comprueba cierres por pieza y genera UV en metros.
arenisca=col('ba9f83');oro=col('c4ac87');costra=col('887c6c');tono=col('ac957a')
bronce=col('3b3532')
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
def columna(fn,x,y,h0,h1,rad,cl):
    for z0,z1,a,b in [(0,.065,1.58,1.5),(.065,.13,1.44,.95),(.13,.74,.98,.98),(.74,.82,1.,1.4),(.82,.942,1.42,1.8),(.942,1.,1.9,1.9)]:
        M.cyl((x,y,h0+(h1-h0)*z0),(x,y,h0+(h1-h0)*z1),rad*a,variacion(cl),'Piedra',8,rad*b,fn)
def campana(fn,x,y,z,rad):
    for a,b,r0,r1 in [(0,.16,1,.95),(.16,.66,.95,.77),(.66,1.7,.77,.71),(1.7,1.92,.71,.44)]:
        M.cyl((x,y,z+rad*a),(x,y,z+rad*b),rad*r0,bronce,'Metal',12,rad*r1,fn)
    M.cyl((x,y,z-.32*rad),(x,y,z+.13*rad),rad*.085,metal,mapper=fn)
    M.box(x-rad*.86,x+rad*.86,y-rad*.45,y+rad*.45,z+1.86*rad,z+2.55*rad,metal,'Metal',fn)
    M.box(x-rad*2.35,x+rad*2.35,y-.051,y+.051,z+1.92*rad,z+2.12*rad,metal,'Metal',fn)
def canes(fn,w,h,sep):
    for j in range(round(w/sep)):
        x=(j+.5)*w/round(w/sep)
        M.box(x-.08,x+.08,-.24,.055,h-.367,h-.04,variacion(tono,.63,.94),mapper=fn)
        M.box(x-.115,x+.115,-.295,.055,h-.19,h-.05,variacion(tono),mapper=fn)
    M.box(-.11,w+.11,-.29,.19,h-.1,h+.039,cal,mapper=fn)
def ventana(fn,x,z,ancho):
    M.box(x-.071,x+.071,-.16,-.015,z-1.11,z+.11,grafito,'Metal',fn)
    for k in [0,1]:
        rad=ancho+.245*k
        moldura(x,z-1.28,z,rad,rad,.156,-.194-.042*k,.085,oro if k else canteria,fn,11)
    for a in [-1,1]:
        columna(fn,x+a*(ancho+.087),-.238,z-1.31,z,.088,cal)
        M.box(x+a*(ancho-.116),x+a*(ancho+.57),-.33,-.042,z-.032,z+.05,tono,mapper=fn)
bandas=((-3.,-3.),(0.,-.23),(11.56,12.61),(13.47,14.81))
# 0394. Nave recta y remate triangular a dos vertientes.
lamina(q[:4],-3.13,11.42,tono)
gE=XY(q[0],q[3]);gW=XY(q[2],q[1]);gS=XY(q[1],q[0]);gN=XY(q[3],q[2])
for a,b,fn in [(q[0],q[3],gE),(q[2],q[1],gW)]:
    w=(b-a).length
    M.plate([(0,11.4),(w,11.4),(w/2,13.28)],0,w*.765,tono,mapper=fn)
    M.plate([(-.146,11.40),(w*.50,13.27),(w+.146,11.40),(w+.146,11.62),(w*.50,13.48),(-.146,11.62)],-.077,.22,cal,mapper=fn)
    sillares(fn,w,6.1,11.46,.0,.409,tono)
    if fn is gW:ventana(fn,w/2,10.03,.572)
    else:
        M.box(w*.5-.099,w*.5+.099,-.064,.07,9.34,11.31,grafito,'Metal',fn)
        for j in range(24):
            u=r.uniform(.09,w-.09)
            tope=11.39+1.8*(1-abs(2*u/w-1))
            M.box(u-.03,u+.033,-.047,.015,tope-r.uniform(.44,1.96),tope,variacion(costra,.73,1.),mapper=fn)
for a,b,fn in [(q[1],q[0],gS),(q[3],q[2],gN)]:
    w=(b-a).length
    canes(fn,w,11.46,.53)
    for x in [.69,7.23,13.51,17.77]:
        M.box(x-.225,x+.225,-.27,.1,3.8,11.39,variacion(costra),mapper=fn)
    if fn is gS:
        for x in [4.1,15.77]:ventana(fn,x,8.12,.607)
        M.box(10.24,11.06,-.041,.01,6.31,7.94,grafito,'Metal',fn)
        arco(10.648,6.19,7.85,.414,.32,-.051,.105,tabla,'Madera',fn)
        moldura(10.648,6.16,7.85,.414,.32,.13,-.132,.08,canteria,fn,7)
faldon([(-.089,-.37,11.56),(18.26,-.37,11.56),(18.16,6.26,13.41),(-.19,5.94,13.41)],teja,96)
faldon([(-.235,12.27,11.56),(18.04,12.84,11.56),(18.16,6.26,13.41),(-.19,5.94,13.41)],teja,86)
M.cyl((-.25,5.94,13.47),(18.19,6.26,13.47),.136,cal,'Piedra')
# Espadaña en el eje del hastial de la cabecera.
def espc(v):return gE((v[0]+5.31,v[1],v[2]))
luces(espc,[.95],.39,12.92,13.98,14.46,1.9,-.08,.67,tono)
M.plate([(-.18,14.25),(.95,14.78),(2.08,14.25),(2.08,14.4),(.95,14.966),(-.18,14.4)],-.154,.801,cal,mapper=espc)
campana(espc,.95,.294,13.37,.202)
bandas=((-3.,-3.),(0.,-.44),(8.04,8.47),(9.51,10.88))
# Ábside real, conservando el contorno incluso en las transiciones casi rectas.
ab=q[4:]
lamina(ab,.811,7.96,arenisca)
lamina(ab,-2.81,.84,costra)
eje=Vector((20.11836,6.24651))
def radial(grados,d=4.529):
    v=Vector((cos(radians(grados)),sin(radians(grados))))
    a=eje+v*d
    return XY(a,a+Vector((-v.y,v.x)))
def arco_horiz(h,H,d,c):
    contour=[eje+(v-eje)*d for v in ab]
    lamina(contour,h,H,c)
arco_horiz(.803,1.06,1.025,canteria)
arco_horiz(4.44,4.545,1.024,tono)
arco_horiz(7.84,8.014,1.066,tono)
for a,b in zip(ab,ab[1:]):
    fn=XY(b,a);w=(b-a).length
    sillares(fn,w,1.08,7.69,0,.4,arenisca)
    canes(fn,w,7.95,.503)
    u,v=eje+(a-eje)*1.092,eje+(b-eje)*1.092
    faldon([(*u,8.04),(*v,8.04),(*eje,9.51)],teja)
    for k in range(round(w/.17)):
        p=u.lerp(v,k/round(w/.17))
        M.cyl((*p,8.08),(*eje,9.525),.071,variacion(teja,.83,1.29),'Teja',6,.032)
faldon([(*ab[-1],8.0),(*ab[0],8.0),(*eje,9.49)],teja)
for grados in [-78,-25,25,78]:
    fn=radial(grados)
    M.box(-.237,.237,-.226,.17,-1.62,1.06,tono,mapper=fn)
    for h,H,rad in [(1.02,1.23,.243),(1.23,7.70,.139),(4.414,4.58,.18),(7.495,7.78,.208)]:
        M.cyl((0,-.076,h),(0,-.076,H),rad,variacion(oro),'Piedra',12,mapper=fn)
for grados in [0,-51,51]:
    fn=radial(grados)
    ventana(fn,0,4.492,.638)
    M.box(-.107,.107,-.193,-.048,3.44,4.48,metal,'Metal',fn)
bandas=((-2.,-2.),(0.,-.14),(20.985,21.55),(22.105,23.14))
# 0395. Torre exenta al norte apoyada en sus cuatro vértices catastrales.
lamina(T,-2.427,11.913,tono)
centro=sum(T,Vector((0.,0.)))*.25
def imposta(z0,z1,d):
    lamina([v+(v-centro).normalized()*d for v in T],z0,z1,canteria)
for z0,z1,d in [(6.89,7.04,.214),(20.774,20.957,.329)]:imposta(z0,z1,d)
for idx in range(4):
    a=T[idx];b=T[idx-1];w=(b-a).length;fn=XY(a,b)
    for x in [0,w-.68]:
        for h,H,off in [(-1.34,6.952,-.25),(6.937,13.95,-.165),(13.96,20.77,-.052)]:
            M.box(x,x+.68,off,.36,h,H,variacion(tono),mapper=fn)
    if idx==0:
        sillares(fn,w,-.53,11.866,0,.365,tono)
        M.box(w/2-.49,w/2+.49,-.246,.028,-1.,6.923,costra,mapper=fn)
        M.box(w/2-.114,w/2+.114,-.275,-.177,2.51,4.169,metal,'Metal',fn)
        M.pipe([(w/2-.37,-.286,.1),(w/2-.37,-.286,2.61),(w/2-.06,-.286,2.61)],.019,metal,mapper=fn)
    centros=[w*.327,w*.673]
    for u,v in [(-.1,centros[0]-.755),(centros[0]+.755,centros[1]-.755),(centros[1]+.755,w+.1)]:
        M.box(u,v,-.213,.247,13.754,13.94,tono,mapper=fn)
    luces(fn,centros,.755,11.885,13.837,15.716,w,0,.627,tono)
    luces(fn,centros,.86,15.678,18.48,20.811,w,0,.627,tono)
    for x in centros:
        for z,rad in [(13.837,.755),(18.48,.86)]:
            moldura(x,z-.047,z,rad,rad,.176,-.081,.249,cal if z<15 else tono,fn,9)
        if idx==0:campana(fn,x,.381,12.337,.534)
        columna(fn,x,.389,15.674,18.215,.127,oro)
        # Parteluz y dos arquillos independientes.
        for side in (-1,1):
            u=x+side*.4
            M.plate([(u-.42,18.176),(u-.324,18.176),(u-.30,18.343),(u-.166,18.458),(u+.166,18.458),(u+.3,18.343),(u+.328,18.176),(u+.417,18.176),(u+.417,18.63),(u-.42,18.63)],.203,.603,cal,mapper=fn)
        arco(x,18.59,18.65,.85,.66,.201,.607,variacion(cal),mapper=fn,n=12)
    # Tejado a cuatro aguas.
    u=a+(a-centro).normalized()*.339;v=b+(b-centro).normalized()*.339
    faldon([(*u,20.985),(*v,20.985),(*centro,22.052)],teja)
    for j in range(41):
        p=u.lerp(v,j/41)
        M.cyl((*p,21.03),(*centro,22.105),.085,variacion(teja,.60,1.15),'Teja',6,.037)
M.cyl((*centro,22),(*centro,25.137),.026,metal)
for z,w in [(22.37,.376),(23.16,.52)]:
    M.cyl((centro.x,centro.y-w,z),(centro.x,centro.y+w,z),.029,metal)
bandas=((-2.,-2.),(.28,.28),(4.451,4.96),(5.39,6.18))
# 0396. Pórtico abierto al sur. Al oeste el largo frente ciego contiene un arco.
lamina(G,-2.4,.28,costra)
for a,b in [(G[5],G[4]),(G[1],G[0])]:
    fn=XY(a,b);w=(b-a).length
    este=a==G[5]
    x=w*.515 if este else w*.281
    h=2.53 if este else 3.08
    R=1.145 if este else .862
    luces(fn,[x],R,.21,h,4.438,w,0,.616,canteria)
    moldura(x,.25,h,R,R,.189,-.147,.13,tono,fn)
    for j in range(13):
        d=(j-6)*R/6.4
        M.cyl((x+d,.32,.265),(x+d,.32,h+sqrt(max(0,R**2-d**2))),.022,metal,mapper=fn)
    M.box(x-R,x+R,.321,.389,2.156,2.205,metal,'Metal',fn)
    if este:
        M.plate([(0,4.32),(w,4.32),(w,5.29)],0,.597,canteria,mapper=fn)
    else:
        for u,v in [(0,x-R-.14),(x+R+.14,w)]:M.box(u,v,-.045,.139,-1.74,2.35,costra,mapper=fn)
        for u,v in [(0,x-R-.14),(x+R+.14,w)]:M.box(u,v,-.045,.139,2.32,2.41,tono,mapper=fn)
        # Evitar cegar el vano por el que se lee el portón.
M.plate([(-4.04,.267),(-.17,.267),(-.17,5.24),(-4.04,4.43)],11.41,11.88,canteria)
fn=XY(G[0],G[5]);w=(G[5]-G[0]).length
width=w/4
centros=[width*(k+.5)+side*1.093 for k in range(4) for side in [-1,1]]
luces(fn,centros,1.005,2.74,2.96,4.397,w,0,.545,cal)
for k in range(5):
    u=width*k
    M.box(max(.018,u-.392),min(w-.017,u+.392),-.17,.541,-1.61,4.196,variacion(tono),mapper=fn)
    M.box(max(-.02,u-.451),min(w+.02,u+.451),-.205,.593,2.813,2.92,canteria,mapper=fn)
for k in range(4):
    u=width*k
    M.box(u+.256,u+width-.26,.01,.587,.145,1.22,tono,mapper=fn)
    M.box(u+.243,u+width-.246,-.076,.65,1.192,1.324,cal,mapper=fn)
    columna(fn,u+width*.50,.264,1.314,2.841,.156,cal)
    M.box(u+width*.50-.37,u+width*.50+.37,-.084,.609,2.736,2.941,cal,mapper=fn)
for x in centros:
    moldura(x,2.84,2.96,1.005,1.005,.168,-.075,.142,canteria,fn,9)
canes(fn,w,4.38,.437)
M.pipe([(.1,-.206,3.04),(.78,-.236,3.78),(w*.61,-.243,3.53),(w-.18,-.21,3.12)],.018,metal,mapper=fn)
faldon([(-4.31,-4.75,4.451),(18.46,-4.39,4.451),(18.24,.03,5.39),(-.024,.015,5.39)],teja,109)
faldon([(-4.31,-4.75,4.451),(-4.39,12.05,4.451),(-.126,12.043,5.39),(-.024,.015,5.39)],teja,82)
# Las escaleras requieren un levantamiento específico. El MDT no permite contar peldaños.
bandas=()
floor(s,l,(-80,53),49)
def vista(x,y,u,v,z,lente):
    return camera(s,l,marco((x,y,piso(x,y)+1.65)),marco((u,v,z)),lente)
sur=vista(-19,-11,2,1.9,5.6,22)
sur.name='Suroeste · lectura del pórtico · 1,65 m sobre el MDT'
subida=camera(s,l,(-60.07,39.87,ground(-60.07,39.87)+1.65),(-73.22,55.25,116.3),16)
subida.name='Referencia del eje de la Subida · 1,65 m sobre el MDT'
este=vista(46,4.25,18.2,9.18,9.34,30)
este.name='Cabecera · lectura de la silueta · 1,65 m sobre el MDT'
s.cycles.max_bounces=2
# El resalte SO ya forma parte de la malla, solo se copian las cajas de pilastra y moldura.
pilar=(aqui.parent/'Subida'/'Pilar0396_estudio.json').read_bytes()
assert len(json.loads(pilar))==2 and all(len(h['puntos'])==4 for h in json.loads(pilar))
(aqui/'mobiliario_salvador.json').write_bytes(pilar)
write(s,M,{'origen':'EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).','referencia':M.reference,
    'sustituye_visual':[394,395,396],'mobiliario':'mobiliario_salvador.json','colision':'Se conservan las huellas de las tres partes y se acotan por separado la moldura y la pilastra sudoeste de 0396 para evitar que la cámara roce el resalte. Galería fuera del área jugable en este ensayo.',
    'largo_nave_sur_m':round((q[1]-q[0]).length,3),'frente_torre_m':round((T[3]-T[0]).length,3),
    'cota_local_cumbrera_torre_m':133.14,'limites':'Lectura exterior según fotografía. Cotas, cubierta, aparejos, materiales y arcadas provisionales. Caras ocultas simplificadas. Escalera y pasadizo pendientes de medición.'})
if os.getenv('RENDER'):
    for idx,cam in [('portico',sur),('subida',subida)]:
        s.camera=cam
        s.render.filepath=str(root/'Capturas'/('Salvador_'+idx+'.png'))
        bpy.ops.render.render(write_still=True)
