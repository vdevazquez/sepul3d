"""Estudio independiente de la cubierta 0571 y el testero de Fernán González.
El modelo responde solo a la parte DGC de apoyo. Conserva la huella DGC.
Requiere Python, NumPy, SciPy y Shapely 2.1 o superior. Usar con PYTHONDONTWRITEBYTECODE=1.
"""
from pathlib import Path
import json,sys,os,csv,hashlib
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import Delaunay
import shapely as sh
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import Counter
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
g=here.parents[1]
sys.path.insert(0,str(g/'Portales'))
from campanas import ventana,archivo
base=g.parents[1]/'BaseOriginal'/'Base_Sepulveda'
def leer(path):return json.loads(Path(path).read_text())
def guardar(nombre,j):
    (here/nombre).write_text(json.dumps(j,ensure_ascii=False,indent=1,allow_nan=False)+'\n', encoding='utf-8')
def q(a):
    if not len(a):return None
    return np.round(np.percentile(a,[0,5,50,95,100]),5).tolist()
def grado(t):return float(np.degrees(np.arctan(float(t))))
def hash_fichero(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
n18=ventana(2018,-45,-21,70,94)
n25=ventana(2025,-45,-21,70,94)[:,:4]
cat=leer(base/'Volumenes_Catastro.json')
v0=leer(g/'volumenes.json')[571]
V=np.array(cat[571][1][0])
pol=Polygon(V,cat[571][1][1:])
assert pol.is_valid and len(V)==8 and not pol.interiors and abs(pol.area-78.1161)<.0001
elev_inf=94.35
elev_sup=96.70
class Frente:
    def __init__(self,j,k):
        self.a=V[j].copy()
        self.t=V[k]-V[j]
        self.ancho=float(np.linalg.norm(self.t))
        self.t/=self.ancho
        self.n=np.array([self.t[1],-self.t[0]])
        self.base=np.stack((self.t,self.n),axis=1)
    def exterior(self,x):
        return (np.asarray(x)[...,:2]-self.a)@self.n
    def proyectar(self,x):
        return (np.asarray(x)[...,:2]-self.a)@self.base
    def p(self,u,v):
        return self.a+self.t*u+self.n*v
    def diseno(self,x):
        p=self.proyectar(x)
        return np.c_[np.ones(len(x)),p]
    def metadatos(self):
        return {'A':self.a.tolist(),'T':self.t.tolist(),'N':self.n.tolist(),'ancho_m':self.ancho}
testero=Frente(7,5)
oriente=Frente(5,4)
poniente=Frente(0,7)
def recta(p,j,h,k):
    # Intersección de dos rectas paralelas a sus respectivos bordes.
    a,b=p.p(0,j),h.p(0,k)
    return a+p.t*np.linalg.solve(np.stack((p.t,-h.t),axis=1),b-a)[0]
def seleccionar(h):
    p=pol.buffer(-.33)
    m=sh.contains_xy(p,h[:,0],h[:,1])
    valido=(h[:,2]>elev_inf)&(h[:,2]<elev_sup)
    return h[m&valido],h[m&~valido],h[m]
def ajuste_tres(h):
    m=oriente.diseno(h)
    iz=np.array([[94.62,.02,-.42],[97.66,.01,.446],[95,.42,0.]])
    def res(x):
        return (m@x.reshape((3,3)).T).min(axis=1)-h[:,2]
    r=least_squares(res,iz.ravel(),loss='soft_l1',f_scale=.055,max_nfev=650)
    assert r.success
    return r.x.reshape((3,3))
def resolver_banda(h,fr,minimo=-1.3,maximo=.62,extras=.1,piso=elev_inf):
    uv=fr.proyectar(h)
    u,v=uv.T
    m=(u>-extras)&(u<fr.ancho+extras)&(v>minimo)&(v<maximo)&(h[:,2]>piso)&(h[:,2]<elev_sup)
    band=h[m]
    if len(band)<6:return None,band
    a=fr.diseno(band)
    r=least_squares(lambda p:a@p-band[:,2],[94.7,0,-.26],loss='soft_l1',f_scale=.036)
    assert r.success
    return r.x,band
def peso(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def resumen_banda(h,f):
    coef,linea=resolver_banda(h,f)
    if coef is None:return dict(n=len(linea))
    uv=f.proyectar(linea)
    t=uv[:,1]>0
    r=f.diseno(linea)@coef-linea[:,2]
    return dict(n=len(linea),n_exterior=int(t.sum()),alcance_m=q(uv[:,1][t]),u_exterior_m=q(uv[:,0][t]),
                z_exterior_m=q(linea[t,2]),plano=np.round(coef,8).tolist(),error_abs_m=q(np.abs(r)),
                error_abs_exterior_m=q(np.abs(r[t])),fechas_distintas=bool(h.shape[1]==5 and np.ptp(h[:,4])>86400))
def evaluar_escala(h):
    return {'testero':resumen_banda(h,testero),'este':resumen_banda(h,oriente),'oeste':resumen_banda(h,poniente)}
def media_rasante(h,i):
    fr=Frente((i+1)%len(V),i)
    u,v=fr.proyectar(h).T
    select=(u>.1)&(u<fr.ancho-.1)&(v>-.03)&(v<1.6)
    sup=(h[:,2]>elev_inf)&(h[:,2]<elev_sup)
    inf=(h[:,2]<93.95)&(h[:,2]>83.5)
    return dict(arriba=int((select&sup).sum()),abajo=int((select&inf).sum()),d_sup=q(v[select&sup]),cotas_inf=q(h[select&inf,2]))
class Tejado:
    """Faldones interiores y tramo de cornisa calibrados separadamente.
    La transición de 0 a 1,40 m se distingue en la ficha como una interpolación.
    """
    def __init__(self,h,ajuste=True):
        sel,_,_=seleccionar(h)
        self.planos=ajuste_tres(sel)
        self.ajuste=ajuste
        self.bordes=[]
        for fr in [oriente,poniente,testero]:
            coef,band=resolver_banda(h,fr)
            if coef is None:continue
            self.bordes.append((fr,coef))
    def altura(self,puntos):
        xy=np.atleast_2d(puntos)
        a=oriente.diseno(xy)
        altos=a@self.planos.T
        z=altos.min(1)
        if self.ajuste:
            for f,coef in self.bordes:
                b=f.diseno(xy);u,v=b[:,1:].T
                banda=peso((v+1.4)/1.4)
                costado=peso((u+.90)/.56)*peso((f.ancho+.90-u)/.56)
                if f is testero:
                    costado=peso((u+1.15)/.62)*peso((f.ancho+1.15-u)/.62)
                w=banda*costado
                if f is oriente:
                    # La prolongación de la línea de alero alcanza el quiebro de la arista 3.
                    # Puntos del 13/09/2025 continúan a 94,79–94,80 m en esa esquina.
                    w=banda*peso((u+.90)/.56)*peso((f.ancho+1.92-u)/.95)
                z=z+w*(b@coef-z)
        return z
    def error(self,puntos):
        return self.altura(puntos)-puntos[:,2]
    def info(self):return dict(
        interiores=self.planos.round(9).tolist(),pendientes_grados=[grado(np.linalg.norm(p[1:])) for p in self.planos],
        perimetro=[{'segmento':'5+6'if f is testero else ('4' if f is oriente else '7'),'coef':p.round(9).tolist()}for f,p in self.bordes])
def reservas(t,modo):
    if modo=='orden':return np.arange(len(t))%5
    r=oriente.proyectar(t)
    if modo=='tesela':
        return (np.floor(r[:,0]/1.5)+2*np.floor(r[:,1]/1.5)).astype('int32')%5
    if modo=='transversal':
        return np.floor((r[:,0]-r[:,1])/.95).astype('int32')%5
    raise ValueError(modo)
def comparar_reservas(t,modelos):
    resultados={}
    for modo in ('orden','tesela','transversal'):
        ensayos=[[],[]]
        todos=[[],[]]
        borde=[[],[]]
        grupos=reservas(t,modo)
        for j in range(5):
            f=grupos==j
            test,_,_=seleccionar(t[f])
            # Las dos propuestas usan la misma exclusión y las mismas mallas activas.
            cerca=sh.contains_xy(modelos.buffer(.00001),t[f,0],t[f,1])
            arriba=(t[f,2]>elev_inf)&(t[f,2]<elev_sup)
            superficie=t[f][cerca&arriba]
            perimetro=superficie[~sh.contains_xy(pol.buffer(-.33),superficie[:,0],superficie[:,1])]
            K=Tejado(t[~f])
            for variante in (0,1):
                K.ajuste=variante==1
                ensayos[variante].extend(K.error(test).tolist())
                todos[variante].extend(K.error(superficie).tolist())
                borde[variante].extend(K.error(perimetro).tolist())
        resultados[modo]={}
        for nombre,valores in [('interior',ensayos),('periferia',borde),('total',todos)]:
            resultados[modo][nombre]=dict(n=len(valores[0]),A=q(np.abs(valores[0])),B=q(np.abs(valores[1])))
    return resultados
def informe_previo():
    base={}
    for fecha,h in [('2018',n18),('2025',n25)]:
        keep,lost,tot=seleccionar(h)
        base[fecha]=dict(apoyo=len(keep),en_recinto=len(tot),rechazados_z_m=np.round(lost[:,2],3).tolist(),
                         clases_rechazadas=[int(c)for c in lost[:,3]],bandas=evaluar_escala(h),lados=[media_rasante(h,i)for i in range(len(V))])
    base['referencias']={'oriente':oriente.metadatos(),'testero':testero.metadatos(),'poniente':poniente.metadatos()}
    base['estimador']='Regresión por mínimos cuadrados con pérdidas suaves. Ajuste inicial sobre la huella reducida 33 cm. Intervalo de Z entre 94,35 y 96,70 locales. La revisión del borde considera coordenadas transversales de −1,3 a +0,62 m, sin trasladar la base.'
    return base
if __name__=='__main__':
    data=informe_previo()
    guardar('Bandas571.json',data)
    print(json.dumps({k:data[k]['bandas']for k in ['2018','2025']},indent=1))

