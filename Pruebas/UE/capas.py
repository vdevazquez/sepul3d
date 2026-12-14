"""Recortes de firme y prolongaciones de apoyo sobre LiDAR 2025.
Las piezas del firme se cortan por los planos de LiDAR. Ninguna crea colisión.
Solo se necesita Python estándar durante la regeneración externa de los datos.
"""
from functools import lru_cache
from math import floor, ceil, radians, sin, cos, hypot
import hashlib
import json
import random
import struct

def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))

def determinante(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def lados(p):
    return zip(p,p[1:]+p[:1])

def area(p):
    return .5*sum(a[0]*b[1]-b[0]*a[1] for a,b in lados(p))

def triangulos(p):
    p=list(p) if area(p)>0 else list(reversed(p))
    while len(p)>3:
        for i,b in enumerate(p):
            a,c=p[i-1],p[(i+1)%len(p)]
            if determinante(a,b,c)<1e-10: continue
            if any(min(determinante(a,b,r),determinante(b,c,r),determinante(c,a,r))>=-1e-10
                   for r in p if r not in (a,b,c)): continue
            yield [a,b,c]
            p.pop(i)
            break
        else: raise ValueError('Contorno no triangulable')
    yield p

def cortar(p,dx,dy,k):
    if not p: return []
    out=[]
    a=p[-1]
    d=a[0]*dx+a[1]*dy-k
    for b in p:
        e=b[0]*dx+b[1]*dy-k
        if (d>=0)!=(e>=0):
            t=d/(d-e)
            out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        if e>=0: out.append(b)
        a,d=b,e
    return out

@lru_cache(maxsize=1024)
def lineal(rgb):
    return bytes([round(255*v) for v in (x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
                for x in (((rgb>>i)&255)/255 for i in [16,8,0]))]+[255])

def vector(a,b):
    return tuple(v-u for u,v in zip(a,b))

def normal(a,b,c):
    x,y,z=vector(a,b)
    u,v,w=vector(a,c)
    n=(y*w-z*v,z*u-x*w,x*v-y*u)
    m=hypot(*n)
    return tuple(o/m for o in n) if m>1e-10 else None

class Capa:
    def __init__(self,id_capa,color):
        self.v=bytearray()
        self.t=bytearray()
        self.c=color
        self.id=id_capa
        self.limites=[[float('inf')]*3,[float('-inf')]*3]

    def cara(self,puntos,color,n=None):
        p=list(puntos)
        if len(p)<3: return
        if n is None:
            n=normal(*p[:3])
            if not n: return
        i=len(self.v)//36
        for xyz in p:
            self.v.extend(struct.pack('<8f',*xyz,*n,0,0))
            self.v.extend(lineal(color))
            for j,a in enumerate(xyz):
                if a<self.limites[0][j]: self.limites[0][j]=a
                if a>self.limites[1][j]: self.limites[1][j]=a
        for j in range(1,len(p)-1):
            if n[2]>.5 and abs(determinante(p[0],p[j],p[j+1]))<1e-10: continue
            self.t.extend(struct.pack('<3I',i,i+j,i+j+1))

    def dividir(self):
        # El motor descarta componentes enteros por su caja. Conservamos triángulos
        # y atributos bit a bit, sin simplificación ni cortes en las caras de borde.
        if self.id!=2003 or len(self.v)<30000*36:
            return [(self.v,self.t,None)]
        partes={}
        sector_previo=None
        vertice_previo=-1
        for tri in struct.iter_unpack('<3I',self.t):
            if tri[0]!=vertice_previo:
                x,y=struct.unpack_from('<2f',self.v,36*tri[0])
                sector_previo=(floor(x/16),floor(y/16))
                vertice_previo=tri[0]
            if sector_previo not in partes:
                partes[sector_previo]=(bytearray(),bytearray(),{})
            v,t,mapa=partes[sector_previo]
            indices=[]
            for i in tri:
                if i not in mapa:
                    mapa[i]=len(v)//36
                    v.extend(self.v[36*i:36*i+36])
                indices.append(mapa[i])
            t.extend(struct.pack('<3I',*indices))
        assert sum(len(t) for v,t,m in partes.values())==len(self.t)
        for v,t,mapa in partes.values():
            assert all(v[36*b:36*b+36]==self.v[36*a:36*a+36] for a,b in mapa.items())
        return [(v,t,k) for k,(v,t,m) in sorted(partes.items())]

    def exportar(self,ruta,nombre,elementos):
        secciones=self.dividir()
        buf=[]
        detalle=[]
        for v,t,k in secciones:
            nv,nt=len(v)//36,len(t)//12
            assert 0<nv<=500000 and 0<nt<=500000
            buf.append(struct.pack('<4I2f',self.id,nv,nt,self.c,.84,.06 if self.id==2003 else 0)+v+t)
            detalle.append(dict(celda_16m=k,vertices=nv,triangulos=nt))
        ficha=dict(parte=self.id,archivo=ruta.relative_to(ruta.parents[2]).as_posix(),
                   sha256=hashlib.sha256(ruta.read_bytes()).hexdigest(),
                   vertices=sum(g['vertices'] for g in detalle),triangulos=sum(g['triangulos'] for g in detalle),
                   materiales=[nombre]*len(detalle),elementos=elementos,minimo_ENU_m=self.limites[0],maximo_ENU_m=self.limites[1])
        if len(detalle)>1:ficha['sectores']=detalle
        return b''.join(buf),ficha

def altura(q,x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    r,c=floor(i),floor(j)
    assert 0<=r<610 and 0<=c<610
    v,u=i-r,j-c
    if u+v<=1:
        return (1-u-v)*q[r][c]+v*q[r+1][c]+u*q[r][c+1]
    return (u+v-1)*q[r+1][c+1]+(1-u)*q[r+1][c]+(1-v)*q[r][c+1]

# Patrón periódico de estudio, con celdas de Voronói recortadas en los mismos planos
# que el suelo. La modulación y la paleta son provisionales, sin dibujar tabicas nuevas.
du_piedra,dv_piedra=1.86/19,1.86/15
@lru_cache(maxsize=285)
def centro_piedra(k,r):
    azar=random.Random(1300+k+19*r)
    return (azar.random()-.5)*.81*du_piedra,(azar.random()-.5)*.79*dv_piedra

@lru_cache(maxsize=285)
def pieza(k,r):
    du,dv=du_piedra,dv_piedra
    x,y=centro_piedra(k,r)
    pol=[(-2*du,-2*dv),(2*du,-2*dv),(2*du,2*dv),(-2*du,2*dv)]
    for i in range(-2,3):
        for j in range(-2,3):
            if not (i or j):continue
            u,v=centro_piedra((k+i)%19,(r+j)%15)
            a,b=i*du+u-x,j*dv+v-y
            # 5 mm de retranqueo a ambos lados de la mediatriz.
            pol=cortar(pol,-a,-b,-a*x-b*y-(a*a+b*b)*.5+.005*hypot(a,b))
    assert len(pol)>=3
    esquinas=[]
    for a,b in lados(pol):
        for u in (.15,.85):esquinas.append((a[0]*(1-u)+b[0]*u,a[1]*(1-u)+b[1]*u))
    colores=[0x797065,0xa18b72,0x927c60,0x837b70,0x8c8274,0xbaa890,0x967f6d,0x9b9082]
    return esquinas,colores[(k*7+r*3+k*r*17+2*r*r)%len(colores)]

def empedrar(p,s,c):
    uv=[(s*x+c*y,-c*x+s*y) for x,y in p]
    du,dv=du_piedra,dv_piedra
    bordes=[(a[1]-b[1],b[0]-a[0],b[0]*a[1]-a[0]*b[1]) for a,b in lados(uv)]
    for r in range(floor(min(v for _,v in uv)/dv)-1,ceil(max(v for _,v in uv)/dv)+2):
        fila=cortar(cortar(uv,0,1,(r-1.6)*dv),0,-1,-(r+1.6)*dv)
        if len(fila)<3:continue
        for k in range(floor(min(u for u,_ in fila)/du)-1,ceil(max(u for u,_ in fila)/du)+2):
            pp,color=pieza(k%19,r%15)
            pol=[(k*du+u,r*dv+v) for u,v in pp]
            for a,b,h in bordes:
                if max(a*u+b*v for u,v in pol)<h:
                    pol=[]
                    break
                pol=cortar(pol,a,b,h)
                if len(pol)<3:break
            if len(pol)<3:continue
            redonda=[(s*u-c*v,c*u+s*v) for u,v in pol]
            if area(redonda)>1e-8: yield redonda,color

def sectores(arte):
    return [p for p in (arte/'Geometria'/'firmes.json',arte/'Subida'/'firme.json') if p.is_file()]

def firme(q,f):
    losa=f['tipo']=='losa_clara'
    portal=f['tipo']=='adoquin_azogue'
    empedrado=f['tipo']=='empedrado_irregular'
    capa=Capa(2003,0xbeb6a6 if losa else 0x686764)
    a=radians(f['azimut'])
    s,c=sin(a),cos(a)
    du,dv=(3.25/5,3.25/8) if losa else ((1.86/13,1.86/18) if portal else (1.86/10,1.86/17))
    cubierto=0
    baldosas=0
    for tri in triangulos(f['puntos']):
        # El plano de cada triángulo se conserva bajo todas las baldosas que lo tocan.
        for ix in range(floor(min(p[0] for p in tri)*2),ceil(max(p[0] for p in tri)*2)):
            x=ix/2
            t=cortar(cortar(tri,1,0,x),-1,0,-x-.5)
            if len(t)<3: continue
            for iy in range(floor(min(p[1] for p in t)*2),ceil(max(p[1] for p in t)*2)):
                y=iy/2
                u=cortar(cortar(t,0,1,y),0,-1,-y-.5)
                for lado in (-1,1):
                    p=cortar(u,lado,-lado,lado*(x-y))
                    if len(p)<3 or area(p)<1e-8: continue
                    cubierto+=area(p)
                    base=[(x,y),(x+.5,y),(x+.5,y+.5)] if lado==1 else [(x,y),(x+.5,y+.5),(x,y+.5)]
                    n=normal(*[(X,Y,altura(q,X,Y)) for X,Y in base])
                    z=altura(q,x,y)
                    def obtener(pol,h,col):
                        capa.cara(((X,Y,z+h-((X-x)*n[0]+(Y-y)*n[1])/n[2]) for X,Y in pol),col,n)
                    obtener(p,.004,0x897d6b if losa else 0x3e4242)
                    if empedrado:
                        for piedra,tono in empedrar(p,s,c):
                            baldosas+=area(piedra)
                            obtener(piedra,.010,tono)
                        continue
                    # Sistema local de la junta, orientado por el azimut registrado para el sector.
                    v=[-c*X+s*Y for X,Y in p]
                    for r in range(floor(min(v)/dv),ceil(max(v)/dv)):
                        fila=cortar(cortar(p,-c,s,r*dv+.004),c,-s,-(r+1)*dv+.004)
                        if len(fila)<3: continue
                        delta=(r%2)*du*.5
                        w=[s*X+c*Y-delta for X,Y in fila]
                        for k in range(floor(min(w)/du),ceil(max(w)/du)):
                            trozo=cortar(cortar(fila,s,c,k*du+delta+.004),-s,-c,-(k+1)*du-delta+.004)
                            if len(trozo)<3 or area(trozo)<1e-8: continue
                            baldosas+=area(trozo)
                            brillo=(175 if losa else 112 if portal else 102)+(r*1913+k*541+k*r*19)%(
                                37 if portal else 23)-(18 if portal else 11)
                            tono=brillo*0x010101+(14*65536+7*256-5 if losa else 0x030201)
                            obtener(trozo,.010,tono)
    assert abs(cubierto-abs(area(f['puntos'])))<.0001 and .75<cubierto and .72< baldosas/cubierto <1
    return capa,dict(id=f['id'],sector_m2=round(cubierto,4),piezas_m2=round(baldosas,4))

def generar(arte):
    q=leer(arte/'Nube'/'suelo2025.json')
    for firmes in sectores(arte):
        for f in leer(firmes):
            capa,area_f=firme(q,f)
            yield capa.exportar(firmes,f['tipo'],[area_f])

def cierres(arte,ocultas):
    """Prolongación vertical del perímetro visible según la tabla de apoyo del estudio.
    Preserva los triángulos originales, su posición, las cubiertas y la colisión.
    """
    ruta=arte.parent/'Content'/'Datos'/'Maqueta.spl'
    data=ruta.read_bytes()
    sig,n,orden=struct.unpack_from('<4sII',data)
    assert sig==b'SPL1' and n==1125 and orden==0
    apoyo=arte/'Geometria'/'apoyos_2025.json'
    ajustes=leer(apoyo)
    capa=Capa(2006,0xd8cdb5)
    afectados=[]
    pos=12
    for _ in range(n):
        id_parte,nv,nt=struct.unpack_from('<iII',data,pos)
        ini=pos+12
        pos=ini+12*(nv+nt)
        if str(id_parte) not in ajustes: continue
        assert id_parte>=0 and id_parte!=591
        if id_parte in ocultas: continue
        p=list(struct.iter_unpack('<3f',data[ini:ini+nv*12]))
        aristas=[]
        for t in struct.iter_unpack('<3I',data[ini+nv*12:pos]):
            for j in range(3):
                a,b,c=p[t[j]],p[t[(j+1)%3]],p[t[(j+2)%3]]
                if a[2]==b[2] and a[2]<c[2]:
                    aristas.append((a,b))
        if not aristas: continue
        z=min(a[2] for a,b in aristas)
        fondo=ajustes[str(id_parte)]
        assert fondo<z
        for a,b in aristas:
            capa.cara([(a[0],a[1],fondo),(b[0],b[1],fondo),b,a],capa.c)
        afectados.append(dict(parte=id_parte,desde_m=round(z,4),hasta_m=round(fondo,4)))
    assert pos==len(data) and len(afectados)==len(set(map(int,ajustes))-ocultas)
    return capa.exportar(apoyo,'cierre_inferior',afectados)
