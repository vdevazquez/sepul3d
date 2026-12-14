"""Instrumentos de Blender para los alzados de Nuestra Señora de la Peña.
U sigue el frente del santuario hacia el ábside. V crece hacia el interior.
En cada paño la segunda coordenada es la salida de la cara hacia la calle.
"""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent))
from taller_villa import *
F=read(aqui/'Cubiertas.json')
P=read(aqui/'Muros.json')
fotos=read(aqui/'Camaras.json')
taller.root=Path(os.environ.get('SALIDA',aqui.parent)).resolve()
taller.root.mkdir(exist_ok=True,parents=True)
s,c,l=setup('Santuario de Nuestra Señora de la Peña · Sepúlveda')
ref='DGC Edificios y Direcciones 40227. Vuelo PNOA 2025 y comparación 2017. Lecturas de arquitectura en LaPena/Referencias.json y Camaras.json. Alzados de estudio, sin medición de campo.'
class Santuario(Edificio):
    def finish(self,c):
        super().finish(c)
        # Una única proyección en planta para los dos pavimentos. Impide que las
        # hiladas giren al cambiar la normal de los triángulos del suelo.
        fuente=read(aqui/'Cruz.json')
        angulo=fuente['lectura_foto']['giro_rad']-fuente['ajuste'][2]
        co,si=cos(angulo),sin(angulo)
        for obj in self.objs:
            if not (obj.name.endswith('Adoquín de Campo')or obj.name.endswith('Patio del ábside')):continue
            mesh=obj.data
            uv=mesh.uv_layers.active
            for loop in mesh.loops:
                x,y,z=mesh.vertices[loop.vertex_index].co+self.center
                u=(x-O)*ux+(y-N)*uy
                v=(x-O)*vx+(y-N)*vy
                uv.data[loop.index].uv=(u*co+v*si,-u*si+v*co)
            mesh.update()
M=Santuario('Pena_ensayo',(-84,515,78),ref)
mu='Sillería';fina='Sillería fina'
piedra=col('ceb08a');torreon=col('ab9984');marco=col('d7bc91')
cal=col('d7cdb5');teja=col('9d765d');sil=col('b99e79');ceniza=col('9c9081')
hierro=col('302e2c');pino=col('774321');nogal=col('543924');sombra=col('352a24')
forja=col('543d35');vidrio=col('323945')
B=M.box;D=M.cyl
(O,N),((ux,uy),(vx,vy))=F['origen_interno_m'],F['ejes']
def en(q):
    u,v,z=q
    return Vector((O+ux*u+vx*v,N+uy*u+vy*v,z))
def paño(a=(0,0),b=(1,0)):
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    w=math.hypot(dx,dy)
    dx/=w;dy/=w
    def mapa(q):
        t,d,z=q
        return en((x+t*dx+d*dy,y+t*dy-d*dx,z))
    M.map=mapa
    return w
def frente(v=0):
    paño((0,v),(1,v))
def variacion(tinte,a=.8,b=1.09):
    return scale(tinte,M.r.uniform(a,b))
def unir(etiqueta,vertices,caras,colores):
    v,f,t=M.mesh.setdefault(etiqueta,([],[],[]))
    n=len(v)
    v.extend(vertices)
    f.extend([[i+n for i in q]for q in caras])
    t.extend(colores)
def pared(nombre,fuera,dentro,tinte,tag=mu):
    m=P['muros'][nombre]
    a,b=m['extremos'][:2]
    def encuentro(x,y):
        if not nombre.startswith('torre'):return x
        # Unir a inglete, sin tapar la cara de la pared contigua.
        if x==a:return x-y
        if x==b:return x+y
        return x
    V=[M.map((encuentro(x,y),y,z))-M.center for y in [fuera,dentro] for x,z in m['puntos']]
    n=len(m['puntos'])
    caras=[q[::-1]for q in m['tri']]+[[n+i for i in q]for q in m['tri']]+[[a,b,b+n,a+n]for a,b in m['borde']]
    unir(tag,V,caras,[tinte]*n+[scale(tinte,.82)]*n)
