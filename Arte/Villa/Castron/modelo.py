"""Cuatro viviendas de la Plaza del Castrón. Los cuerpos son mediciones
independientes. Cada orientación tiene su propia imagen de referencia.
Las fotografías son de consulta, no se incorporan al archivo ni al juego.
"""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent))
from taller_villa import *
F=read(aqui/'Casas.json')
taller.root=Path(os.environ.get('SALIDA',aqui.parent)).resolve()
taller.root.mkdir(exist_ok=True,parents=True)
s,c,l=setup('Plaza del Castrón · Portales 1 a 4')
ref='DGC Edificios y Direcciones 40227, plaza del Castrón números 1 a 4. Dos imágenes exteriores sin copia. Huella catastral y cubiertas ajustadas al LiDAR PNOA de 2025. Alzados aproximados sin contraste de campo.'
suelos={'calzada':('Firme claro','b9b1a3'),'pasos':('Patio del ábside','c5b5a2'),'jardines':('Parterre','91924f'),'bordes':('Bordillo claro','a7a08d')}
class Viviendas(Edificio):
    def finish(self,c):
        super().finish(c)
        franjas=set(m[0]for m in suelos.values())
        a,_,b=map(Vector,F['cuerpos']['Impares']['marco'])
        u=(b-a).normalized()
        v=Vector((-u.y,u.x))
        for nombre,obj in zip(self.mesh,self.objs):
            if nombre not in franjas:continue
            mesh=obj.data
            uv=mesh.uv_layers.active
            for loop in mesh.loops:
                p=mesh.vertices[loop.vertex_index].co+self.center
                q=Vector((p.x,p.y))-a
                uv.data[loop.index].uv=(u.dot(q),v.dot(q))
            mesh.update()
M=Viviendas('Castron_ensayo',(-83,553,80),ref)
teja=col('ad7459');marco=col('ccb98f');faja=col('cfbf9e');metal=col('393833');cable=col('2b2826')
pizarra=col('575550');aluminio=col('e8e4de');azul=col('afc4ce')
costra=col('b69876');umbral=col('bfa982');tabica=col('a99577')
B=M.box
for k,b in F['cuerpos'].items():
    cal=col('eedfb7' if k=='Impares'else 'efdfb5')
    M.envelope(b['malla'],b['base'],cal,teja)
    del M.mesh['Piedra']
    p=b['cuerpo'];a,d,g=M.mesh.setdefault('Revoco',([],[],[]));n=len(a)
    a.extend(Vector(v)-M.center for v in p['puntos'])
    d.extend([[n+i for i in t]for t in p['caras']])
    g.extend([cal]*len(p['puntos']))
def bastidores(x,X,z,Z,d,forma):
    # Dos ventanas pareadas y un machón estrecho en el plano del frente.
    h=(x+X)*.5
    B(h-.123,h+.123,-d-.009,.021,z,Z,faja,'Revoco')
    for a,b in [(x+.016,h-.119),(h+.119,X-.016)]:
        postigo=forma=='postigos';maneta=forma=='cristal'
        pintura=azul if postigo else (col('514d45') if maneta else aluminio)
        fondo=col('404c53'if postigo else M.r.choice(['85939c','596369','6e7877','65737d']))
        B(a,b,-d+.002,-d+.021,z+.009,Z-.018,fondo,'Cristal')
        # Recercos interiores de los huecos. Contraventanas y carpinterías
        # tienen anchos distintos en la consulta del Catastro.
        for j in range(2):
            iz=a+j*.5*(b-a);dr=iz+.5*(b-a);w=.045 if postigo else .032
            C=scale(pintura,M.r.uniform(.78,1.023))
            for u in [iz,dr-w]:B(u,u+w,-d+.023,-d+.080,z+.021,Z-.025,C,'Madera'if postigo else 'Metal')
            for v in [z+.021,Z-.078]:B(iz+w,dr-w,-d+.023,-d+.078,v,v+.053,C,'Madera'if postigo else 'Metal')
            if postigo:
                # Lamas oblicuas de librillo. Los extremos no invaden el montante.
                n=24
                for m in range(n):
                    t=z+.079+(Z-z-.156)*(m+.5)/n
                    def canto(u):return [(u,-d+r,t+q)for r,q in [(.031,.023),(.047,.031),(.077,-.019),(.061,-.027)]]
                    M.prism(canto(iz+w+.001),canto(dr-w-.001),scale(C,M.r.uniform(.844,1.06)),'Madera')
            else:
                # Dos hojas correderas. Algunos huecos dejan ver estores claros.
                B(iz+w+.003,dr-w-.003,-d+.022,-d+.032,z+.079,Z-.080,scale(fondo,M.r.uniform(.83,1.213)),'Cristal')
                if maneta and j:
                    B(iz+.01,iz+.021,-d+.079,-d+.099,z+.551,z+.698,scale(metal,.55),'Metal')
