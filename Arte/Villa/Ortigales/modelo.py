"""Alfonso VI, Ortigales y el Vado. Modelo exterior a escala métrica.
Las fotografías orientan la lectura de los frentes. Las medidas esbeltas,
los acabados y los huecos sin fondo visible siguen pendientes de campo.
"""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent))
from taller_villa import *
F=read(aqui/'Casas.json')
accesos=read(aqui/'Accesos.json')
remates=read(aqui/'Remates.json')
taller.root=Path(os.environ.get('SALIDA',aqui.parent)).resolve()
taller.root.mkdir(exist_ok=True,parents=True)
s,c,l=setup('Alfonso VI · Plaza de Ortigales · El Vado')
ref='DGC Edificios y Direcciones 40227. Límites, dos imágenes exteriores de consulta. Vuelos LiDAR PNOA de 2025 y 2018. Sin contraste de campo.'
A,U,V=[Vector(F['marco'][k])for k in ('origen','u','v')]
def a_uv(p):
    t=Vector(p[:2])-A
    return t.dot(U),t.dot(V)
def a_xy(q):
    u,v,z=q
    return Vector((*(A+U*u+V*v),z))
suelos={'acera':('Árido lavado','b2a993'),'rampa':('Árido lavado','b1aa94'),
        'trasdos':('Mampostería clara','bfa989'),'interior':('Mampostería','ad987e'),
        'talud':('Mampostería','a69277'),'plataforma':('Firme claro','c6bfb4'),
        'planoVado':('Mampostería clara','958978')}
class Casas(Edificio):
    def finish(self,c):
        super().finish(c)
        # Juntas continuas en los encuentros con cambios de pendiente.
        for nombre,obj in zip(self.mesh,self.objs):
            if nombre=='Cal de pretil':
                mesh=obj.data
                uv=mesh.uv_layers.active
                assert len(mesh.vertices)%8==0
                for loop in mesh.loops:
                    i=loop.vertex_index
                    p=mesh.vertices[i].co+self.center
                    # Cada bloque aporta cuatro puntos de inicio y cuatro de final.
                    m=i%4;j=i-m
                    a=mesh.vertices[j].co.z+.29
                    b=mesh.vertices[j+2].co.z
                    assert b>a+.35
                    fase=(mesh.vertices[i].co.z-a)/(b-a)
                    uv.data[loop.index].uv=(a_uv(p)[0],1.26-fase)
                mesh.update()
                continue
            if nombre not in {'Árido lavado','Firme claro','Adoquín de Campo'}:continue
            mesh=obj.data
            uv=mesh.uv_layers.active
            for loop in mesh.loops:
                p=mesh.vertices[loop.vertex_index].co+self.center
                uv.data[loop.index].uv=a_uv(p)
            mesh.update()
M=Casas('Ortigales_ensayo',(63,67,65.34),ref)
B=M.box
metal=col('333430');gris=col('72706b');pizarra=col('665e55')
madera=col('66432e');sombra=col('272320');basal=col('a29479')
caliza=col('baac91');crema=col('eadfc6');zinc=col('8a8b87')
azulejo=col('a77460')
sales={'Ort1':('eadab5','a08773'),'Ort2':('efdfbb','9e8470'),
       'Ort3':('efe1bf','907d6f'),'Ort4':('f0e2c1','927e6e'),'Vado':('e8dfd0','af7054')}
for k,b in F['cuerpos'].items():
    cal,teja=map(col,sales[k])
    M.envelope(b['malla'],b['base'],cal,teja)
    del M.mesh['Piedra']
    p=b['cuerpo'];a,d,g=M.mesh.setdefault('Revoco',([],[],[]));n=len(a)
    a.extend(Vector(v)-M.center for v in p['puntos'])
    d.extend([[n+i for i in t]for t in p['caras']])
    g.extend([cal]*len(p['puntos']))

