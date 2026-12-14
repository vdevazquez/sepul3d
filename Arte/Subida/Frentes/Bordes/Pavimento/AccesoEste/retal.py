"""Ensayo aislado de rasante a partir del vuelo. No usa fotografía ni altera la cuadrícula activa."""
from control import *
from scipy.optimize import least_squares
from scipy.spatial.distance import cdist
from shapely import points, distance
from hashlib import sha256
import itertools
src=P.parents[4]
def rejilla():
    return np.array(leer('../../../../../Nube/suelo2025.json'),float)
def interp(g,p):
    f=(152.5-p[:,1])*2
    r=(152.5+p[:,0])*2
    i=f.astype(int);j=r.astype(int)
    u=f-i;v=r-j
    return np.where(u+v<=1,g[i,j]*(1-u-v)+g[i+1,j]*u+g[i,j+1]*v,
                           g[i+1,j+1]*(u+v-1)+g[i+1,j]*(1-v)+g[i,j+1]*(1-u))
def pesos(u):
    q=np.clip(u,0.,1.);return q*q*(3.-2.*q)
def fit(z,limites=(-1.8,2.5,2.4,5.5),extra=None):
    s,e=z.SE.T;si,sf,ei,ef=limites
    k=z.clase2&(s>=si)&(s<sf)&(e>=ei)&(e<=ef)
    if extra is not None:k=k&extra
    x=e[k];y=z.z[k]
    assert len(y)>6
    m=least_squares(lambda b:b[0]+b[1]*(x-2.4)-y,[np.median(y),0.],loss='soft_l1',f_scale=.03)
    return m.x,dict(n=int(k.sum()),residuo_m=q(np.quantile(abs(m.fun),[.5,.95,1.])),coef=q(m.x),
        limites=limites,simples=int((z.n[k]==1).sum()),pulso_primero_ultimo=q([z.p[k].min(),z.p[k].max()]))
def perfil(z):
    s,e=z.SE.T
    k=z.clase2&(s>=-3)&(s< -2.)&(e>.0)&(e<=2.6)
    x=e[k]-2.4;y=z.z[k]
    m=np.polyfit(x,y,1)
    return m[0],dict(n=int(k.sum()),simples=int((z.n[k]==1).sum()),pendiente=q(m[0]),cota_m=q(m[1]),
        residuo_m=q(np.quantile(abs(np.polyval(m,x)-y),[.5,.95,1.])),ecos=q(np.c_[s[k],e[k],y]))
def vertices(g0,z,modelo,di=1.65,df=4.2,lim=.55,beta=None):
    ids=np.array(list(itertools.product(range(185,240),range(135,190))))
    i,j=ids.T
    X=np.c_[.5*j-152.5,152.5-.5*i]
    a=se(X);s,e=a.T
    d=cKDTree(z.SE[z.clase2]).query(a)[0]
    f=points(a);g=G[394].union(G[396])
    b=distance(g.boundary,f)*np.where(contains_xy(g,s,e),-1.,1.)
    peso=pesos((d-.75)/(di-.75))*pesos((s-.7)/1.2)*pesos((e+1.6)/1.4)*pesos((df+1.8-e)/1.8)
    peso*=pesos((6.5-s)/1.5)*(b>=-.48)
    # A espaldas del pie, exclusivamente bajo y detrás de la escalera, la caída
    # se acota con la de los apoyos del costado sur. Sensibilidad en evaluar.py.
    if beta is None:beta=perfil(z)[0]
    est=modelo[0]+np.where(e<2.4,beta,modelo[1])*(e-2.4)
    original=g0[i,j]
    delta=np.minimum(est-original,0.)*peso
    # Extender bajo el edificio de la manera mínima que evita una pared interior de tierra.
    # Ningún nodo exterior nuevo, ningún dato de suelo alterado.
    base=delta<-.001
    bajo=(b<-.48)&(d>.75)
    if lim is not None:
        trans=np.min((original[base]+delta[base])[None,:]+lim*cdist(X[bajo],X[base]),axis=1)
        delta[bajo]=np.minimum(trans-original[bajo],0.)
    delta=np.round(delta,6)
    utiles=delta<=-.001
    assert (d[utiles]>.75).all()
    ii,jj=ids[utiles].T
    g=g0.copy()
    g[ii,jj]=np.round(g0[ii,jj]+delta[utiles],6)
    assert not np.any((g-g0)>1.e-8)
    return g,dict(n=int(utiles.sum()),dmin=q(d[utiles].min()),delta=q(np.quantile(delta[utiles],[0,.5,1.])),
                  bmin_bmax=q([b[utiles].min(),b[utiles].max()]))