def entrada(x,X,z,Z,d):
    B(x+.01,X-.01,-d+.003,-d+.037,z+.014,Z-.005,col('2a2824'),'Metal')
    B(x+.060,X-.060,-d+.036,-d+.059,z+.414,Z-.063,col('48555a'),'Cristal')
    for u in [x+.018,X-.075,(x+X)*.5-.026]:
        B(u,u+.053,-d+.033,-d+.103,z+.011,Z-.025,metal,'Metal')
    for q in [z+.013,z+.446,z+1.061,Z-.068]:
        B(x+.025,X-.025,-d+.076,-d+.116,q,q+.045,metal,'Metal')
    for j in range(12):
        u=x+.048+(j+.5)*(X-x-.096)/12
        B(u-.012,u+.012,-d+.055,-d+.083,z+.449,Z-.049,metal,'Metal')
    M.cyl(((x+X)*.5+.079,-.055,z+.906),((x+X)*.5+.079,-.055,z+1.175),.014,col('9a8b68'),res=6)
    for q in [z+.912,z+1.166]:
        M.cyl(((x+X)*.5+.079,-.112,q),((x+X)*.5+.079,-.052,q),.012,metal,res=6)
def vestir(f,b):
    for forma,t,z,w,h,d in b['frentes']['Plaza'][1]:
        x=t-w*.5;X=t+w*.5;Z=z+h
        portal=forma=='portal';a=.205 if portal else .155
        recercar(f,x,X,z,Z,d,marco,a,False,portal)
        if portal:
            entrada(x,X,z,Z,d)
            B(x-.039,X+.039,-d,.108,z-.093,z+.005,umbral)
        else:
            bastidores(x,X,z,Z,d,forma)
            B(x-a-.023,X+a+.023,-.037,.126,z-.108,z-.042,col('baa689'))
            B(x-a-.029,X+a+.029,-.021,.132,z-.06,z-.017,faja)
def acometida(f,b,k):
    odd=k=='Impares'
    def x(u):return u if odd else f.w-u
    def lineas(z,dip,prof,n,paso=.079):
        # Catenaria aproximada por tramos entre los apoyos visibles.
        for i in range(n):
            line=[]
            for a,r in [(0,6.301 if not odd else 1.676),(6.301 if not odd else 1.676,16.384),(16.384,f.w)]:
                for j in range(5):line.append((x(a+(r-a)*j/5),prof,z+paso*i-dip*sin(pi*j/5)))
            M.pipe(line+[(x(f.w),prof,z+i*paso)],.008 if i else .010,cable,res=5)
    lineas(84.695 if not odd else 84.722,.095,.151,4 if not odd else 7)
    lineas(82.929,.124,.053,1 if not odd else 3,.028)
    for u,z in ([(.312,84.63),(6.301,84.63)] if not odd else [(.703,84.62),(1.682,84.69)]):
        a=x(u)
        B(a-.051,a+.05,.003,.198,z,z+(.616 if odd else .411),pizarra,'Metal')
        for r in range(6 if odd else 4):M.cyl((a,.146,z+.058+.083*r),(a,.294,z+.058+.083*r),.022,col('9a8f7c'),res=6)
    for u in [(.53 if odd else 1.014),16.296,f.w-.49]:
        f.drain(x(u),78.113,87.745,.256,'d9c99c')
    if not odd:f.lamp(x(.625),83.19)
    for u in [9.71,26.057]if odd else[6.604,23.011]:
        d=x(u);z=82.181 if not odd else 81.922
        B(d-.131,d+.134,.011,.197,z-.204,z+.163,col('cfcbbe'),'Metal')
        B(d-.092,d+.097,.195,.213,z-.046,z+.094,col('9d9a8a'),'Metal')
        B(d-.168,d-.014,.019,.106,z-.542,z-.287,col('85877d'),'Metal')
        t=x(u+.43 if odd else u-.38)
        M.pipe([(d,.107,z-.202),(d,.107,z-.336),(t,.071,z-.336),(t,.071,84.837),(t+.097,.059,84.963),(t+.25,.091,84.825)],.019,cable,res=7)
    if odd:
        M.pipe([(.021,.071,81.72),(.125,.066,82.915),(.86,.062,83.17),(1.267,.067,84.57)],.014,pizarra,res=6)
        # Placa de calle aproximada. No se calca la imagen ni se adivina texto pequeño.
        B(.792,1.119,.004,.050,81.113,81.681,col('d8caba'))
        B(.812,1.098,.048,.057,81.138,81.654,col('e3ded2'))
        M.cyl((.951,.057,81.573),(.951,.065,81.573),.055,col('96433d'),res=9)
        for q in [81.457,81.276]:B(.851,1.061,.056,.063,q,q+.017,col('4f5763'))