def tejadillo(x,X,Z,t):
    # Dos vuelos breves en el edificio transversal del Vado.
    a=x-.245;b=X+.245;v=.81 if t=='alta'else .605
    for p in (a+.12,b-.12):
        M.pipe([(p,.057,Z-.54),(p,v-.08,Z+.071),(p,.036,Z+.12)],.055,madera,'Madera',4)
        B(p-.05,p+.05,.012,.114,Z-.61,Z+.125,madera,'Madera')
    B(a,b,.05,.16,Z+.032,Z+.134,madera,'Madera')
    def cerca(u):return [(u,.0,Z+.257),(u,v,Z+.086),(u,v,Z+.011),(u,0,Z+.182)]
    M.prism(cerca(a),cerca(b),madera,'Madera')
    n=round((b-a)/.176)
    for j in range(n):
        p=a+(b-a)*(j+.5)/n
        M.cyl((p,-.01,Z+.265),(p,v+.056,Z+.086),.079,scale(azulejo,M.r.uniform(.78,1.28)),'Teja',8,r2=.093)

def vano(t,x,z,w,h,d):
    a=x-w/2;b=x+w/2;Z=z+h;p=-d+.029
    umbral=t in ('alta','doble','entrada','portal')
    # El fondo forma parte de la malla de pared. No se suponen interiores.
    B(a+.002,b-.002,-d+.002,p-.005,z+.004,Z-.004,sombra if umbral else col('41433f'),'Cristal')
    if t=='ranura':return
    if umbral:
        B(a-.053,b+.053,-d+.004,.081,z-.086,z+.012,col('a69074'),'Piedra')
        if t in ('doble','alta'):tejadillo(a,b,Z,t)
        if t=='doble':
            B(x-.109,x+.109,-.016,.093,Z+.417,Z+.531,gris,'Metal')
            M.cyl((x,.093,Z+.467),(x,.114,Z+.467),.039,crema,'Cristal',9)
            for j in range(2):
                u=a+.027+j*(w-.054)*.5;X=u+(w-.054)*.5
                B(u+.005,X-.004,p-.003,p+.053,z+.02,Z-.049,madera,'Madera')
                for i in range(2):
                    q=u+.083+i*(X-u-.13)/2
                    for y,Y in [(z+.135,z+.893),(z+1.063,Z-.195)]:
                        B(q,q+.308,p+.05,p+.074,y,Y,scale(madera,1.54),'Madera')
                        B(q+.019,q+.289,p+.071,p+.082,y+.028,Y-.025,scale(madera,1.076),'Madera')
            M.cyl((x+.08,p+.051,z+1.1),(x+.08,p+.113,z+1.1),.035,col('a1885c'),res=6)
        elif t=='entrada'and x>6:
            # Segundo hueco oscuro sin hoja visible en la referencia.
            B(a,b,p,.015,z+.01,z+.063,metal,'Metal')
            return
        else:
            B(a+.042,b-.042,p-.004,p+.046,z+.027,Z-.039,col('393634' if t=='entrada'else'543c2e'),'Madera')
            for j in range(4):
                v=z+.32+j*(h-.43)*.226
                B(a+.22,b-.213,p+.043,p+.052,v,v+.234,col('262721'),'Cristal')
            B(a+.073,a+.092,p+.032,p+.088,z+.95,z+1.091,gris,'Metal')
    else:
        madera_fina=col('a0753d') if t=='miel'else scale(madera,.67)
        B(a-.038,b+.038,-d+.011,.053,z-.056,z+.003,scale(caliza,.92))
        if t=='persiana':
            for j in range(13):
                y=z+.461+j*.052
                B(a+.034,b-.034,p-.017,p+.021,y,y+.048,
                    scale(col('674242'),M.r.uniform(.71,1.05)),'Madera')
        elif t=='miel':
            B(a+.028,b-.028,p+.002,p+.048,Z-.295,Z-.022,madera_fina,'Madera')
        elif t not in ('estrecha','baja'):
            B(x-.017,x+.017,p-.004,p+.04,z+.032,Z-.034,madera_fina,'Madera')
        if t in ('persiana','reja'):
            for j in range(7):
                y=z+.071+j*(h-.13)/6
                B(a+.009,b-.009,-.058,-.04,y,y+.015,metal,'Metal')
            B(x-.008,x+.008,-.064,-.042,z+.008,Z-.018,metal,'Metal')
    tinte=metal if umbral else madera_fina
    for u in (a+.004,b-.048):
        B(u,u+.044,p-.018,p+.055,z+.013,Z-.012,tinte,'Madera')
    B(a+.002,b-.002,p-.019,p+.057,Z-.061,Z-.004,tinte,'Madera')

