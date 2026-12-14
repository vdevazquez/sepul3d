"""Blender · lado par de la calle de Alfonso VI en Sepúlveda.
La cámara de cada numeración se reconstruye desde la documentación exterior.
Las caras tapadas y los interiores no se completan por repetición.
"""
import math,os,sys
from pathlib import Path
sys.dont_write_bytecode=True
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent))
from taller_villa import *
F=read(aqui/'Casas.json')
taller.root=Path(os.environ.get('SALIDA',aqui.parent)).resolve()
taller.root.mkdir(exist_ok=True,parents=True)
s,c,l=setup('Calle de Alfonso VI · frente par')
ref='Catastro 40227, Edificios y Direcciones. Tres fotografías de consulta. Vuelos LiDAR PNOA de 2025 y 2018. Sin contraste de campo.'
A,U,V=[Vector(F['marco'][k])for k in ('origen','u','v')]
def a_uv(p):
    t=Vector(p[:2])-A
    return t.dot(U),t.dot(V)
def a_xy(q):
    u,v,z=q
    return Vector((*(A+U*u+V*v),z))
class Pares(Edificio):
    def finish(self,c):
        super().finish(c)
        # Repetición métrica continua en los quiebros del firme.
        for nombre,obj in zip(self.mesh,self.objs):
            if nombre=='Enlucido de nave':
                m=obj.data
                for loop in m.loops:
                    p=m.vertices[loop.vertex_index].co+self.center
                    x,y=a_uv(p)
                    h=min(g*x+j*y+q for g,j,q in F['cuerpos']['Seis']['planos'])
                    z=(p.z-70.456)/max(1.,h-.09-70.456)
                    m.uv_layers.active.data[loop.index].uv=(x+y,5.84*(.136+.776*z))
                m.update()
                continue
            if nombre=='Peto de patio':
                m=obj.data
                for loop in m.loops:
                    i=loop.vertex_index
                    a=i-i%4
                    p=m.vertices[i].co+self.center
                    z=m.vertices[a+2].co.z+self.center.z
                    x,y=a_uv(p)
                    m.uv_layers.active.data[loop.index].uv=(x-y*.72,3.73-.276-z+p.z)
                m.update()
                continue
            if nombre not in {'Parterre','Árido lavado','Firme claro','Adoquín de Campo','Asfalto','Losa de borde'}:continue
            mesh=obj.data
            for loop in mesh.loops:
                p=mesh.vertices[loop.vertex_index].co+self.center
                mesh.uv_layers.active.data[loop.index].uv=a_uv(p)
            mesh.update()
M=Pares('Pares_ensayo',(48,41,70.1),ref)
B=M.box
metal=col('353635');oxido=col('55493d');cristal=col('374043');opaco=col('202120')
miel=col('a16a38');pardo=col('67472f');zinc=col('544e45');cobre=col('a98551')
moldura=col('c3a475');clara=col('d7c3a4');papel=col('e8e2d7')
sales={'Dos':('Mampostería clara','dfc9aa','a88466'),'Cuatro':('Mampostería clara','e4d9c1','a88762'),
        'Seis':('Enlucido de nave','d8c59d','a5775c')}
for k,b in F['cuerpos'].items():
    tipo,base,teja=sales[k];cal=col(base)
    M.envelope(b['malla'],b['base'],cal,col(teja))
    del M.mesh['Piedra']
    p=b['cuerpo'];a,d,g=M.mesh.setdefault(tipo,([],[],[]));n=len(a)
    a.extend(Vector(v)-M.center for v in p['puntos'])
    d.extend([[n+i for i in t]for t in p['caras']])
    g.extend([cal]*len(p['puntos']))
letras.update({'2':[14,17,1,6,8,16,31],'4':[2,6,10,18,31,2,2],'6':[6,8,16,30,17,17,14],
   'L':[16,16,16,16,16,16,31],'X':[17,17,10,4,10,17,17]})
def placa(f,numero,x,z,d):
    B(x-.077,x+.077,d,d+.023,z,z+.146,papel)
    escribir(f,str(numero),x,z+.028,d+.023,.062,.089,col('4c4a4b'))
