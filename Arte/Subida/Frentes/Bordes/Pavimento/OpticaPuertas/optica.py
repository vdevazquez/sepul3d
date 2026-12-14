"""Ajuste fotogramétrico de observaciones numéricas. Sin modificar geometría de juego."""
import numpy as np
from scipy.optimize import least_squares
from referencias import *
from pathlib import Path
import json
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
class Camara:
    def __init__(self,datos,kf,numero,centro=(0.,0.)):
        self.numero=numero
        self.f,self.k=kf
        self.c=np.array([480,CAM[numero][1]/2])+centro
        self.o=datos[:3]
        self.a=datos[3:]
        a,b,r=np.deg2rad(self.a)
        d=np.array([np.cos(a),np.sin(a),0.])
        f=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
        v=np.array([np.sin(a)*np.sin(b),-np.cos(a)*np.sin(b),-np.cos(b)])
        self.R=np.stack([d*np.cos(r)-v*np.sin(r),d*np.sin(r)+v*np.cos(r),f])
    def proyectar(self,puntos):
        p=(puntos-self.o)@self.R.T
        v=p[...,:2]/p[...,2:3]
        return self.c+v*self.f*(1+self.k*(v*v).sum(axis=-1,keepdims=True))
    def inversa(self,p,iteraciones=4):
        v=(p-self.c)/self.f
        a=(v*v).sum(axis=-1,keepdims=True)
        b=1.
        for _ in range(iteraciones):b=1/(1+self.k*a*b*b)
        return v*b
    def rayos(self,p):
        v=self.inversa(p)
        d=v@self.R[:2]+self.R[2]
        return d/np.linalg.norm(d,axis=-1,keepdims=True)
    def lineas(self,p1,p2,eje):
        x1=self.inversa(p1,2)
        x2=self.inversa(p2,2)
        u=self.R.T[eje]
        v=u[:,:2]-x1*u[:,2:3]
        m=(x2-x1)
        return self.f*(v[:,0]*m[:,1]-v[:,1]*m[:,0])/np.linalg.norm(v,axis=1)
    def plano(self,p,dim,val):
        d=self.rayos(p)
        return self.o+d*((val-self.o[dim])/d[...,dim])[...,None]
def cruce(camaras,obs):
    rayos,origenes=[],[]
    for n,v in obs.items():
        if n in camaras:
            rayos.append(camaras[n].rayos(v));origenes.append(camaras[n].o)
    if len(rayos)<2:return None
    d=np.array(rayos)
    I=np.eye(3)[None]-d[:,:,None]*d[:,None,:]
    V=np.linalg.solve(I.sum(0),np.einsum('ijk,ik->j',I,np.array(origenes)))
    ang=np.rad2deg(np.arccos(np.clip(np.min(d@d.T),-1,1)))
    return V,ang
