"""Teselas compartidas con Three. El eje de LF01 conserva sus 98 puntos locales."""
import sys
sys.dont_write_bytecode=True
import json
from functools import lru_cache
from math import sin,cos,radians,hypot,copysign
from pathlib import Path
from png8 import leer,guardar,sha
from exportar_calzada import familias,aqui,generador,volcar
from adoquin import normales

def leer_json(p):
    return json.loads(p.read_text(encoding='utf-8'))

def curvatura(eje):
    u=[0.]
    v=[]
    for (x,y),(a,b) in zip(eje,eje[1:]):
        l=hypot(a-x,b-y)
        assert l>1.e-5
        u.append(u[-1]+l)
        v.append(((a-x)/l,(b-y)/l))
    normales_b=[]
    for i in range(len(eje)):
        a,b=v[max(0,i-1)],v[min(len(v)-1,i)]
        x,y=-a[1]-b[1],a[0]+b[0]
        m=hypot(x,y)
        assert m>1.e-4
        normales_b.append((x/m,y/m))
    tramos=[]
    for i,(tx,ty) in enumerate(v):
        p,q=eje[i],eje[i+1]
        m,n=normales_b[i],normales_b[i+1]
        tramos.append((p[0],p[1],q[0],q[1],m[0],m[1],n[0],n[1],
                       tx,ty,u[i],u[i+1]-u[i],i==0,i+1==len(v)))

    @lru_cache(maxsize=16384)
    def posicion(x,y):
        minimo=fuera=float('inf')
        resultado=None
        for x0,y0,x1,y1,mx,my,hx,hy,tx,ty,pk,l,inicio,fin in tramos:
            dx,dy=x-x0,y-y0
            w=max(0.,0. if inicio else dy*mx-dx*my,0. if fin else (x-x1)*hy-(y-y1)*hx)
            if w>fuera+1.e-7:continue
            sx,sy=hx-mx,hy-my
            t=(dx*tx+dy*ty)/l
            for _ in range(4):
                rx,ry=dx-l*t*tx,dy-l*t*ty
                nx,ny=mx+t*sx,my+t*sy
                d=l*(tx*ny-ty*nx)-rx*sy+ry*sx
                if abs(d)<1.e-8:break
                t+=(rx*ny-ry*nx)/d
            qx,qy=dx-l*t*tx,dy-l*t*ty
            s=hypot(qx,qy)
            if w<fuera-1.e-7 or s<minimo:
                minimo,fuera=s,w
                signo=tx*qy-ty*qx
                resultado=(pk+t*l,copysign(s,signo) if signo else 0.)
        assert resultado is not None
        return resultado
    return posicion

@lru_cache(maxsize=3)
def color(nombre):
    datos=leer_json(aqui/(nombre+'.json'))
    return leer((aqui/datos['imagen_color']).read_bytes(),512,3,'sRGB')