def retal(g0,g,z):
    cambio=np.where(g!=g0)
    celdas=sorted({(int(i+t),int(j+r))for i,j in zip(*cambio) for t,r in itertools.product([-1,0],repeat=2)})
    obs=z.w.xy[z.w.c==2]
    soportes=set(zip(np.floor((152.5-obs[:,1])*2).astype(int),np.floor((152.5+obs[:,0])*2).astype(int)))
    assert not soportes.intersection(celdas)
    assert np.max(abs(interp(g,obs)-interp(g0,obs)))<1.e-10
    vertices=[];indice={};caras=[]
    def idx(i,j):
        if(i,j)not in indice:
            indice[i,j]=len(vertices)
            vertices.append([.5*j-152.5,152.5-.5*i,float(g[i,j])])
        return indice[i,j]
    for i,j in celdas:
        a=idx(i,j);b=idx(i+1,j);c=idx(i,j+1);d=idx(i+1,j+1)
        caras.extend([[a,b,c,0],[b,d,c,0]])
    V=np.array(vertices,dtype=np.float32)
    T=np.array(caras)[:,:3]
    v=V[T];N=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    assert np.all(N[:,2]==.25)
    assert len(vertices)-2*len(celdas)<=4
    return dict(celdas=celdas,vertices=vertices,triangulos=caras)
def prueba(z,g0,g):
    pl=se(np.array(np.meshgrid(np.arange(-76.6,-68.9,.025),np.arange(42,48,.025))).reshape((2,-1)).T)
    p=points(pl)
    ggh=G[394].union(G[396])
    d=distance(ggh,p)
    libre=(d>.275)&(distance(H,p)>.275)
    obs=(d>0.)&(distance(H,p)>0.)
    pasos=xy(pl)
    def Hxy(gg):return interp(gg,pasos)
    def pte(gg):
        return np.rad2deg(np.arctan(np.sqrt(sum(((interp(gg,pasos+a)-interp(gg,pasos-a))/.01)**2 for a in ([.005,0.],[0.,.005])))))
    z0,z1=Hxy(g0),Hxy(g)
    p0,p1=pte(g0),pte(g)
    movido=abs(z0-z1)>.001
    out={}
    for name,d in [('todo',movido),('exterior',movido&obs),('libre',movido&libre)]:
        def f(u):return q(np.quantile(u[d],[0,.5,.95,1.]))
        out[name]=dict(n=int(d.sum()),m2=q(d.sum()*.025**2),delta=f(z0-z1),p_antes=f(p0),p_despues=f(p1),
          antes_30=int(np.sum(d&(p0>30))),despues_30=int(np.sum(d&(p1>30))),
          maximo_xy=q(pasos[np.argmax(np.where(d,p1,-1))]))
    return out
if __name__=='__main__':
    z=Zona(sys.argv[1]);g0=rejilla()
    m,f=fit(z);g,h=vertices(g0,z,m);piece=retal(g0,g,z)
    print(f,h,len(piece['celdas']));print(prueba(z,g0,g))
    if '--guardar'in sys.argv:guardar('Rasante_estudio.json',piece)