class Ajuste:
    def __init__(self,lado,nums=None,excluir=(),mult=1.,focal=1.,centro=(0.,0.),fixf=False,con_apoyo=True,variar=None,muro=-.16,apoyar=True):
        self.lado=lado
        self.muro=muro
        self.perfil=None
        if apoyar and lado=='O':
            perfil=json.loads((ROOT/'Superficies.json').read_text())['O']['perfil']
            self.perfil=np.array(perfil).T
        self.nums=list(nums or ([17,19] if lado=='O' else [25,28,41,4]))
        self.pos=dict(zip(self.nums,range(len(self.nums))))
        self.centro=centro;self.fixf=fixf
        self.grupos=list(dict.fromkeys(CAM[n][4]for n in self.nums))
        grupos=[next(n for n in self.nums if CAM[n][4]==g)for g in self.grupos]
        self.lente=np.array([[CAM[j][2]*focal,0.]for j in grupos],float)
        self.slente=np.array([[.05 if fixf else CAM[j][3],.00005 if fixf else .023]for j in grupos],float)
        self.offS=6*len(self.nums);self.offP=self.offS+2*len(self.grupos)
        self.init=np.r_[np.ravel([CAM[j][0]for j in self.nums]),self.lente.ravel()]
        self.lineas={}
        for n in self.nums:
            line=LINEAS[n]
            self.lineas[n]=np.array([m[2][0]for m in line]),np.array([m[2][1]for m in line]),np.array(['SEZ'.index(m[0])for m in line]),np.array([m[1]for m in line])
        alt=[p for p in (PON if lado=='O' else LEV) if p[0]not in excluir and set(p[4])&set(self.nums)]
        libre=[p for p in (APOYO_O if lado=='O' else APOYO_E) if p[0]not in excluir and len(set(p[2])&set(self.nums))>=2]if con_apoyo else []
        self.gcp=np.array([p[1]for p in alt],float)
        self.dgcp=np.array([p[2]for p in alt],float)*mult
        self.ids=[p[0]for p in alt+libre]
        self.nctrl=len(alt)
        self.obs={}
        for n in self.nums:
            pts=[(i,a[-1][n],a[-2]) for i,a in enumerate(alt+libre) if n in a[-1]]
            self.obs[n]=np.array([a[0]for a in pts]),np.array([a[1]for a in pts],float),np.array([a[2]for a in pts],float)
        if variar is not None:
            self.gcp+=variar.normal(size=self.gcp.shape)*self.dgcp
            for n,(i,p,k)in self.obs.items(): p+=variar.normal(size=p.shape)*k[:,None]
        self.init=np.r_[self.init,self.gcp.ravel()]
        # Orientación previa solo con puntos en coordenadas de referencia.
        if libre:
            sinlibre=Ajuste(lado,nums,excluir,mult,focal,centro,fixf,False)
            sinlibre.calcular(40)
            self.init[:self.offP]=sinlibre.res.x[:self.offP]
            aux=np.array([cruce(sinlibre.camaras,p[2])[0]for p in libre])
            self.init=np.r_[self.init,aux.ravel()]
        self.varias=libre
    def parametrizar(self,x):
        lente=x[self.offS:self.offP].reshape(-1,2)
        camaras={n:Camara(x[6*i:6*i+6],lente[self.grupos.index(CAM[n][4])],n,self.centro)for i,n in enumerate(self.nums)}
        return camaras,lente,x[self.offP:].reshape(-1,3)
    def residuo(self,x,raw=False):
        camaras,lente,referencias=self.parametrizar(x)
        a=[((lente-self.lente)/self.slente).ravel(),((referencias[:len(self.gcp)]-self.gcp)/self.dgcp).ravel()]
        medidas={}
        for n,c in camaras.items():
            i,p,sg=self.obs[n]
            r=c.proyectar(referencias[i])-p
            p1,p2,eje,sigma=self.lineas[n]
            d=c.lineas(p1,p2,eje)
            a.extend([(r/sg[:,None]).ravel(),d/sigma]);medidas[n]=(i,r,d)
            if self.perfil is not None and n in BASE_O:
                Q=c.plano(np.array(BASE_O[n]),1,self.muro)
                dz=Q[:,2]-np.interp(Q[:,0],*self.perfil)
                a.append(dz/.073)
        return medidas if raw else np.concatenate(a)
    def calcular(self,iteraciones=65):
        self.res=least_squares(self.residuo,self.init,x_scale='jac',loss='soft_l1',f_scale=2.3,max_nfev=iteraciones)
        self.camaras,self.params,self.pts=self.parametrizar(self.res.x)
        self.muestras=self.residuo(self.res.x,True)
        return self
    def mostrar(self,detalle=True):
        print(self.lado,self.res.nfev,self.res.cost,self.res.optimality)
        for n,c in self.camaras.items():
            i,r,d=self.muestras[n]
            print('cam',n,np.r_[c.o,c.a,c.f,c.k].round(4),'q50 q90',np.quantile(np.linalg.norm(r,axis=1),[.5,.9]).round(2),'lineas',d.round(1))
        if detalle:
            for j,q in enumerate(self.ids):
                t=[];out=[]
                if j<self.nctrl:t='d cm '+str(((self.pts[j]-self.gcp[j])*100).round().astype(int).tolist())
                for n,(i,r,d)in self.muestras.items():
                    if j not in i:continue
                    a,b=r[i==j][0]
                    out.append('%d:%+.1f/%+.1f'%(n,a,b))
                print(q,*self.pts[j].round(2),t,' '.join(out))
if __name__=='__main__':
    for n in ['O','E']:
        t=Ajuste(n).calcular();t.mostrar()