class Calzada:
    marcas={'Losa':8,'Azogue':9,'Plaza':10}
    def __init__(self,f):
        self.sector=f['id']
        self.nombre=next(k for k,v in familias.items() if v[0]==f['tipo'])
        self.marca=self.marcas[self.nombre]
        self.rgb=color(self.nombre)
        m=aqui/(self.nombre+'.json')
        self.periodo=leer_json(m)['periodo']
        self.s=sin(radians(f['azimut']))/self.periodo
        self.c=cos(radians(f['azimut']))/self.periodo
        self.traza=dict(material='M_Adoquin_'+self.nombre,periodo_m=self.periodo,
                         texturas_sha256=sha(m.read_bytes()))
        self.banda=None
        # Un origen entero por paño mantiene el periodo de las juntas y
        # deja la parte gruesa de la UV en el intervalo exacto de binary16.
        u,v=zip(*((x*self.s+y*self.c,1.-(x*self.c-y*self.s)) for x,y in f['puntos']))
        self.u0=round((min(u)+max(u))*.5)
        self.v0=round((min(v)+max(v))*.5)
        self.traza['origen_entero']=[self.u0,self.v0]
        if self.sector=='LF01':
            assert f['periodo']==self.periodo and self.nombre=='Losa'
            self.banda=curvatura(f['eje'])
            self.origen=f['origen_uv']
            self.marca=11
            self.u0=self.v0=0
            self.traza['origen_entero']=[0,0]
            self.traza['curva']=len(f['eje'])
    def __call__(self,x,y):
        if self.banda:
            s,d=self.banda(x,y)
            return ((s+self.origen[0])/self.periodo,1.-(-d+self.origen[1])/self.periodo)
        u,v=x*self.s+y*self.c-self.u0,1.-(x*self.c-y*self.s)-self.v0
        assert max(abs(u),abs(v))<=16.
        return u,v
    def tono(self,pol):
        # El perfil sin mapas usa una muestra local del pigmento. Se filtra
        # en 9 texeles para no convertir cada junta en una mancha completa.
        u,v=self(sum(r[0] for r in pol)/len(pol),sum(r[1] for r in pol)/len(pol))
        x,y=int((u%1.)*512),int((v%1.)*512)
        k=[3*((j%512)*512+(i%512)) for j in (y-6,y,y+6) for i in (x-6,x,x+6)]
        return sum(round(sum(self.rgb[i+c] for i in k)/9)<<(16-8*c) for c in range(3))

ruta_arte=Path(__file__).resolve().parents[2]/'Arte'
ruta_tono=ruta_arte/'Precision/Fueros/Tono'
ruta_calzada=ruta_arte/'Calzada'

class Tono:
    # Una sola capa visual continua. El alfa se interpreta como proporción
    # de mezcla entre la rasante neutra del laboratorio y el tono local.
    def __init__(self,f):
        self.sector=f['id']
        oscura=f['tipo']=='calzada'
        self.marca=14 if oscura else 13
        self.borde=f['borde_difuso']
        self.radio=f['desvanecer']
        assert self.radio=={'LF02':.55,'BA01':.58,'BA02':.28}[self.sector]
        assert f['tipo'] in ('calzada','tono_intermedio')
        r=(ruta_calzada if oscura else ruta_tono)/'Texturas.json'
        d=leer_json(r)
        self.periodo=d['ancho_m']
        assert self.periodo==d['fondo_m']==1.82
        self.u0,self.v0=map(round,map(lambda u: (min(u)+max(u))*.5,
            zip(*[(x/self.periodo,1.-y/self.periodo) for x,y in f['puntos']])))
        self.traza=dict(material='M_Calzada' if oscura else 'M_Tono_LF02',periodo_m=self.periodo,
            texturas_sha256=sha(r.read_bytes()),origen_entero=[self.u0,self.v0],desvanecer_m=self.radio)
        self.banda=None
        if self.sector=='BA01':
            # Conservar la definición del asfalto. Su proyección horizontal se
            # reconstruye también a partir de ENU al activar -Asfalto.
            assert (self.u0,self.v0)==(16,-17)
            referencia=self.traza
            r=ruta_calzada/'Adoquin/Hiladas.json'
            d=leer_json(r)
            texturas=r.parent/'Texturas.json'
            self.periodo=d['periodo']
            self.banda=curvatura(d['eje'])
            self.origen=d['origen_uv']
            self.marca=18
            # Restar un número entero de repeticiones deja la parte gruesa
            # en el intervalo de binary16 sin mover una sola junta.
            self.u0,self.v0=19,0
            self.traza=dict(material='M_Adoquin_BA01',periodo_m=self.periodo,
                texturas_sha256=sha(texturas.read_bytes()),origen_entero=[self.u0,self.v0],
                desvanecer_m=self.radio,eje_sha256=sha(r.read_bytes()),asfalto=referencia)
    def __call__(self,x,y):
        if self.banda:
            s,d=self.banda(x,y)
            return ((s+self.origen[0])/self.periodo-self.u0,1.-(-d+self.origen[1])/self.periodo-self.v0)
        return x/self.periodo-self.u0,1.-y/self.periodo-self.v0
    def tinte(self,x,y):
        d=self.radio
        for (a,b),(e,f) in zip(self.borde,self.borde[1:]):
            u,v=e-a,f-b
            t=max(0.,min(1.,((x-a)*u+(y-b)*v)/(u*u+v*v or 1.)))
            d=min(d,hypot(x-a-u*t,y-b-v*t))
        t=d/self.radio
        luz=.91+.047*sin(x*1.72+cos(y*.68))+.026*cos(y*2.7+x)
        return bytes([round(luz*255)]*3+[round(255*t*t*(3.-2.*t))])

