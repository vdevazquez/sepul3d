"""Recortes de firme y prolongaciones de apoyo sobre LiDAR 2025.
Las piezas del firme se cortan por los planos de LiDAR. Ninguna crea colisión.
Solo se necesita Python estándar durante la regeneración externa de los datos.
"""
from functools import lru_cache
from math import floor, ceil, radians, sin, cos, hypot, frexp
import hashlib
import json
from calzadas import Calzada,Tono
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
    def __init__(self,id_capa,color,uv=None):
        self.uv=uv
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
            uv=self.uv(xyz[0],xyz[1]) if self.uv else (0,0)
            self.v.extend(struct.pack('<8f',*xyz,*n,*uv))
            self.v.extend(self.uv.tinte(*xyz[:2]) if isinstance(self.uv,Tono) else lineal(color))
            for j,a in enumerate(xyz):
                if a<self.limites[0][j]: self.limites[0][j]=a
                if a>self.limites[1][j]: self.limites[1][j]=a
        for j in range(1,len(p)-1):
            if n[2]>.5 and abs(determinante(p[0],p[j],p[j+1]))<1e-10: continue
            self.t.extend(struct.pack('<3I',i,i+j,i+j+1))

    def suavizar_pano(self):
        # La normal visual de la tesela se interpola a través de los bordes
        # interiores de la malla, como en la superficie texturizada de Three.
        # Solo se fusionan coincidencias XYZ representables en el propio VIS1.
        assert self.uv and self.id==2003
        origen=list(struct.iter_unpack('<8f4B',self.v))
        mapa={}
        vertices=[]
        normales=[]
        def indice(q):
            p=q[:3]
            if p not in mapa:
                mapa[p]=len(vertices)
                vertices.append(q)
                normales.append([0.,0.,0.])
            i=mapa[p]
            assert max(abs(vertices[i][k]-q[k]) for k in (6,7))<4.e-6
            return i
        caras=bytearray()
        for a,b,c in struct.iter_unpack('<3I',self.t):
            p,q,r=origen[a],origen[b],origen[c]
            area_xy=determinante(p,q,r)
            if area_xy<0:
                # Al cuantificar un borde casi colineal a float32 puede cambiar
                # el signo. Solo retirar el fragmento si el defecto cabe en una ULP.
                e=2.**(frexp(max(abs(a) for punto in (p,q,r) for a in punto[:2]))[1]-24)
                cota=e*sum(abs(u[j]-p[j]) for u in (q,r) for j in (0,1))+2*e*e
                assert self.c>>24>=8 and -area_xy<=cota,(self.uv.sector,area_xy,cota)
            if area_xy<=0:continue
            assert p[5]>(.001 if self.c>>24>=8 else .1 if self.c>>24==6 else .5), (self.uv.sector,area_xy,p[5])
            ids=indice(p),indice(q),indice(r)
            caras.extend(struct.pack('<3I',*ids))
            for i in ids:
                for k in range(3):normales[i][k]+=p[3+k]*area_xy/p[5]
        self.v=bytearray()
        self.t=caras
        for p,n in zip(vertices,normales):
            l=hypot(*n)
            self.v.extend(struct.pack('<8f4B',*p[:3],*(v/l for v in n),*p[6:]))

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
            metal=.06 if self.id==2003 and not self.uv else 0.
            buf.append(struct.pack('<4I2f',self.id,nv,nt,self.c,.84,metal)+v+t)
            detalle.append(dict(celda_16m=k,vertices=nv,triangulos=nt))
        raiz=next(p.parent for p in ruta.parents if p.name=='Arte')
        ficha=dict(parte=self.id,archivo=ruta.relative_to(raiz).as_posix(),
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

def sectores(arte):
    for p in (arte/'Geometria'/'firmes.json',arte/'Subida'/'firme.json'):
        yield p,leer(p)
    ruta=arte/'Precision'/'Fueros'/'LF01.json'
    yield ruta,[leer(ruta)]

def ajustes(arte):
    return [arte/'Nube'/'Borde.json',arte/'Nube'/'Pie0584.json',
            arte/'Subida'/'Pie0530B.json',arte/'Subida'/'Desembarco.json',
            arte/'Precision'/'Terraza'/'Pie0817.json',arte/'Subida'/'PiePretil.json',
            arte/'Trigo'/'Firme'/'Pie0551.json',arte/'Subida'/'Planeamiento'/'Perfil_2.json',
            arte/'Precision'/'PieAzogue'/'Pie0583.json',arte/'Precision'/'Paso591'/'Pie0591.json',
            arte/'Precision'/'Fueros'/'PieFueros.json',
            arte/'Subida'/'Frentes'/'Bordes'/'Pavimento'/'AccesoEste'/'Rasante_estudio.json',
            arte/'Subida'/'Frentes'/'Bordes'/'Pavimento'/'AccesoEste'/'Encaje_estudio.json',
            arte/'Referencias'/'Fernan'/'Pie0571.json',
            arte/'Geometria'/'Portales'/'Corral'/'Pie0556.json',
            arte/'Referencias'/'Sur18'/'Pie0762.json',
            arte/'Villa'/'Ortigales'/'Calzada.json',arte/'Villa'/'Pares'/'Calzada.json']

def rasante(arte,visible=False):
    """Superficie de control o de presentación para el recorte de pavimentos."""
    tabla={}
    for ruta in ajustes(arte):
        if visible and ruta.name=='Perfil_2.json':
            ruta=arte/'Subida'/'Tabicas'/'Visible.json'
        parche=leer(ruta)
        celdas={(c-305,304-r):[] for r,c in parche['celdas']}
        for i,j,k,material in parche['triangulos']:
            base=[parche['vertices'][v] for v in (i,j,k)]
            if area(base)<1e-10: continue
            for ix in range(floor(min(v[0] for v in base)*2),ceil(max(v[0] for v in base)*2)):
                for iy in range(floor(min(v[1] for v in base)*2),ceil(max(v[1] for v in base)*2)):
                    if (ix,iy) in celdas: celdas[ix,iy].append(base)
        assert not set(tabla).intersection(celdas)
        tabla.update(celdas)
    return tabla

def planos(q,u,x,y,parches):
    if parches is not None:
        for base in parches:
            p=u
            for a,b in lados(base):
                p=cortar(p,a[1]-b[1],b[0]-a[0],b[0]*a[1]-a[0]*b[1])
            if len(p)>=3 and area(p)>1e-8: yield p,base
        return
    for lado in (-1,1):
        p=cortar(u,lado,-lado,lado*(x-y))
        if len(p)<3 or area(p)<1e-8: continue
        base=[(x,y),(x+.5,y),(x+.5,y+.5)] if lado==1 else [(x,y),(x+.5,y+.5),(x,y+.5)]
        yield p,[(X,Y,altura(q,X,Y)) for X,Y in base]

class LosasTrigo:
    """Despiece por fotointerpretación en los ejes locales de la franja T01."""
    def __init__(self,ruta):
        fuente=leer(ruta)
        self.traza=dict(archivo=ruta.relative_to(ruta.parents[3]).as_posix(),
                        sha256=hashlib.sha256(ruta.read_bytes()).hexdigest())
        x,y=fuente['A']
        tx,ty=fuente['T']
        nx,ny=fuente['N']
        self.a,self.t,self.n=(x,y),(tx,ty),(nx,ny)
        atlas=ruta.with_name('Texturas.json')
        self.traza.update(material='M_Losas_T01',texturas_sha256=hashlib.sha256(atlas.read_bytes()).hexdigest())
        det=tx*ny-ty*nx
        assert abs(abs(det)-1)<1e-3
        # A + s*T + d*N. Inversa afín para aceptar ambas orientaciones del eje N.
        self.filas=[]
        for dx,dy in ((ny/det,-nx/det),(-ty/det,tx/det)):
            self.filas.append((dx,dy,x*dx+y*dy))
        self.celdas={}
        self.piezas=fuente['piezas']
        self.vistas=set()
        for i,(s0,s1,d0,d1,tono,sostiene) in enumerate(self.piezas):
            assert s0<s1 and d0<d1 and isinstance(tono,int) and 0<=tono<=0xffffff and sostiene in (0,1)
            p=[(x+s*tx+d*nx,y+s*ty+d*ny) for s in (s0,s1) for d in (d0,d1)]
            for ix in range(floor(min(v[0] for v in p)*2),ceil(max(v[0] for v in p)*2)):
                for iy in range(floor(min(v[1] for v in p)*2),ceil(max(v[1] for v in p)*2)):
                    self.celdas.setdefault((ix,iy),[]).append(i)

    def __call__(self,x,y):
        x-=self.a[0]
        y-=self.a[1]
        uv=((x*self.t[0]+y*self.t[1]+1.)/16.,(x*self.n[0]+y*self.n[1]+.5)/8.)
        assert all(0.<v<1. for v in uv)
        return uv

    def recortar(self,p,ix,iy):
        for i in self.celdas.get((ix,iy),()):
            s0,s1,d0,d1,tono,_=self.piezas[i]
            trozo=p
            for (dx,dy,a),(b,c) in zip(self.filas,((s0,s1),(d0,d1))):
                trozo=cortar(cortar(trozo,dx,dy,a+b),-dx,-dy,-a-c)
                if len(trozo)<3: break
            if len(trozo)>=3 and area(trozo)>=1e-8:
                self.vistas.add(i)
                yield trozo,tono

    def resumen(self):
        return dict(**self.traza,piezas=len(self.vistas),
                    extremos_observados=sum(self.piezas[i][5] for i in self.vistas))

class AdoquinPlaza:
    """UV0 del adoquín en los ejes locales de Plaza de España. En UE el PNG comienza arriba."""
    MARCA={'P01':2,'P05':3}

    def __init__(self,carpeta,sector):
        self.sector=sector
        self.marca=self.MARCA[sector]
        modulos=carpeta/'Modulos.json'
        texturas=carpeta/'Texturas.json'
        m=leer(modulos)
        p=leer(texturas)[sector]
        self.a,self.t,self.n=m['A'],m['T'],m['N']
        self.ancho=m['filas']*m[sector]['ancho']
        self.fondo=m['columnas']*m[sector]['fondo']
        assert abs(self.ancho-p['ancho_m'])<1.e-9 and abs(self.fondo-p['fondo_m'])<1.e-9
        assert abs(self.t[0]*self.n[1]-self.t[1]*self.n[0]+1.)<1.e-6
        self.traza=dict(material='M_Adoquin_'+sector,ancho_m=round(self.ancho,6),fondo_m=round(self.fondo,6),
                         modulos_sha256=hashlib.sha256(modulos.read_bytes()).hexdigest(),
                         texturas_sha256=hashlib.sha256(texturas.read_bytes()).hexdigest())

    def __call__(self,x,y):
        x-=self.a[0]
        y-=self.a[1]
        return ((x*self.t[0]+y*self.t[1])/self.ancho,(x*self.n[0]+y*self.n[1])/self.fondo)

class CanalSubida:
    sector='ES01'
    marca=6
    def __init__(self,carpeta):
        from png8 import leer as leer_png
        atlas=carpeta/'Texturas.json'
        d=leer(atlas)
        self.uv=d['uv_png_desde_arriba']
        self.w,self.h=d['ancho_px'],d['alto_px']
        self.rgb=leer_png((carpeta/'RGB.png').read_bytes(),(self.w,self.h),3,'sRGB')
        assert d['id']==self.sector and d['tipo']=='empedrado_irregular'
        self.traza=dict(material='M_Canal_ES01',ancho_m=d['ancho_m'],fondo_m=d['alto_m'],
                         texturas_sha256=hashlib.sha256(atlas.read_bytes()).hexdigest())
    def __call__(self,x,y):
        uv=tuple(x*a+y*b+c for a,b,c in self.uv)
        assert all(0<t<1 for t in uv)
        return uv
    def tono(self,pol):
        # Tono medio en nueve puntos para la vista ligera sin textura.
        u,v=self(sum(pt[0] for pt in pol)/len(pol),sum(pt[1] for pt in pol)/len(pol))
        indices=[3*(j*self.w+i) for j in range(int(v*self.h)-1,int(v*self.h)+2)
                 for i in range(int(u*self.w)-1,int(u*self.w)+2) if 0<=i<self.w and 0<=j<self.h]
        return sum(round(sum(self.rgb[p+c] for p in indices)/len(indices))<<(16-8*c) for c in range(3))

class PatioCarcel(CanalSubida):
    """Atlas T02. De la UV inferior de Blender a las filas superiores de glTF."""
    sector='T02'
    marca=15
    def __init__(self,carpeta):
        from png8 import leer as leer_png
        atlas=carpeta/'Texturas.json'
        d=leer(atlas)
        u,(a,b,c)=d['uv_blender_desde_abajo']
        self.uv=(u,(-a,-b,1.-c))
        self.w,self.h=d['w'],d['h']
        archivo=(carpeta/'Color.png').read_bytes()
        assert hashlib.sha256(archivo).hexdigest()==d['color']
        self.rgb=leer_png(archivo,(self.w,self.h),3,'sRGB')
        self.traza=dict(material='M_Losas_T02',ancho_m=d['ancho_m'],fondo_m=d['fondo_m'],
                         texturas_sha256=hashlib.sha256(atlas.read_bytes()).hexdigest())

class Jardin:
    sector='J01'
    marca=7
    traza=dict(material='M_Jardin',periodo_m=1.86)
    def __init__(self):
        self.verticales=0
    def cambiar(self,n,p):
        self.plano=0 if abs(n[2])>=max(abs(n[0]),abs(n[1])) else (1 if abs(n[0])>abs(n[1]) else 2)
        self.verticales+=(len(p)-2)*int(self.plano!=0)
        self.u,self.v=map(floor,self.proyectar(*p[0]))
    def proyectar(self,x,y,z):
        if self.plano:return ((-y if self.plano==1 else x)/1.86,(z-.010)/1.86)
        a=radians(32.)
        return ((x*sin(a)+y*cos(a))/1.86,(x*cos(a)-y*sin(a))/1.86)

class CapaJardin(Capa):
    def cara(self,puntos,color,n=None):
        # La repetición de la tesela permite recortar un desplazamiento entero por
        # cara. Mantiene enteros pequeños exactos para los atributos del motor.
        pol=list(puntos)
        self.uv.cambiar(n,pol)
        i=len(self.v)//36
        for x,y,z in pol:
            u,v=self.uv.proyectar(x,y,z)
            self.v.extend(struct.pack('<8f',x,y,z,*n,u-self.uv.u,v-self.uv.v))
            a=.18*sin(x*1.173+y*.29)+.08*sin(y*2.67-x*.28)
            self.v.extend(bytes([round(255*t/1.2) for t in (.95+.9*a,.98+.54*a,.88+.52*a)]+[255]))
            for j,q in enumerate((x,y,z)):
                self.limites[0][j]=min(self.limites[0][j],q)
                self.limites[1][j]=max(self.limites[1][j],q)
        xy=[struct.unpack_from('<2f',self.v,36*(i+k)) for k in range(len(pol))]
        for j in range(1,len(pol)-1):
            if determinante(xy[0],xy[j],xy[j+1])<1.e-9:continue
            self.t.extend(struct.pack('<3I',i,i+j,i+j+1))

def firme(q,f,tabla,despiece=None,adoquin=None):
    losa=f['tipo']=='losa_clara'
    empedrado=f['tipo']=='empedrado_irregular'
    jardin=f['id']=='J01'
    canal=f['id']=='ES01'
    if jardin:
        assert f['tipo']=='suelo_de_jardin' and f['azimut']==32.
        capa=CapaJardin(2003,(adoquin.marca<<24)|0x6d6745,adoquin)
    elif isinstance(adoquin,Tono):
        assert f['id'] in ('LF02','BA01','BA02') and despiece is None
        capa=Capa(2003,(adoquin.marca<<24)|(0x6c6c6b if adoquin.marca in (14,18) else 0x9d9992),adoquin)
    elif isinstance(adoquin,PatioCarcel):
        assert losa and f['id']=='T02' and despiece is None
        capa=Capa(2003,(adoquin.marca<<24)|0xbeb6a6,adoquin)
    elif isinstance(adoquin,Calzada):
        assert f['id']==adoquin.sector and despiece is None
        capa=Capa(2003,(adoquin.marca<<24)|(0xbeb6a6 if losa else 0x6a6865),adoquin)
    elif adoquin:
        assert f['id']==adoquin.sector and (empedrado if canal else f['tipo']=='adoquin_plaza') and despiece is None
        capa=Capa(2003,(adoquin.marca<<24)|0x6a6865,adoquin)
    elif despiece:
        assert losa and f['id']=='T01'
        # Se conservan el lecho, las piezas, los colores y las cotas de T01.
        capa=Capa(2003,(4<<24)|0xbeb6a6,despiece)
    else:raise ValueError(f['id'])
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
                for p,base in planos(q,u,x,y,tabla.get((ix,iy))):
                    cubierto+=area(p)
                    n=normal(*base)
                    x0,y0,z=base[0]
                    def obtener(pol,h,col):
                        capa.cara(((X,Y,z+h-((X-x0)*n[0]+(Y-y0)*n[1])/n[2]) for X,Y in pol),col,n)
                    if adoquin:
                        # Una lámina continua al nivel de las antiguas piezas. La tesela
                        # ya contiene juntas, relieve y cambios de tono entre piedras.
                        if area(p)>1.e-10:obtener(p,.0005 if canal else .010,adoquin.tono(p) if isinstance(adoquin,(CanalSubida,Calzada)) else 0x6a6865)
                        continue
                    obtener(p,.004,0x897d6b if losa else 0x3e4242)
                    if despiece is not None:
                        assert losa and f['id']=='T01'
                        for trozo,tono in despiece.recortar(p,ix,iy):
                            baldosas+=area(trozo)
                            obtener(trozo,.010,tono)
                        continue
    assert abs(cubierto-abs(area(f['puntos'])))<.0001 and .75<cubierto
    datos=dict(id=f['id'],sector_m2=round(cubierto,4))
    if adoquin:
        if not jardin:capa.suavizar_pano()
        datos['uv']=adoquin.traza
    else:
        assert .72< baldosas/cubierto <1
        datos['piezas_m2']=round(baldosas,4)
    if despiece is not None: datos['despiece']=despiece.resumen()
    return capa,datos

def generar(arte):
    q=leer(arte/'Nube'/'suelo2025.json')
    tabla=rasante(arte,visible=True)
    for firmes,panos in sectores(arte):
        for f in panos:
            plano=LosasTrigo(arte/'Trigo'/'Firme'/'Losas.json') if f['id']=='T01' else None
            piedra=AdoquinPlaza(arte/'Plaza',f['id']) if f['id'] in AdoquinPlaza.MARCA else None
            if f['id']=='ES01':piedra=CanalSubida(arte/'Subida/Frentes/Bordes/Pavimento')
            if f['id']=='T02':piedra=PatioCarcel(arte/'Referencias/Pavimentos')
            if piedra is None and plano is None:piedra=Calzada(f)
            capa,area_f=firme(q,f,tabla,plano,piedra)
            yield capa.exportar(firmes,f['tipo'],[area_f])

    # Ninguna de las cuatro capas visuales se incorpora al índice de adoquines utilizado en audio ni a las colisiones.
    ruta=arte/'Precision/Paso591/J01.json'
    f=leer(ruta)
    capa,area_f=firme(q,f,tabla,None,Jardin())
    yield capa.exportar(ruta,f['tipo'],[area_f])

    for ruta in (arte/'Precision/Fueros/LF02.json',arte/'Calzada/BA01.json',arte/'Calzada/BA02.json'):
        f=leer(ruta)
        capa,area_f=firme(q,f,tabla,None,Tono(f))
        yield capa.exportar(ruta,f['tipo'],[area_f])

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
    nuevo=arte/'Precision'/'PieAzogue'/'Apoyo0583.json'
    retocar=leer(nuevo)
    assert retocar=={'583':76.16} and ajustes['583']==76.52
    ajustes.update(retocar)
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
    binario,detalle=capa.exportar(apoyo,'cierre_inferior',afectados)
    detalle['ajustes']=[dict(archivo=nuevo.relative_to(arte.parent).as_posix(),sha256=hashlib.sha256(nuevo.read_bytes()).hexdigest())]
    return binario,detalle