def porton(f,x,X,z,Z,d,k):
    ancho=X-x;centro=(x+X)*.5
    # Dos hojas de tablas horizontales con un montante más oscuro, o portón de taller acristalado.
    a=-d+.035
    # Cerrar el canto del umbral sin invadir el pavimento adyacente.
    B(x-.037,X+.037,-d-.017,.071,z-.253,z+.004,col('afa497'),'Piedra')
    B(x-.042,X+.042,.064,.125,z-.262,z-.015,col('afa897'),'Piedra')
    if k=='madera':
        recercar(f,x,X,z,Z,d,scale(moldura,.98),.188,False,True)
        B(x+.006,X-.006,-d+.013,a+.005,z+.012,Z-.006,opaco,'Madera')
        for n in range(2):
            u=x+.01+n*ancho*.5;v=x+(n+1)*ancho*.5-.009
            for j in range(10):
                h=z+.026+(Z-z-.034)*j/10
                B(u,v,a,a+.041,h,h+(Z-z-.038)/10-.006,scale(pardo,M.r.uniform(.78,1.10)),'Madera')
            for j in [u,v-.052]:B(j,j+.052,a+.041,a+.067,z+.018,Z-.012,scale(pardo,.85),'Madera')
        B(centro+.069,centro+.226,a+.06,a+.097,z+1.013,z+1.053,metal,'Metal')
        return
    recercar(f,x,X,z,Z,d,col('b48966'),.164,True,True)
    h=z+1.027
    B(x+.011,X-.013,-d+.012,a,z+.006,Z-.008,opaco,'Metal')
    B(x+.041,X-.039,a,a+.011,h,Z-.218,cristal,'Cristal')
    for n in range(4):
        u=x+.009+n*ancho*.25;v=u+ancho*.25-.017
        # Remaches en el zócalo de chapa y el cerco.
        for j in [z+.086,h-.076]:
            for i in [u+.105,v-.067]:M.cyl((i,a+.033,j),(i,a+.06,j),.012,scale(zinc,.88),'Metal',5)
        B(u,v,a+.002,a+.037,z+.036,h,scale(col('484847'),.95+.061*n),'Metal')
        for d0 in [u+.061,v-.084]:
            B(d0,d0+.026,a+.035,a+.05,z+.036,h,scale(zinc,.733),'Metal')
        if n==1:
            B(v-.168,v-.078,a+.037,a+.061,h-.128,h+.173,metal,'Metal')
            B(v-.218,v-.068,a+.059,a+.09,h+.055,h+.089,zinc,'Metal')
        B(u,u+.046,a+.023,a+.077,z+.012,Z-.019,metal,'Metal')
    for i in range(19):
        u=x+.054+i*(ancho-.094)/18
        B(u-.014,u+.014,a+.014,a+.062,h,Z-.076,metal,'Metal')
    for j in [z+.041,h-.012,Z-.281,Z-.071]:B(x+.011,X-.011,a+.033,a+.079,j,j+.047,metal,'Metal')
    B(x-.181,X+.191,.034,.127,Z+.053,Z+.267,col('cfa460'),'Madera')
    placa(f,6,centro-.213,Z+.101,.127)
    # Disco de prohibición del vado en la jamba izquierda.
    r=x-.109;h=z+1.351
    B(r-.087,r+.092,.032,.064,h-.243,h+.117,col('d8ac49'),'Metal')
    M.cyl((r,.062,h),(r,.076,h),.106,col('a23329'),'Metal',18)
    M.cyl((r,.076,h),(r,.079,h),.087,col('36496b'),'Metal',18)
    M.cyl((r-.071,.082,h+.069),(r+.071,.082,h-.069),.012,col('a43725'),'Metal',5)
