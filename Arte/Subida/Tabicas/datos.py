"""Fuentes de ambos vuelos. Sin exportar recortes de nube ni fotografías."""
from pathlib import Path
import os,sys,hashlib,json,csv
sys.dont_write_bytecode=True
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent
S=Path(os.environ.get('S',D.parent)).resolve()
PL=S/'Planeamiento'
PA=S/'Frentes/Bordes/Pavimento'
OP=PA/'OpticaPuertas'
ART=S.parent
sys.path.insert(0,str(PL));sys.path.insert(0,str(OP))
from datos_subida import leer,sha,suelo,claridad,recta,mundo,S as pk,EJE,N,T
B=leer(PL/'Procedencia.json')
for name,src in [('Suelo.csv.gz',B['suelo']['producto_sha256']),('Claridad.csv.gz',B['producto_orto_sha256'])]:
    assert sha(PL/name)==src
ELI=np.array(leer(PA/'Bandas_estudio.json')['datos'])
PUNTOS=np.array([78.55,80.55,82.55,84.50,86.60])
APOYO=ELI[ELI[:,0]>72.]
CF=recta(APOYO[:,1:3]);xc=CubicSpline(CF[:,0],CF[:,1],bc_type='natural')
RAMPD=PchipInterpolator(CF[:,0],APOYO[:,3]);RAMPI=PchipInterpolator(CF[:,0],APOYO[:,4])
FINAL=CF[-1,0]
def ejeV(s):
    # A partir del borde observado prolongamos la tangente solo para etiquetar muestras,
    # sin suponer que la canaleta continúe allí.
    return xc(np.minimum(s,FINAL))+(np.maximum(0,s-FINAL))*xc(FINAL,1)
def dV(s,e):
    return (e-ejeV(s))/np.sqrt(1+xc(np.minimum(s,FINAL),1)**2)
def ancho(s):
    return RAMPD(np.minimum(s,FINAL)),RAMPI(np.minimum(s,FINAL))
def mundoV(s,d):
    return mundo(s,ejeV(s)+d*np.sqrt(1+xc(np.minimum(s,FINAL),1)**2))
def red(x,d=6):return np.round(x,d).tolist()
def serial(y):
    if isinstance(y,dict):return {str(k):serial(v)for k,v in y.items()}
    if isinstance(y,(tuple,list)):return [serial(v)for v in y]
    if isinstance(y,np.ndarray):return serial(y.tolist())
    if isinstance(y,(np.integer,np.floating,np.bool_)):return y.item()
    return y
def salvar(f,d): (D/f).write_text(json.dumps(serial(d),ensure_ascii=False,indent=1,allow_nan=False)+'\n')
def cuant(x):return red(np.quantile(x,[0,.05,.5,.95,1]))
def base_grid():
    return np.array(leer(ART/'Nube/suelo2025.json'),dtype=float)
def interp(g,p):
    i=(152.5-p[:,1])*2.;j=(152.5+p[:,0])*2.
    y=np.clip(np.floor(i).astype(int),0,g.shape[0]-2)
    x=np.clip(np.floor(j).astype(int),0,g.shape[1]-2)
    u=i-y;v=j-x
    return np.where(u+v<=1,g[y,x]*(1-u-v)+g[y+1,x]*u+g[y,x+1]*v,g[y+1,x+1]*(u+v-1)+g[y+1,x]*(1-v)+g[y,x+1]*(1-u))
class Serie:
    def __init__(self,v,nombre,simple=None,brillo=None,clase=None,retorno=None,t=None):
        self.xy=v[:,:2];self.z=v[:,2];self.nombre=nombre;self.s,self.e=recta(self.xy).T;self.d=dV(self.s,self.e)
        a,b=ancho(self.s)
        self.centro=(self.d>=a)&(self.d<=b)
        self.sencillo=np.full(len(v),True)if simple is None else simple
        self.luz=v[:,2]if brillo is None else brillo
        self.c=np.full(len(v),2)if clase is None else clase
        self.r=retorno;self.t=t
    def ventana(self,l=76.,r=89.5,a=-3.5,b=3.5):
        return (self.s>=l)&(self.s<=r)&(self.d>=a)&(self.d<=b)
def nuevo():
    v=suelo()
    return Serie(v,'13 septiembre 2025',v[:,5]==1,v[:,3],retorno=v[:,4])
def antiguo(src=None):
    if src is None:src=os.getenv('LAZ18')
    if src:
        import laspy
        src=Path(src)
        assert sha(src)=='459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900'
        con=[]
        with laspy.open(src)as f:
            for paso in f.chunk_iterator(200000):
                x=np.array(paso.x)-437250;y=np.array(paso.y)-4572050
                i=(x>-92)&(x< -10)&(y>3)&(y<72)&(np.array(paso.withheld)==0)
                if not i.any():continue
                p=paso[i]
                con.append(np.c_[x[i],y[i],np.array(p.z)-900,p.classification,p.gps_time,p.intensity,p.number_of_returns,p.return_number])
        v=np.vstack(con)
        return Serie(v,'PNOA 2018 LAZ',v[:,6]==1,v[:,5],v[:,3],v[:,7],v[:,4])
    raise ValueError('Es necesario indicar el bloque original 436-4574 en LAZ18 para el contraste de 2018.')
def ortos():
    return {int(a):Serie(np.c_[xy,l],str(a))for a,xy,l in claridad()}
def tramos(v,l=77,r=88):
    a={}
    for bajo,alto in [(-3.1,-2.2),(-2.2,-1.4),(-1.4,-.7),(-.7,.0),(.0,.7),(.7,1.4),(1.4,2.2),(2.2,3.1)]:
        k=v.ventana(l,r,bajo,alto)
        a[f'{bajo:.1f} a {alto:.1f}']={int(n):int((v.c[k]==n).sum())for n in np.unique(v.c[k])}
    return a
if __name__=='__main__':
    print('eje',EJE[-1],pk[-2:],T[-1],N[-1])
    print('canal',CF[[0,-1]],xc(FINAL,1))
    print('cinco posiciones',np.c_[PUNTOS,ejeV(PUNTOS),*ancho(PUNTOS),mundoV(PUNTOS,0.)].round(3))
    a=antiguo();b=nuevo()
    j=a.ventana()
    print('fechas de referencia',len(a.z[j]),np.unique(a.t[j]>220.e6,return_counts=True))
    print('2018',tramos(a));print('2025',tramos(b))
    print('ortos',[(a,int(v.ventana().sum()))for a,v in ortos().items()])
    for v in [a,b]:
        print(v.nombre)
        for l,r in zip(PUNTOS-.9,PUNTOS+.9):
            j=v.ventana(l,r,-1.5,1.5)&(v.c==2)
            x=np.c_[v.s[j],v.e[j],v.d[j],v.z[j]]
            print('s',l+.9,len(x),x[np.argsort(x[:,0])].round(3).tolist())