def curva(tiras,tinte,tag):
    """Sólido a partir de secciones sucesivas de un mismo perfil."""
    n=len(tiras[0]);f=[list(reversed(range(n)))]
    for j in range(len(tiras)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            f.append([a,b,b+n,a+n])
    f.append([n*(len(tiras)-1)+i for i in range(n)])
    v=[M.map(q)-M.center for seccion in tiras for q in seccion]
    unir(tag,v,f,[tinte]*len(v))
def balaustre(x,d,perfil,tinte,tag='Piedra',res=12):
    curva([[(x+r*cos(tau*j/res),d+r*sin(tau*j/res),z)for j in range(res)]for z,r in perfil],tinte,tag)
def arco(x,d,z,r,h,perfil,tinte,tag='Piedra',n=24):
    curva([[(x+(r+w)*cos(pi*i/n),d+p,z+(h+w)*sin(pi*i/n))for w,p in perfil]for i in range(n+1)],tinte,tag)
def baqueton(x,d,z,r,h,grosor,tinte,tag='Piedra',n=24,res=6):
    arco(x,d,z,r,h,[(grosor*cos(tau*i/res),grosor*sin(tau*i/res))for i in range(res)],tinte,tag,n)
def dovelas(x,z,r,h,ancho,d0,d1,tinte,n=17,espacio=.003):
    for i in range(n):
        def cuña(a):
            def punto(t):return x+(r+t)*cos(a),z+(h+t)*sin(a)
            return [punto(0),punto(ancho)]
        A=cuña((i*pi+espacio)/n);C=cuña(((i+1)*pi-espacio)/n)
        M.plate(A+C[::-1],d0,d1+M.r.uniform(-.002,.003),variacion(tinte,.78,1.08))
def columna(x,d,a,b,r,tinte=marco,mini=False):
    """Perfil de fuste con basas, collarino y cesta. La talla solo se insinúa."""
    h=min(r*1.3,(b-a)*.22)
    B(x-r*1.49,x+r*1.49,d-r*1.49,d+r*1.49,a,a+.47*h,tinte)
    balaustre(x,d,[(a+.43*h,1.46*r),(a+.72*h,r*1.41),(a+.91*h,r),
        (b-1.6*h,r),(b-1.53*h,r*1.14),(b-1.4*h,r*1.17),(b-1.36*h,r),(b-.39*h,r*1.584)],tinte,res=8 if mini else 12)
    B(x-r*1.63,x+r*1.63,d-r*1.6,d+r*1.6,b-.44*h,b-.2*h,tinte)
    B(x-r*1.79,x+r*1.79,d-r*1.74,d+r*1.74,b-.24*h,b,tinte)
    if not mini:
        for i in range(5):
            a=i*pi*.25
            D((x+r*cos(a),d+r*sin(a),b-h*1.29),(x+1.57*r*cos(a),d+1.57*r*sin(a),b-h*.59),.095*r,variacion(tinte),'Piedra',5,r2=r*.33)
def cornisa(a,b,d,z,g=.14,tinte=marco):
    B(a,b,d-.052,d+g*.64,z-g,z,tinte)
    B(a-.022,b+.022,d-.08,d+g,z-g*.55,z+g*.068,scale(tinte,.93))
def dintel(x,d,z,r,gr=.147,tinte=marco):
    cornisa(x-r,x+r,d,z,gr,tinte)
def hilera(a,b,d,z,paso=.708):
    n=max(1,round((b-a)/paso))
    for j in range(n):
        x=a+(j+.5)*(b-a)/n
        perfil=[(d-.018,z-.311),(d+.088,z-.31),(d+.105,z-.275),(d+.113,z-.194),(d+.18,z-.115),(d+.277,z-.083),(d+.275,z),(d-.018,z)]
        M.prism([(v,p,h)for p,h in perfil for v in (x-.093,)],[(x+.093,p,h)for p,h in perfil],variacion(marco))
def techos():
    """Mantiene la triangulación de Cubiertas.json, incluidos los testeros y limas."""
    bases=dict(noroeste=68.9,coro=84.352,nave=87.676,abside=69,torre=101.135,
               noreste=69,este=69,arcada=81.023,portal=83.658,arcos=80.91,capilla=82.87)
    for k,j in F['cuerpos'].items():
        z=bases[k];t=torreon if k=='torre'else piedra
        cubierta=scale(teja,.78 if k in ('arcada','arcos','torre')else 1)
        M.envelope(j['malla'],z,t,cubierta)
        if k in ('arcada','arcos'):
            del M.mesh['Piedra']
            continue
        unir(fina if k in ('portal','arcada','arcos','coro')else mu,*M.mesh.pop('Piedra'))
    M.map=en
    # Faldón de la galería. El bajo cubierta conserva su pendiente en el zaguán.
    for k,x,y in [('arcada',0,7.144),('arcos',13.549,16.45)]:
        h=F['cuerpos'][k]['coeficientes'][0]
        def altura(a,b):return h[0]*a+h[1]*b+h[2]
        def perfil(a):
            return [(a,v,altura(a,v)-d)for v,d in [(0,.086),(5,.086),(5,.278),(0,.278)]]
        M.prism(perfil(x),perfil(y),nogal,'Madera')
        n=round((y-x)/.42)
        for i in range(n):
            a=x+(i+.5)*(y-x)/n
            D((a,.44,altura(a,.44)-.286),(a,5,altura(a,5)-.286),.096,variacion(nogal),'Madera',5)
        for i in range(n*2):
            a=x+(i+.5)*(y-x)/(n*2)
            D((a,.175,altura(a,.175)-.028),(a,-.147,altura(a,-.147)-.021),.061,variacion(teja),'Teja',7,r2=.074)
    # Piezas de borde para las caras visibles con bastante resolución.
    for k,x,y,v in [('nave',-.744,23.285,4.954),('capilla',16.454,25.733,0),
                     ('portal',7.132,13.553,0),('coro',-5.586,.02,.004),('torre',16.335,24.985,17.168)]:
        h=F['cuerpos'][k]['coeficientes']
        def altura(a,b):return min(du*a+dv*max(v,b)+q for du,dv,q in h)+.28*min(0,b-v)
        n=round((y-x)/.226);t=.303 if k=='nave'else .164
        def canto(a):return [(a,b,altura(a,b)-d)for b,d in [(v+.013,0),(v-t,0),(v-t,.109),(v+.013,.109)]]
        M.prism(canto(x),canto(y),teja,'Teja')
        for i in range(n):
            a=x+(i+.5)*(y-x)/n
            D((a,v+.062,altura(a,v+.062)-.003),(a,v-t-.052,altura(a,v-t-.052)-.004),.063,variacion(teja),'Teja',7,r2=.071)

def pavimentos():
    suelos=read(aqui/'Pavimento.json')
    for key,tag,tono,espesor in [
            ('paseo','Adoquín de Campo','988178',.069),
            ('patio','Patio del ábside','c9b29f',.073),
            ('cinta','Borde de cruz','c6ab86',.013),
            ('cruz','Cruz de la plaza','e3ddcf',.011)]:
        m=suelos[key]
        puntos=m['puntos'];n=len(puntos)
        caras=[f[::-1]for f in m['caras']]+[[n+i for i in f]for f in m['caras']]+[[a,b,b+n,a+n]for a,b in m['borde']]
        v=[en((x,y,z+h))-M.center for h in [-espesor,0]for x,y,z in puntos]
        unir(tag,v,caras,[col(tono)]*len(v))