def arcada(f,x,X,z,Z,d):
    # Dos arcos rebajados, con retorno en profundidad y rejería a la sombra.
    r=(X-x)/2;o=(x+X)*.5
    h=Z-.27
    mat=col('b3a076')
    for j in [x-.133,X]:B(j,j+.133,-.02,.024,z-.143,h,mat)
    B(x-.128,X+.128,-.015,.035,z-.133,z,scale(mat,.98))
    for j in range(12):
        def radio(q,g):
            t=math.pi*q/12
            return (o+(r+g)*cos(t),h+(.27+g)*sin(t))
        M.plate([radio(j,0),radio(j+1,0),radio(j+1,.142),radio(j,.142)],-.032,.036,scale(mat,M.r.uniform(.9,1.07)))
    # El intradós se aloja en un rebaje cerrado.
    perfil=[(x,z),(X,z)]+[(o+r*cos(math.pi*i/14),h+.27*sin(math.pi*i/14))for i in range(15)]
    M.plate(perfil,-d+.008,-d+.019,opaco,'Cristal')
    for j in range(8):
        a=(j+.5)/8
        u=x+(X-x)*a
        B(u-.012,u+.012,-.066,-.042,z,h+.27*max(0,1-(2*a-1)**2)**.5,metal,'Metal')
    for j in [z+.094,h-.183]:B(x,X,-.062,-.031,j,j+.023,metal,'Metal')
def ventana(f,t,x,z,w,h,d):
    a=x-w/2;b=x+w/2;Z=z+h;p=-d+.026
    if t=='arcada':return arcada(f,a,b,z,Z,d)
    if t in ('madera','porton'):return porton(f,a,b,z,Z,d,t)
    if t=='portal':
        recercar(f,a,b,z,Z,d,moldura,.258,True,True)
        # Carpintería de cuarterones con hoja lateral más estrecha.
        B(a+.005,b-.005,p,p+.039,z+.023,Z-.018,pardo,'Madera')
        for i,j in [(a+.017,a+w*.316),(a+w*.317,b-.012)]:
            B(i,j,p+.035,p+.074,z+.024,Z-.018,miel,'Madera')
            for u,v in [(z+.121,z+.88),(z+1.,Z-.39),(Z-.31,Z-.081)]:
                n=1 if j-i<.43 else 2
                for m in range(n):
                    r=i+.054+m*(j-i-.108)/n;s=r+(j-i-.108)/n-.017
                    B(r,s,p+.074,p+.084,u,v,scale(pardo,1.13),'Madera')
                    B(r+.017,s-.017,p+.083,p+.112,u+.021,v-.022,scale(miel,1.26),'Madera')
        M.cyl((x-.093,p+.118,z+.947),(x-.093,p+.172,z+.947),.034,cobre,'Metal',8)
        placa(f,4,x,Z+.055,.038)
        u=b+.31
        B(u,u+.211,.012,.141,z+1.114,z+1.447,metal,'Metal')
        B(u-.016,u+.227,.005,.162,z+1.446,z+1.49,scale(metal,1.37),'Metal')
        B(u+.016,u+.188,.14,.149,z+1.358,z+1.412,oxido,'Metal')
        return
    if t=='persiana':
        recercar(f,a,b,z,Z,d,scale(moldura,1.125),.229)
        B(a+.012,b-.012,p,p+.028,z,Z,opaco,'Madera')
        for i in range(26):
            g=z+h*i/26
            B(a+.019,b-.019,p+.023,p+.048,g,g+h/26-.0045,scale(col('794f42'),M.r.uniform(.883,1.08)),'Madera')
        return
    if t=='respiradero':
        B(a+.012,b-.012,p,p+.034,z+.014,Z-.018,opaco,'Cristal')
        for j in [a+.011,b-.044]:B(j,j+.032,p+.032,p+.061,z+.009,Z-.014,oxido,'Madera')
        return
    assert t=='reja'
    B(a+.005,b-.005,p,p+.025,z+.018,Z-.016,opaco,'Cristal')
    for i in range(17):
        u=a+.027+i*(w-.054)/16
        B(u-.011,u+.011,-.049,-.009,z,Z,metal,'Metal')
    for u in [z+.011,Z-.052]:B(a,b,-.042,.016,u,u+.043,metal,'Metal')
    for u,v in [(a+.019,b-.019),(b-.019,a+.019)]:M.cyl((u,.01,z+.059),(v,.01,Z-.039),.019,scale(metal,1.44),'Metal',5)
    B(a-.055,b+.055,-.119,.061,z-.063,z+.007,col('afa390'))
