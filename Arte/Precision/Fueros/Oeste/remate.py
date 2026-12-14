"""Extracción de la banda alta por coherencia longitudinal y control sobre los ecos de suelo."""
from perfil import *
from scipy.interpolate import BSpline,UnivariateSpline
from scipy.spatial import cKDTree
Datos=leer(D/'Perfil.json')
ancla=np.array(Datos['eje'][0])
base_L=np.array(Datos['calle'][0])
base_B=np.array(Datos['exterior'][0])
altura=Datos['z_remate'][0]
limite=(pk>-.60)&(pk<135.)&(sep>1.70)&(sep<5.15)
pre=limite&(r>.27)&(r<1.22)&(c>0)&(c<=5)
pts=np.flatnonzero(pre)
sm=cKDTree(pk[pts,None])
def med(vec,s):
    grupos=sm.query_ball_point(pk[pts,None],s)
    return np.array([np.median(vec[pts[g]])for g in grupos])
seleccion=pts[(abs(sep[pts]-med(sep,1.35))<.53)&(abs(z[pts]-med(z,.95))<.15)]
# Cota del último eco de remate antes del acceso peatonal.
x0=float(np.min(x[seleccion]))
x1=float(ancla[0])
def splined(n,mascara=seleccion):
    k=np.r_[np.repeat(x0-.1,3),np.linspace(x0-.1,x1+1.,round((x1-x0)/n)+1),np.repeat(x1+1.,3)]
    return BSpline(k,np.eye(len(k)-4),3)
def primero():
    B=splined(1.42)
    V=B(x[seleccion])
    C=B(np.linspace(x0,x1,500),nu=2)
    T=B(x1)
    q=np.linalg.solve(V.T@V+1.8*C.T@C+100*np.outer(T,T),V.T@y[seleccion]+100*T*ancla[1])
    return BSpline(B.t,q,3)
centro0=primero()
dv=(y-centro0(x))/np.hypot(1.,centro0(x,1))
sector=(x>=x0-.04)&(x<=x1+.045)&(abs(dv)<1.25)
clase2=sector&(c==2)
if __name__=='__main__':
 print(len(pts),len(seleccion),x0,x1)
 for i in range(0,134,5):
    m=(pk>=i)&(pk<i+5)
    k=seleccion[m[seleccion]]
    if not len(k):continue
    def dmin(sel):return np.min(abs(dv[m&sel]))if any(m&sel)else -1.
    print('%3i : %3i w %.2f %.2f %.2f c2 %.2f %.2f : %5.2f %5.2f %5.2f'%(i,len(k),np.std(dv[k])*np.sqrt(12),min(dv[k]),max(dv[k]),dmin(clase2&(dv>0)),dmin(clase2&(dv<0)),np.median(z[k]),np.median(r[k]),np.median(z[k]-tri(xy[k],dem))))
