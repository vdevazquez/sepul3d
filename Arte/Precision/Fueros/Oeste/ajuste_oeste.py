"""Dos niveles de remate. El giro en planta y la incógnita del espesor se ajustan a los ecos."""
from remate import *
from scipy.optimize import minimize,LinearConstraint
from scipy.interpolate import make_smoothing_spline
centroide=(53.123+53.731)*-.5
# Cotas cercanas a la transición, tomados los pares superiores de cada lado del cambio.
pon=np.flatnonzero(pre&(x> -53.13)&(x< -52.94)&(z>76.29))
ori=np.flatnonzero(pre&(x< -53.70)&(x> -53.95)&(z>75.95))
assert len(pon)==2 and len(ori)==3
def cota_lado(izq):
    # La separación entre los dos últimos grupos resueltos queda sin cota intermedia observada.
    q=seleccion[(x[seleccion]<centroide)==izq]
    if izq:q=np.union1d(q,ori)
    else:q=np.union1d(q,pon)
    t=np.unique(x[q])
    zt=np.array([np.median(z[q][x[q]==u])for u in t])
    w=np.ones(len(t))
    ancla=np.zeros(len(t))
    ancla[np.isin(t,x[ori if izq else pon])]=4.5
    if not izq:
        t=np.r_[t[t<x1],x1]
        zt=np.r_[zt[:len(t)-1],altura]
        ancla=np.r_[ancla[:len(t)-1],1.e4]
        w=np.ones(len(t))
    for _ in range(5):
        f=make_smoothing_spline(t,zt,w+ancla,lam=.99)
        w=1./np.sqrt(1.+((f(t)-zt)/.055)**2)
    return f
altW,altE=cota_lado(True),cota_lado(False)
def techo(X):
    return np.where(X<centroide,altW(np.minimum(X,-53.731)),altE(np.maximum(X,-53.123)))
r0=z-techo(x)
cima=np.flatnonzero(pre&(x>=x0)&(x<=x1)&(abs(dv)<.52)&(abs(r0)<.121))
elegido=np.zeros(len(x),bool);elegido[cima]=True
def ventana(t):
    return np.clip((t-centroide)*1.01+.5,0.,1.)
def prom_w():
    valores=[]
    for izq in (True,False):
        med=[]
        for u in range(0,133,5):
            k=cima[(pk[cima]>=u)&(pk[cima]<u+5)&((x[cima]<centroide)==izq)]
            if len(k)>=7:med.append(np.std(dv[k],ddof=1)*np.sqrt(12.))
        valores.append(np.median(med))
    return np.round(valores,2)
ancho_W,ancho_E=prom_w()
def nominal(t):
    return .5*(ancho_W+(ancho_E-ancho_W)*ventana(t))
def fit():
    B=splined(1.38);n=len(B.t)-4
    ts=np.linspace(x0,x1,380)
    V=B(ts)
    q=np.r_[np.linalg.lstsq(V,centro0(ts),rcond=None)[0],np.linalg.lstsq(V,nominal(ts),rcond=None)[0]]
    J=B(ts,nu=2)
    K=J.T@J
    G=V.T@V
    h=V.T@nominal(ts)
    up=cima
    W=B(x[up])
    E=B(x[clase2]);sgn=np.sign(dv[clase2])
    m0=E.shape[0]
    pin=B(x1)
    anchaje=np.vstack([np.r_[pin,np.zeros(n)],np.r_[np.zeros(n),pin]])
    pos=[ancla[1],np.linalg.norm(base_L-base_B)/2.]
    for _ in range(2):
        Ny=np.hypot(1.,B(x[up],nu=1)@q[:n])
        Nc=np.hypot(1.,B(x[clase2],nu=1)@q[:n])
        A=W/Ny[:,None]
        d=y[up]/Ny
        def f(q):
            a,b=q[:n],q[n:]
            r=d-A@a
            e=np.maximum(0,abs(r)-W@b+.01)
            k=1.8*K@a
            j=.45*K@b+2.*(G@b-h)
            y0=.5*a@k+.225*b@K@b+b@G@b-2.*b@h+.15*r@r+4.*e@e
            grad=np.r_[k-A.T@(.3*r+8.*e*np.sign(r)),j-8.*W.T@e]
            return y0,grad
        M=np.column_stack([sgn[:,None]*E/Nc[:,None],E])
        limit=sgn*y[clase2]/Nc-.030
        ob=[LinearConstraint(M,-np.inf,limit),LinearConstraint(anchaje,pos,pos),LinearConstraint(np.column_stack([np.zeros_like(V),V]),.218,.493)]
        sol=minimize(f,q,jac=True,constraints=ob,method='SLSQP',options={'ftol':1.e-8,'maxiter':330})
        assert sol.success,sol.message
        q=sol.x
    return BSpline(B.t,q[:n],3),BSpline(B.t,q[n:],3)
def secciones(Y,H):
    # Se conserva el corte del sector anterior y el último pulso apoyado del lado del camino.
    def sector(a,b):
        t=np.linspace(a,b,280)
        d=np.r_[0.,np.cumsum(np.hypot(np.diff(t),np.diff(Y(t))))]
        return np.interp(np.linspace(0,d[-1],round(d[-1]/.36)+1),d,t)
    v=np.r_[sector(x0,-53.731),sector(-53.123,x1)]
    P=np.c_[v,Y(v)]
    W=H(v)
    N=np.c_[-Y(v,nu=1),np.ones(len(v))]
    D=N*W[:,None]/np.linalg.norm(N,axis=1)[:,None]
    L=P+D;B=P-D
    L[-1]=base_L;B[-1]=base_B;P[-1]=ancla
    zt=techo(v);zt[-1]=altura
    return P,L,B,zt
if __name__=='__main__':
 Y,H=fit()
 P,L,B,zt=secciones(Y,H)
 m=sh.Polygon(np.vstack([L,B[::-1]]));r1=sh.distance(m,pt)
 print(ancho_W,ancho_E,len(cima),stats(r0[cima]))
 print(len(P),P[0],P[-1],max(abs(Y(P[:,0],2))))
 print('validez',m.is_valid,'eco',stats(r1[cima]),'c2',np.min(r1[c==2]),'zona',m.area)
 print('ancho',stats(2*H(P[:,0])))
 print('altura',stats(zt-tri(L,dem)))
 print('tangente',np.round(np.c_[P[-4:],L[-4:],B[-4:]],4))
 print('empalme',np.round(np.c_[P,zt][abs(P[:,0]-centroide)<1.1],4))
 guardar(D1/'Preperfil.json',dict(x=P[:,0].round(7).tolist(),y=P[:,1].round(7).tolist(),Z=zt.round(7).tolist(),calle=L.round(7).tolist(),exterior=B.round(7).tolist()))