def cornisa(f,b,k,edge):
    def z(x,d):
        u,v=a_uv(f.map((x,d,0)))
        return min(g*u+h*v+q for g,h,q in b['planos'])
    largo=.297 if k=='Cuatro'else .257 if k=='Dos'else .239
    teja=col(sales[k][2])
    if edge in ('patio','izquierda','derecha','bajo','alto','medianera','chaflan'):return
    def perfil(x):return [(x,d,z(x,d)+g)for d,g in [(-.012,-.092),(largo,-.098),(largo,0),(-.012,0)]]
    for i,j in zip(f.u,f.u[1:]):M.prism(perfil(i),perfil(j),teja,'Teja')
    central=(k=='Cuatro'and edge=='fachada')or(k=='Dos'and edge=='garaje')
    if edge=='fachada'and k=='Dos':
        M.pipe([(j,.043,z(j,.043)-.165)for j in f.u],.018,metal,res=5)
        for j in [.036,1.854,3.98,5.61,f.w-.052]:
            h=z(j,.043)-.165
            B(j-.024,j+.024,-.009,.069,h-.04,h+.044,oxido,'Metal')
        return
    if central:
        v=largo+.027
        M.pipe([(j,v,z(j,v)-.121)for j in f.u],.077,zinc,res=9)
        for t in ([f.w-.25,.083]if k=='Cuatro'else[f.w-.062]):
            h=z(t,v)-.103
            f.drain(t,70.663,h+.115,v,'4e463b')
    n=round(f.w/.20)
    for i in range(n):
        x=(i+.5)*f.w/n
        M.cyl((x,-.072,z(x,-.072)+.012),(x,largo+.035,z(x,largo+.035)+.007),
              .061,scale(teja,M.r.uniform(.78,1.22)),'Teja',7,r2=.074)