def extremos(k,b):
    # Aristas de la intersección de los faldones. Solo se rematan las
    # limatesas comunes a dos planos y las cumbreras, nunca las diagonales.
    m=b['malla']
    lados=set()
    for f in m['tri']:
        for i,j in zip(f,f[1:]+f[:1]):
            if (j,i) in lados:
                def planos(a):
                    p=m['puntos'][a]
                    u,v=a_uv(p)
                    return {j for j,(x,y,z)in enumerate(b['planos'])if abs(x*u+y*v+z-p[2])<.001}
                if len(planos(i)&planos(j))<2:continue
                M.cyl(m['puntos'][i],m['puntos'][j],.094,scale(col(sales[k][1]),.91),'Teja',8,mapper=Vector)
            lados.add((i,j))
def cornisa(f,b,k,edge):
    def z(x):
        u,v=a_uv(f.map((x,0,0)))
        return min(a*u+c*v+d for a,c,d in b['planos'])
    teja=col(sales[k][1])
    if k!='Vado' and edge not in ('calle','patio'):
        if (k,edge) in {('Ort1','oeste'),('Ort3','oeste')}:return
        m=b['planos']
        h=lambda x:sum(r*(1 if i==2 else a_uv(f.map((x,0,0)))[i]) for i,r in enumerate([i-j for i,j in zip(*m)]))
        g=h(0)/(h(0)-h(f.w))*f.w
        for a,t in [(0,g),(g,f.w)]:
            M.plate([(a,z(a)-.116),(t,z(t)-.116),(t,z(t)+.024),(a,z(a)+.024)],-.007,.125,scale(crema,.89),'Revoco')
        return
    if edge=='esquina':return
    L=.227 if k=='Vado'else .243
    def perfil(x):
        t=z(x)
        return [(x,d,t+h)for d,h in [(-.014,.002),(L,-.091),(L,-.194),(-.014,-.122)]]
    M.prism(perfil(0),perfil(f.w),teja,'Teja')
    M.plate([(0,z(0)-.12),(f.w,z(f.w)-.12),(f.w,z(f.w)-.236),(0,z(0)-.236)],-.008,.151,scale(crema,.79),'Revoco')
    M.cyl((0,L,z(0)-.153),(f.w,L,z(f.w)-.153),.064,zinc,'Metal',8)
    if k=='Vado' and edge not in ('alfonso','norte'):return
    for x in ([.189,f.w-.174] if k in ('Ort3','Vado','Ort1')else [f.w-.154]):
        t=z(x)-.15
        M.pipe([(x,L,t),(x,L,t-.171),(x,.086,t-.396),(x,.086,b['base']+.14)],.052,zinc)
        for j in range(3):
            h=t-.57-j*2.569
            M.cyl((x,.081,h),(x,.081,h+.05),.06,gris)