def preparar_tono(oscura=False):
    directorio=ruta_calzada if oscura else ruta_tono
    etiqueta='T_Calzada' if oscura else 'T_Tono'
    r=directorio/'Texturas.json'
    d=leer_json(r)
    assert d['w']==d['h']==512 and d['ancho_m']==d['fondo_m']==1.82
    assert d['altura_m']==(.0036 if oscura else .0042)
    def abrir(nombre,n,tipo):
        datos=(directorio/(nombre+'.png')).read_bytes()
        assert sha(datos)==d[nombre.lower()]
        return leer(datos,512,n,tipo)
    rgb=abrir('Color',3,'sRGB')
    gris=abrir('Altura',1,'lineal')
    rugosidad=abrir('Rugosidad',1,'lineal')
    normal,zmin,zmax=normales(gris,512,512,d['ancho_m'],d['fondo_m'],d['altura_m'],True)
    assert .8<zmin<=zmax<=1.
    rgba=bytearray(4*512*512)
    for i in range(3):rgba[i::4]=rgb[i::3]
    rgba[3::4]=rugosidad
    return dict(material='M_Calzada' if oscura else 'M_Tono_LF02',
        tipo='calzada' if oscura else 'tono_intermedio',periodo_m=1.82,
        fuente_sha256=sha(r.read_bytes()),altura_mm=round(1000.*d['altura_m'],1),
        rgba8=guardar(etiqueta,rgba,512,4,'sRGB'),
        normal_rgb8=guardar(etiqueta+'_N',normal,512,3,'lineal'))

def procesar():
    generador_base=generador()
    datos={}
    for nombre,(tipo,periodo,escala) in familias.items():
        volcar(nombre,generador_base)
        m=aqui/(nombre+'.json')
        f=leer_json(m)
        rgb=color(nombre)
        altura=leer((aqui/f['imagen_altura']).read_bytes(),512,1,'lineal')
        # La rugosidad en el material seco del prototipo es 0,66.
        rgba=bytearray(4*512*512)
        for i in range(3):rgba[i::4]=rgb[i::3]
        rgba[3::4]=bytes([168])*(512*512)
        normal,zmin,zmax=normales(altura,512,512,periodo,periodo,escala,True)
        assert .65<zmin<=zmax<=1
        datos[nombre]=dict(material='M_Adoquin_'+nombre,tipo=tipo,periodo_m=periodo,
             fuente_sha256=sha(m.read_bytes()),altura_mm=round(escala*1000),
             rgba8=guardar('T_'+nombre,rgba,512,4,'sRGB'),
             normal_rgb8=guardar('T_'+nombre+'_N',normal,512,3,'lineal'))
    datos['Tono']=preparar_tono()
    datos['Calzada']=preparar_tono(True)
    ruta=Path(__file__).with_name('Calzadas.json')
    if '--comprobar' in sys.argv: assert leer_json(ruta)==datos
    else:ruta.write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('97 OK  Tres pavimentos y dos tonos sin juntas de 512 × 512. RGB sRGB y alfa de rugosidad, normales métricas DirectX.')

if __name__=='__main__':procesar()