def lampara():
    # Luminaria mural y soporte de hierro con dos volutas.
    u=.421;t=76.279
    B(u-.056,u+.056,.004,.119,t-.426,t+.061,metal,'Metal')
    M.pipe([(u,.12,t-.157),(u,.563,t-.157),(u,.805,t-.017)],.023,metal,res=7)
    for j in range(2):
        pts=[]
        for i in range(16):
            g=i/15;r=.117*(1-g*.86)
            pts.append((u,.23+j*.221+r*sin(g*8.5),t-.259+r*cos(g*8.5)))
        M.pipe(pts,.011,metal,res=4)
    def base(v,r):return[(u+q*r,.805+w*r,t+v)for q,w in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    M.prism(base(-.032,.085),base(.059,.174),metal,'Metal')
    M.prism(base(.059,.154),base(.481,.247),col('bec5bc'),'Cristal')
    for a,b in zip(base(.059,.155),base(.49,.252)):M.cyl(a,b,.017,metal,res=5)
    M.prism(base(.47,.279),base(.526,.272),metal,'Metal')
    M.prism(base(.526,.27),base(.689,.041),metal,'Metal')
    M.cyl((u,.805,t+.677),(u,.805,t+.763),.038,metal,res=6,r2=.021)
def taller_seis(f):
    # Tipografía original para la parte legible del rótulo envejecido.
    escribir(f,'MUEBLES',6.26,73.222,.003,6.99,.593,col('948769'))
    u=1.008
    for z in [73.66,74.353]:B(u-.022,u+.022,0,.91,z,z+.034,zinc,'Metal')
    B(u-.079,u+.079,.041,.991,73.641,74.612,clara,'Metal')
    for n in [-1,1]:
        x=u+n*.079
        B(x-.004,x+.004,.078,.953,73.681,74.574,papel,'Metal')
    # Letras legibles de la banderola. Solo texto dibujado en el taller.
    def cartel():
        def girar(p):
            x,d,z=p
            return f.map((u-.086-d,.534+x,z))
        M.map=girar
        escribir(f,'FLEX',0,73.895,.011,.451,.091,col('9f5747'))
        B(-.438,.438,.009,.023,73.716,73.783,col('aeb255'),'Piedra')
        B(-.45,.45,.012,.029,73.675,73.692,metal,'Metal')
        M.map=f.map
    cartel()
    M.pipe([(.169,.192,73.66),(.169,.122,73.396),(.169,.122,70.06)],.043,zinc,res=8)
    f.wire(73.76,.167,.118)
for k,b in F['cuerpos'].items():
    for edge,(pt,h)in b['frentes'].items():
        f=Paño(M,pt)
        for j in h:ventana(f,*j)
        cornisa(f,b,k,edge)
        if k=='Cuatro' and edge=='fachada':
            esquina(f,.009,71.1,76.921,clara,1,.374)
            lampara();f.wire(76.636,.083,.167)
            M.pipe([(6.97,.013,77.009),(6.935,.025,76.541),(6.906,.028,75.667),(6.888,.036,74.096),(6.67,.077,74.075)],.013,metal,res=5)
        if k=='Dos' and edge=='garaje':
            # Boquilla ciega y ménsulas. No dejar el tubo en voladizo.
            for j in [.067,1.60,3.12,4.969,6.59]:
                u,v=a_uv(f.map((j,.272,0)))
                h=min(g*u+h*v+q for g,h,q in b['planos'])-.127
                B(j-.031,j+.031,-.015,.341,h-.074,h-.022,zinc,'Metal')
        if k=='Dos' and edge in ['fachada','garaje']:
            esquina(f,f.w-.006 if edge=='fachada'else .006,71.2,75.573,clara,-1 if edge=='fachada'else 1,.616)
        if k=='Seis'and edge=='rejas':taller_seis(f)
        if k=='Seis'and edge=='bajo':
            # Sujeción visible a la altura de la entrada trasera.
            B(1.09,1.197,-.024,.107,70.132,72.615,col('493e39'),'Madera')
            M.pipe([(.182,.218,70.129),(1.162,.081,71.609)],.053,oxido,'Madera',5)
        if k=='Seis'and edge=='chaflan':
            def arriba(s):
                x,y=a_uv(f.map((s,0,0)))
                return min(g*x+j*y+q for g,j,q in b['planos'])-.089
            h=f.w
            M.plate([(.016,73.587),(h-.021,73.587),(h-.021,arriba(h)),(.016,arriba(0))],-.031,.043,col('a39b8d'),'Revoco')
            M.plate([(.016,73.518),(h-.021,73.49),(h-.021,73.623),(.016,73.641)],-.011,.181,col('ae9b7a'))
            M.cyl((1.587,.203,73.548),(1.587,.253,73.535),.036,zinc,'Metal',8)
            M.cyl((1.587,.253,73.535),(1.587,.294,73.529),.032,papel,'Cristal',8)
M.map=a_xy
for n,dato in enumerate(F['chimeneas']):
    x,y,z=dato['uvz']
    r=.376 if not n else .292
    h=min(a*x+b*y+c for a,b,c in F['cuerpos']['Cuatro']['planos'])
    B(x-r,x+r,y-.295,y+.295,h-.25,z-.156,col('b5976e'),'Sillería fina')
    B(x-r-.057,x+r+.057,y-.352,y+.352,z-.167,z-.116,clara)
    for i in range(4):
        for j in range(2):
            u=x-r+.031+2*(r-.031)*i/3;v=y+(-.244 if not j else .244)
            B(u-.038,u+.038,v-.051,v+.051,z-.116,z-.032,scale(clara,.71))
    B(x-r-.066,x+r+.066,y-.351,y+.351,z-.036,z+.041,clara)
for k,b in F['cuerpos'].items():
    if len(b['planos'])<2:continue
    puntos=b['malla']['puntos']
    cresta=[]
    for p in puntos:
        u,v=a_uv(p)
        if sum(abs(g*u+h*v+q-p[2])<.0004 for g,h,q in b['planos'])==2:cresta.append(p)
    assert len(cresta)==2
    M.cyl(*cresta,.113,scale(col(sales[k][2]),.91),'Teja',9,mapper=Vector)
# Geometría auxiliar de la calle. El punto alto de cada sección queda al
# nivel del corte de textura. Se reserva una franja de margen en las caras enterradas.
obra=read(aqui/'Obra.json')
rozas=read(aqui/'Rozas.json')
for j,perfil in enumerate(obra['pretiles']):
    for e,t in zip(perfil,perfil[1:]):
        x,y,z,h,a,_=e;u,v,Z,H,b0,_=t
        d=Vector((u-x,v-y));d.normalize()
        def canto(x,y,z,h,a):
            r=-d.y*a*.5;s=d.x*a*.5
            return [(x-r,y-s,z),(x+r,y+s,z),(x+r,y+s,h),(x-r,y-s,h)]
        if j==7:
            # Zócalo visto de mampostería y fábrica encalada sobre la
            # diferencia de cotas entre la subida y el camino del hastial.
            i,jj=71.339+.064*(-y-28.843),71.339+.064*(-v-28.843)
            M.prism(canto(x,y,z,i,a+.033),canto(u,v,Z,jj,b0+.033),col('968568'),'Mampostería')
            M.prism(canto(x,y,i-.026,h-.025,a),canto(u,v,jj-.026,H-.025,b0),col('c8bda5'),'Revoco')
            M.prism(canto(x,y,h-.05,h,a+.032),canto(u,v,H-.05,H,b0+.032),col('ada592'),'Piedra')
        else:M.prism(canto(x,y,z,h,a),canto(u,v,Z,H,b0),scale(col('969184'),M.r.uniform(.949,1.055)),'Peto de patio')
# La pieza de acceso se apoya en el pretil y atraviesa el patio bajo.
# Los dos pasamanos de hierro se prolongan hasta cada lado del recercado.
x=obra['paso']['u'];r=.5*obra['paso']['ancho']
def escalera():
    moldes=obra['escalones']
    for i,(y,v,z)in enumerate(moldes):
        B(x-r,x+r,v,y,z-.256,z,col('baa68c'),'Adoquín de Campo')
        B(x-r-.013,x+r+.013,y-.054,y+.016,z-.055,z+.007,col('d8c8a9'),'Piedra')
    def plano(t):return [(t,v,z)for v,z in [(-25.173,72.133),(-25.173,72.35),(-26.728,72.592),(-26.728,72.355)]]
    M.prism(plano(x-r),plano(x+r),col('bab1a1'),'Árido lavado')
    for s in [x-r+.024,x+r-.024]:
        B(s-.074,s+.074,-27.722,-27.453,70.445,73.131,col('92856e'),'Mampostería')
        tramos=[(-25.127,72.282),(-25.385,72.383),(-26.653,72.581),(-27.607,73.194)]
        linea=[(s,-25.104,72.297),(s,-25.104,73.105),(s,-25.159,73.205)]+[(s,v,h+.913)for v,h in tramos[1:]]
        M.pipe(linea,.021,metal,res=7)
        for (u,z),(v,a)in zip(tramos,tramos[1:]):
            n=max(1,round(abs(u-v)/.162))
            for j in range(1,n+1):
                q=u+(v-u)*j/n;b=z+(a-z)*j/n
                M.cyl((s,q,b-.126),(s,q,b+.923),.018 if j==n else .011,metal,res=5)
escalera()
suelos={'acera':('Árido lavado','b6a997'),'bordillo':('Firme claro','c6b8a7'),
        'anteportal':('Firme claro','b6ada3'),'entrada':('Firme claro','b6ada3'),'porton':('Firme claro','c1b6a2'),
        'asfalto':('Asfalto','676967'),'asfalto2':('Asfalto','676967'),'prolongacion':('Árido lavado','b2a993')}
suelos['lateral']=('Árido lavado','b2a898')
for j,t in enumerate(('74813f','667c35','546a34')):suelos['mancha'+str(j)]=('Parterre',t)
for k,datos in read(aqui/'Pavimentos.json').items():
    p=datos['puntos'];n=len(p)
    nombre,color=suelos[k]
    v,f,g=M.mesh.setdefault(nombre,([],[],[]));m=len(v)
    # Capa en contacto con el firme común.
    sup=.036 if k.startswith('mancha') else .014 if k=='asfalto2'else .012
    v.extend(Vector(pt)-M.center+Vector((0,0,h))for h in [-.027,sup]for pt in p)
    caras=[[i+m for i in reversed(t)]for t in datos['caras']]+[
       [i+m+n for i in t]for t in datos['caras']]+[[m+i,m+j,m+j+n,m+i+n]for i,j in datos['borde']]
    f.extend(caras)
    g.extend([col(color)]*(2*n))
# Los cuatro tonales se alternan sobre los puntos estimados de las
# matas, no se registran como individuos localizados de vegetación.
def hierbas():
    import random
    r=random.Random(8781)
    for x,y,z,h in read(aqui/'Brotes.json'):
        t=r.uniform(-math.pi,math.pi)
        for j in range(2):
            a=t+j*1.927+r.uniform(-.45,.45);b=a-.76
            dx=.033*cos(a);dy=.033*sin(a)
            def trozo(l,v,g):
                w=x+cos(b)*g;q=y+sin(b)*g
                return [(w+dx*l,q+dy*l,z+v),(w-dx*l,q-dy*l,z+v),(w-dy*l*.32,q+dx*l*.32,z+v)]
            color=scale(col(r.choice(('686e31','677637','585a28','617c3d'))),r.uniform(.89,1.19))
            M.prism(trozo(1,-.013,.003),trozo(.176,h*r.uniform(.65,1.19)+.029,r.uniform(.008,.066)),color,'Parterre')
hierbas()
# Canaleta de recogida en la plataforma del garaje. Una rejilla fina y una base continua.
def canaleta():
    pts=rozas['canaleta']
    def borde(p,d=.121):
        x,y=a_uv(p);z=p[2]
        return[(x,y+l*d,z+h)for l,h in [(-1,-.027),(1,-.027),(1,.027),(-1,.027)]]
    for v,w in zip(pts,pts[1:]):
        M.prism(borde(v),borde(w),opaco,'Metal')
        x,y=a_uv(v);z=v[2]
        for j in [0,.061]:
            B(x+j,x+j+.017,y-.112,y+.112,z+.026,z+.034,col('796c5b'),'Metal')
    for v,w in zip(rozas['borde_via'],rozas['borde_via'][1:]):
        x,y=a_uv(v);X,Y=a_uv(w)
        def junta(x,y,z):return [(x,y+i,z+h)for i,h in [(0,.011),(0,.021),(.058,.021),(.058,.011)]]
        M.prism(junta(x,y,v[2]),junta(X,Y,w[2]),col('d7d1b6'),'Piedra')
canaleta()
# Contenedor observado junto a las rejas del 6. El vuelo devuelve una cúpula baja.
def contenedor():
    p=rozas['contenedor'];x,y=a_uv(p);z=p[2];r=.724
    verde=col('386348')
    M.cyl((x,y,z-.117),(x,y,z+1.106),r,verde,'Metal',22,r2=r*.982)
    M.cyl((x,y,z+1.052),(x,y,z+1.097),r+.024,scale(verde,1.13),'Metal',22)
    for i in range(6):
        def g(c):return (r*.982*cos(c*1.35/6),z+1.106+.706*sin(c*1.35/6))
        a,b=g(i);h,k=g(i+1)
        M.cyl((x,y,b),(x,y,k),a,verde,'Metal',22,r2=h)
    M.cyl((x,y,z+1.78),(x,y,z+1.861),.11,metal,'Metal',9)
    for j in [0,math.pi]:
        def p(dx,dy,h):return x+dx*cos(j)-dy*sin(j),y+dx*sin(j)+dy*cos(j),z+h
        M.cyl(p(-.55,0,1.386),p(-.735,0,1.386),.203,scale(verde,.77),'Metal',12)
        M.cyl(p(-.735,0,1.386),p(-.746,0,1.386),.164,opaco,'Metal',12)
contenedor()
# Poste, abrazaderas, cable corto y papelera en el testero del muro.
def servicios():
    punto=rozas['poste']
    x,y=a_uv(punto);z=punto[2]
    base=col('847d72')
    M.cyl((x,y,z-.134),(x,y,z+7.61),.139,base,'Madera',11,r2=.093)
    for j in [.18,.665,2.284,5.86]:
        M.cyl((x,y,z+j),(x,y,z+j+.036),.146-.0064*j,zinc,'Metal',9)
    M.pipe([(x+.098,y+.08,z+.021),(x+.145,y+.093,z+.81),(x+.091,y+.05,z+3.015),
            (x+.061,y+.061,z+6.037)],.019,metal,res=6)
    M.pipe([(x,y,z+5.895),(53.326,-27.745,79.495),(53.012,-27.396,79.764),(52.633,-27.136,75.695),(52.633,-27.399,75.621)],.016,metal,res=6)
    B(52.593,52.694,-27.45,-27.286,75.583,75.73,zinc,'Metal')
    x,y,z=53.032,-25.55,73.418
    M.cyl((x+.29,y,z),(x+.31,y,z+.806),.071,zinc,'Metal',7,r2=.075)
    M.cyl((x+.426,y,z+.024),(x+.426,y,z+.483),.166,col('5f6663'),'Metal',14,r2=.214)
    M.cyl((x+.426,y,z+.482),(x+.426,y,z+.491),.187,opaco,'Metal',14)
    B(x+.268,x+.56,y-.207,y+.212,z+.622,z+.661,col('787e7a'),'Metal')
servicios()
estaciones={k:camara_ajustada(s,l,q,k)for k,q in F['camaras'].items()}
def vista(n,p,q,lente):
    cam=camera(s,l,a_xy(p),a_xy(q),lente)
    cam.name='Recorrido · '+n
    estaciones[n]=cam
vista('DosYCuatro',(58.02,-18.54,74.92),(44.28,-28.43,74.751),27)
vista('General',(76,13,105),(34,-27.38,70),38)
vista('Cuenca',(10.7,-26.173,71.939),(9.05,-33.95,71.679),20.9)
vista('Rejas',(19.43,-19.94,72.40),(19.83,-28.30,72.963),22.2)
s.render.resolution_x=1440;s.render.resolution_y=810;s.render.threads=2
info=dict(sustituye_visual=[579,580,581,787],sobre_parte=[],origen=F['origen'],
    vano=sum(len(h)for b in F['cuerpos'].values()for _,h in b['frentes'].values()),
    estado='Provisional. Cuatro partes en tres cubiertas. Dos chimeneas, farol mural, contraventanas, accesos y portones.',
    limites='Faltan zonas traseras y partes tapadas. Se conserva el chaflán DGC en cubierta. Ensayo de retranqueo del portón 6. Rodadas, hierba y acabado del muro orientativos.',
    referencia=ref,control='Pares/Casas.json',aproximados=[
      'F0579-00-001','F0581-00-002','F0581-00-003','F0581-00-004',
      'F0787-00-002','F0787-00-003','F0787-00-004','F0787-00-005'])
suelo_estudio(s,aqui/'Barrio.json')
write(s,M,info)
if os.getenv('VISTAS'):
    s.render.resolution_x=800;s.render.resolution_y=450;s.render.resolution_percentage=100
    s.cycles.samples=int(os.getenv('MUESTRAS',5));s.render.threads=2
    for k,cam in estaciones.items():
        if os.getenv('TOMAS')and k not in os.getenv('TOMAS').split():continue
        s.camera=cam;s.render.filepath=str(taller.root/'Capturas'/(k+'.png'))
        bpy.ops.render.render(write_still=True)
