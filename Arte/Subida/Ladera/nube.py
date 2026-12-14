"""Lectura métrica de la rasante, antecedentes y retornos de la Subida.
Las distancias del perfil ornamental se refieren a la canaleta, no al eje de ruta.
"""
from pathlib import Path
import numpy as np,os,sys,json
LAD=Path(__file__).resolve().parent
sys.path.insert(0,str(LAD.parent/'Tabicas'))
from datos import S,ART,PA,leer,red,base_grid,interp,recta,EJE,sha,serial,ELI
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from shapely.geometry import Polygon,Point
from shapely import contains_xy
from PIL import Image
TMP=Path(os.environ.get('LADERA_TMP',LAD)).resolve()
SALIDA=Path(os.environ.get('SALIDA',LAD)).resolve()
SALIDA.mkdir(exist_ok=True,parents=True)
G=base_grid()
BASE=ART.parent/'BaseOriginal/Base_Sepulveda'
HUELLAS=leer(BASE/'Volumenes_Catastro.json')
campos=['x','y','z','c','i','k','l','t','vuelo','angle','r','g','b','nir','gps']
def guardar(n,q):
    (SALIDA/n).write_text(json.dumps(serial(q),indent=1,ensure_ascii=False,allow_nan=False)+'\n')
def cuant(x):return None if len(x)==0 else red(np.quantile(x,[0,.05,.5,.95,1]),3)
def cta(x):return np.count_nonzero(x)
def dim(q):return np.linalg.norm(q,axis=-1)
def suelo(p):return interp(G,p)
def huella(i):
 p=HUELLAS[i][1]
 return Polygon(p[0],p[1:]).buffer(0)
pretil=leer(S/'mobiliario_pretil.json')
def mascara(p,radio=.12):
    # Descartar huellas registradas del entorno en planta, incluidos retranqueos de muros.
    m=np.zeros(len(p),bool);x,y=p.T
    for i,part in enumerate(HUELLAS):
        if not part[1]:continue
        q=np.array(part[1][0])
        if q[:,0].min()>-12. or q[:,0].max()<-107 or q[:,1].min()>82 or q[:,1].max()<11:continue
        h=huella(i).buffer(radio)
        m|=contains_xy(h,x,y)
    return m
class Vuelo:
    def __init__(self,ano,parcial=None):
        self.ano=ano
        self.w=np.load(TMP/('campos'+str(ano)+'.npy'))
        if parcial:self.w=self.w[self.w[:,8]==parcial]
        for i,k in enumerate(campos):setattr(self,k,self.w[:,i])
        self.xy=self.w[:,:2];self.xyz=self.w[:,:3]
        self.alt=self.z-suelo(self.xy)
        self.s,self.e=recta(self.xy).T
        self.nd=(self.nir-self.r)/np.maximum(1,self.nir+self.r)
        self.exc=(self.g*2-self.r-self.b)/np.maximum(1,self.g*2+self.r+self.b)
        self.rgb=self.w[:,10:13]
        self.multi=self.t>1
        self.uno=self.l==1
        self.solo=~self.multi
        self.c5=self.c==5;self.c2=self.c==2
        self.veg=(self.c>=3)&(self.c<=5)
        self.tejado=self.c==6
        self.pretil=np.zeros(len(self.xy),bool)
        for h in pretil:self.pretil|=contains_xy(Polygon(h['puntos']).buffer(.25),self.x,self.y)
        self.edif=mascara(self.xy)
    def region(self,s0=66,s1=94,e0=-12,e1=12):
        return (self.s>=s0)&(self.s<s1)&(self.e>=e0)&(self.e<e1)
    def info(self,i):
        return dict(n=cta(i),fuentes=np.unique(self.vuelo[i],return_counts=True),clases=np.unique(self.c[i],return_counts=True),
                    multiples=cta(i&self.multi),nd=cuant(self.nd[i]),ver=cuant(self.exc[i]),alt=cuant(self.alt[i]),i=cuant(self.i[i]))
CREDITO='Obra derivada de LiDAR-PNOA-cob3 2022–2025 y LiDAR-PNOA-cob2 2017, CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.'
from scipy.interpolate import CubicSpline
curva=CubicSpline(ELI[:,5],ELI[:,1:3],axis=0,bc_type='natural')
progr=PchipInterpolator(ELI[:,5],ELI[:,0])
largo=PchipInterpolator(ELI[:,0],ELI[:,5])
F=ELI[-1,5];GEO=ELI[-1,0]
def sem(q):
 q=np.atleast_1d(q);m=np.clip(q,0.,F)
 C=curva(m)+(q-m)[:,None]*curva(m,1)
 T=curva(m,1);T/=dim(T)[:,None]
 N=np.c_[-T[:,1],T[:,0]]
 return C,T,N
def mundo_m(s,d):
 sv=np.atleast_1d(s)
 q=largo(sv.clip(ELI[0,0],GEO))+(sv-sv.clip(ELI[0,0],GEO))
 c,t,n=sem(q)
 return c+n*np.atleast_1d(d)[:,None]
def situar(p):
 s,e=recta(p).T
 q=np.clip(s-53,0.,F)
 for _ in range(6):
    c,t,n=sem(q)
    q+=((p-c)*t).sum(axis=1)
 c,t,n=sem(q);k=q.clip(0,F)
 return progr(k)+(q-k),((p-c)*n).sum(axis=1)
def medir(w):
    w.p,w.v=situar(w.xy)
    w.ht=w.z-suelo(mundo_m(w.p,np.where(w.v>0,2.25,-1.75)))
    return w
def zona(w,signo,lo=52,hi=92):
    return (w.p>=lo)&(w.p<=hi)&(w.v*signo>1.44)&(w.v*signo<4.83)&~w.edif&~w.pretil
def datos():
 return [medir(Vuelo(x))for x in [25,18]]