def adornar(k,b):
    # La cumbrera y los extremos de limatesa proceden de los cuatro planos.
    a,mid,g=map(Vector,b['marco']);u=(g-a).normalized()
    v=Vector((u.y,-u.x))*b['orientacion']
    def cota(p):
        loc=Vector((p[0],p[1]))-a
        return min(r*(loc.dot(u)-16)+s*(loc.dot(v)+4)+h for r,s,h in b['planos'])
    M.map=Vector
    M.pipe(b['cumbrera'],.104,scale(teja,.76),'Teja',9)
    for j,q in enumerate([a,g]):
        lim=b['cumbrera'][j]
        i=('Lateral11'if k=='Impares'else'Lateral0')if not j else('Lateral0'if k=='Impares'else 'Lateral11')
        for end in b['frentes'][i][0]:
            p=Vector(end)
            M.cyl(lim,(*p,cota(p)),.077,scale(teja,1.031),'Teja',8)
    for s,t,w in ([(10.0,-3.6,90.816),(25.4,-3.7,90.71)] if k=='Impares'else [(26.0,-4,91.09)]):
        p=a+s*u+t*v
        M.cyl((*p,cota(p)-.07),(*p,w),.035,pizarra,res=7)
        M.cyl((*p,cota(p)-.039),(*p,cota(p)+.203),.127,teja,'Teja',8)
    z=b['altura_umbral']
    for nom,(xy,_)in b['frentes'].items():
        f=Paño(M,xy)
        # Zócalo de mampuesto con tapa clara. Conserva los quiebros DGC.
        frente=nom=='Plaza'
        f.bands(0,f.w,-.011,.036,76.21,z-.062,costra,'Mampostería')
        f.bands(0,f.w,-.021,.067,z-.062,z-.014,col('caba97'))
        def altura(x):return cota(f.map((x,0,0)))
        if frente:
            alero(f,altura,.24,.341,True,.197)
            vestir(f,b)
            acometida(f,b,k)
        elif nom in ('Lateral0','Lateral11'):
            alero(f,altura,.20,.327,False,.204)
            if (k=='Impares')==(nom=='Lateral11'):
                for j in range(4):f.wire((81.681 if k=='Impares'else 83.177)+j*.034,.062,.047+.009*j)
                if k=='Impares':
                    f.lamp(.499,81.71)
                    M.pipe([(f.w-.412,.042,81.171),(f.w-.27,.129,81.02),(f.w-.099,.102,81.214),(f.w-.017,.076,81.714)],.027,cable,res=6)
        else:
            # La planta trasera presenta retranqueos. Sin inferir ventanas ni remates.
            a1=altura(0);a2=altura(f.w)
            M.plate([(0,a1-.15),(f.w,a2-.15),(f.w,a2-.02),(0,a1-.02)],-.024,.097,teja,'Teja')
for k,b in F['cuerpos'].items():adornar(k,b)
def acceso():
    for pieza in read(aqui/'Piezas.json'):
        k=pieza['lado']
        f=Paño(M,F['cuerpos'][k]['frentes']['Plaza'][0])
        for u,i,v,z,r in pieza['gradas']:
            x=f.w-u if k=='Pares'else u
            B(x-r,x+r,i,v,z-.208,z-.042,tabica)
            B(x-r-.013,x+r+.013,i-.006,v+.019,z-.042,z+.002,scale(umbral,M.r.uniform(.911,1.083)))
acceso()
for k,datos in read(aqui/'Pavimento.json').items():
    # Cada pieza es un sólido cerrado. Sus vértices superiores siguen
    # la misma malla de triángulos que consulta el controlador a pie.
    nombre,color=suelos[k];p=datos['puntos'];n=len(p)
    caras=[f[::-1]for f in datos['caras']]+[[n+i for i in f]for f in datos['caras']]+[[i,j,j+n,i+n]for i,j in datos['borde']]
    v=[Vector((x,y,z+h))-M.center for h in [-.064,0]for x,y,z in p]
    M.mesh[nombre]=(v,caras,[col(color)]*len(v))
estaciones={k:camara_ajustada(s,l,q,k)for k,q in F['camaras'].items()}
camera(s,l,(-95,510.62,102.62),(-81.74,554.34,81.84),34)
s.render.resolution_x=1440;s.render.resolution_y=904;s.render.threads=2
info=dict(sustituye_visual=[434,435,436,437],sobre_parte=[],origen=F['origen'],vano=36,
   estado=F['estado'],limites=F['limites'],referencia=ref,control='Castron/Casas.json',
   aproximados=['F0434-00-006','F0435-00-001','F0436-00-000','F0437-00-006','F0434-00-005','F0436-00-001'],
   otros='Los dos últimos tramos son los testeros meridionales. Las posiciones de los remates sobre cubierta son indicativas según los ecos altos del vuelo de 2025. No se reconstruyen conductos o antenas sin observación.')
suelo_estudio(s,aqui/'Barrio.json')
write(s,M,info)
if os.getenv('VISTAS'):
    s.render.resolution_x=800;s.render.resolution_y=450;s.render.resolution_percentage=100
    s.cycles.samples=int(os.getenv('MUESTRAS',5));s.render.threads=2
    for k,cam in estaciones.items():
        s.camera=cam;s.render.filepath=str(taller.root/'Capturas'/(k+'.png'))
        bpy.ops.render.render(write_still=True)