for k,b in F['cuerpos'].items():
    extremos(k,b)
    for edge,(pt,huecos)in b['frentes'].items():
        f=Paño(M,pt)
        cornisa(f,b,k,edge)
        for t in huecos:vano(*t)
        if k=='Vado' and edge=='alfonso':
            # Conducto de la esquina que se ve desde el portal doble.
            x=.388;z=77.93
            M.cyl((x,.127,66.1),(x,.127,z),.084,zinc,res=10)
            for h in [70.15,73.68,76.66,77.78,77.895]:
                M.cyl((x,.127,h),(x,.127,h+.046),.112,gris)
        if k=='Ort4'and edge=='calle':
            B(.398,.493,-.007,.08,76.32,76.434,metal,'Metal')
            M.cyl((.445,.065,76.382),(.445,.18,76.362),.048,zinc,'Metal',8)
M.map=a_xy

def chimenea(t):
    x=t['u'];v=t['v'];a=t['ancho']*.431;b=t['fondo']*.388;h=t['cima']
    # Un cuerpo de cal y dos placas separadas con huecos para el tiro.
    B(x-a,x+a,v-b,v+b,t['apoyo']-.38,h-.28,scale(crema,.92),'Revoco')
    for nivel,lado,grosor in [(h-.427,.045,.093),(h-.308,.063,.078),(h-.092,.066,.092)]:
        B(x-a-lado,x+a+lado,v-b-lado,v+b+lado,nivel,nivel+grosor,gris)
    for i in range(t['grupos']+1):
        u=x+(a-.052)*(2*i/t['grupos']-1)
        for j in range(3):
            y=v+(b-.062)*(j-1)
            B(u-.053,u+.053,y-.06,y+.06,h-.241,h-.083,pizarra)
    if t['grupos']==2:
        B(x-.077,x+.077,v-b-.006,v+b+.006,t['apoyo']-.166,h-.425,scale(crema,.66),'Revoco')
for t in remates['chimeneas']:chimenea(t)
def farola(t):
    u,v,z=t['uvz'];altura=t['alto'];g=altura/3.15
    anillos=[(-.112,.125),(.118,.131),(.151,.111),(.174,.132),(.201,.132),(.254,.102),
       (.907,.071),(.956,.115),(.999,.088),(1.028,.105),(1.064,.109),(1.122,.069),(1.17,.071),
       (2.324,.052),(2.354,.064),(2.419,.061),(2.442,.105),(2.491,.082),(2.562,.083)]
    for (a,r),(b,R)in zip(anillos,anillos[1:]):
        M.cyl((u,v,z+a*g),(u,v,z+b*g),r,metal,'Metal',10,r2=R)
    def corona(y,r):return [(u+a*r,v+b*r,z+y*g)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    q=corona(2.556,.102);Q=corona(2.914,.182)
    M.prism(q,Q,col('bac2b9'),'Cristal')
    for a,b in zip(q,Q):M.cyl(a,b,.012,metal,res=5)
    for a,r,b,R in [(2.525,.136,2.567,.134),(2.906,.201,2.936,.203),(2.936,.203,3.083,.029)]:
        M.prism(corona(a,r),corona(b,R),metal,'Metal')
    M.cyl((u,v,z+3.073*g),(u,v,z+3.15*g),.045,metal,res=7,r2=.024)
    for x in [-1,1]:
        M.pipe([(u,v,z+2.4*g),(u+x*.127,v,z+2.496*g),(u+x*.125,v,z+2.55*g)],.012,metal,res=5)
for t in remates['farolas']:farola(t)

def puente(p):
    u=p['u'];r=p['ancho']/2;l=p['rasante'];pisos=p['mesetas']
    largo=p['id']=='AV03'
    for i,(v,V,z) in enumerate(pisos):
        # Cierre de la última junta hasta el plano oblicuo de cada frente.
        if i==len(pisos)-1:
            V+=.095 if largo else .018
        B(u-r,u+r,v,V,z-.212,z-.035,scale(crema,.76 if largo else .59))
        B(u-r-.011,u+r+.011,v,V,z-.035,z+.002,azulejo,'Adoquín de Campo')
    for x in [u-r+.036,u+r-.036]:
        M.pipe([(x,v,z+.964)for v,z in l],.022,metal,res=6)
        M.pipe([(x,v,z+.813)for v,z in l],.012,metal,res=5)
        for (v,z),(V,h) in zip(l,l[1:]):
            n=max(1,round((V-v)/.138))
            for i in range(n):
                y=v+(V-v)*i/n
                H=z+(h-z)*i/n
                t=next((k for a,b,k in pisos if a-1.e-6<=y<=b+1.e-6),H)
                M.cyl((x,y,t-.014),(x,y,H+.97),.019 if i==0 else .009,metal,res=4)
    if largo:
        y=-4.91;z=p['umbral']
        B(u-.162,u+.162,y-.192,y+.192,68.25,z-.305,scale(crema,.719),'Revoco')
        B(u-.284,u+.284,y-.253,y+.253,z-.416,z-.299,basal)
        B(u-r,u+r,y-.225,y+.225,z-.333,z-.208,caliza)
        B(u-.12,u+.12,-11.814,-2.14,z-.328,z-.202,caliza)
for p in accesos['pasos']:puente(p)
def pretil(t,seg):
    if t=='cortado':return
    u,v,z,h,x,y,a,b=seg
    if t in ('caliza','enlucido','vuelta'):
        piedra=t=='caliza'
        r=.208 if piedra else .09
        def perfil(X,Y,Z,T,d,w):
            return [(X,Y-d,Z),(X,Y+d,Z),(X,Y+d,T-w),(X,Y-d,T-w)]
        g=.091 if piedra else .037
        M.prism(perfil(u,v,z-.29,h,r,g),perfil(x,y,a-.29,b,r,g),
                scale(caliza,.879) if piedra else col('ded0a9'),'Mampostería'if piedra else 'Cal de pretil')
        M.prism(perfil(u,v,h-g-.003,h,r+.029,0),perfil(x,y,b-g-.003,b,r+.029,0),scale(gris,1.215))
        if t!='vuelta':return
        # Enlucido con un pequeño pasamanos de tubo por encima de la tapa.
        M.pipe([(u,v,h-.017),(u,v,h+.209),(u+.037,v,h+.237),(x-.037,y,b+.237),(x,y,b+.209),(x,y,b-.018)],.0195,metal,res=6)
    else:
        M.cyl((u,v,h),(x,y,b),.024,metal,res=6)
        if t=='vado':
            for j in [0,.435]:
                M.cyl((u,v,h-j),(x,y,b-j),.019,metal,res=5)
            M.cyl((u,v,z-.093),(u,v,h+.031),.032,metal,res=5)
            M.cyl((x,y,a-.084),(x,y,b+.03),.032,metal,res=5)
            return
        M.cyl((u,v,z+.1),(x,y,a+.1),.019,metal,res=5)
        n=max(1,round(((x-u)**2+(y-v)**2)**.5/.151))
        for i in range(n):
            l=i/n;X=u+(x-u)*l;Y=v+(y-v)*l
            M.cyl((X,Y,z+(a-z)*l-.06),(X,Y,h+(b-h)*l+.012),.019 if i==0 else .01,metal,res=4)
        M.cyl((x,y,a-.06),(x,y,b+.011),.019,metal,res=4)
for m in accesos['muros']:
    for seg in m['segmentos']:pretil(m['tipo'],seg)
# La copia del pavimento conserva el trazado exacto y está separada unos
# milímetros del soporte común para evitar vibración en la proyección.
for k,datos in read(aqui/'Pavimentos.json').items():
    p=datos['puntos'];n=len(p)
    nombre,color=suelos[k]
    v,f,g=M.mesh.setdefault(nombre,([],[],[]));m=len(v)
    # En los cortes verticales la caja de cierre sigue la normal de la calle.
    if k in ('acera','rampa','plataforma'):desplaza=Vector((0,0,.009))
    else:desplaza=Vector((*(V*.009+U*.00017),.003))
    v.extend(Vector(pt)-M.center+desplaza*h for h in [-1.4,1]for pt in p)
    caras=[[i+m for i in reversed(t)]for t in datos['caras']]+[
       [i+m+n for i in t]for t in datos['caras']]+[[m+i,m+j,m+j+n,m+i+n]for i,j in datos['borde']]
    f.extend(caras)
    g.extend([col(color)]*(2*n))
# Embaldosado de la llegada a la puerta doble, apoyado en la misma
# superficie del Vado. Malla triangulada que respeta la inclinación local.
def entrada_vado():
    datos=read(aqui/'Pavimentos.json')['plataforma']
    xyz=[a_uv(p)+(p[2],)for p in datos['puntos']]
    def cota(u,v):
        # La interpolación en los triángulos evita dejar la pieza nivelada en vacío.
        for f in datos['caras']:
            a,b,c=[Vector(xyz[i]) for i in f]
            ab=b-a;ac=c-a
            l=(u-a.x)*ab.y-(v-a.y)*ab.x
            m=(u-a.x)*ac.y-(v-a.y)*ac.x
            q=ab.x*ac.y-ab.y*ac.x
            if min(m/q,-l/q,1-(m-l)/q)>=-.00002:return a.z+(m*ab.z-l*ac.z)/q
        raise ValueError((u,v))
    def tira(y):
        a=86.88-(y-.58)*.1224;b=89.34-(y-1.865)*.029
        x=[a+(b-a)*t/10 for t in range(11)]
        return [(u,y,cota(u,y)+.029)for u in x]
    h=tira(1.885)
    for j in range(1,11):
        g=tira(1.885+.279*j)
        for i in range(10):
            frente=[h[i],h[i+1],g[i+1],g[i]]
            M.prism([(u,y,z-.063)for u,y,z in frente],frente,azulejo,'Adoquín de Campo')
        h=g
entrada_vado()
estaciones={k:camara_ajustada(s,l,q,k)for k,q in F['camaras'].items()}
def vista(n,p,q,lente):
    cam=camera(s,l,a_xy(p),a_xy(q),lente)
    cam.name='Recorrido · '+n
    estaciones[n]=cam
vista('Bajo',(-.4,-12.49,66.94),(17.42,-12.46,69.798),23)
vista('Rampa',(44.27,-15.103,72.60),(54.6,-11.79,73.41),23)
vista('Detalle',(62.19,-14.905,75.31),(58.75,-10.71,75.124),25)
vista('General',(98,-59,104),(36,-7.31,70),41)
s.render.resolution_x=1440;s.render.resolution_y=810;s.render.threads=2
info=dict(sustituye_visual=[836,837,838],sobre_parte=[],origen=F['origen'],
    vano=sum(len(h)for b in F['cuerpos'].values()for _,h in b['frentes'].values()),
    estado='Provisional. Cinco volúmenes, 7 grupos de chimeneas, 3 farolas, 11 pasos y 3 vías a cotas diferentes.',
    limites='Faltan los alzados de patio, las zonas tapadas y la verificación de campo de muros, puertas, escaleras, barandas y acabados.',
    referencia=ref,control='Ortigales/Casas.json',aproximados=[
      'F0836-00-000','F0836-00-005','F0837-00-000','F0837-00-001','F0837-00-005',
      'F0838-00-000','F0838-00-001','F0838-00-002'])
suelo_estudio(s,aqui/'Barrio.json')
write(s,M,info)
if os.getenv('VISTAS'):
    s.render.resolution_x=800;s.render.resolution_y=450;s.render.resolution_percentage=100
    s.cycles.samples=int(os.getenv('MUESTRAS',5));s.render.threads=2
    for k,cam in estaciones.items():
        if os.getenv('TOMAS')and k not in os.getenv('TOMAS').split():continue
        s.camera=cam;s.render.filepath=str(taller.root/'Capturas'/(k+'.png'))
        bpy.ops.render.render(write_still=True)
