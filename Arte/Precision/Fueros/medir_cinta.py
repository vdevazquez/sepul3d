"""Contraste local del cambio de tono, independiente del ajuste de cotas en el firme."""
from paño import *
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import UnivariateSpline
# Vértices de búsqueda, leídos sobre el máximo transversal de Lectura y Lectura_Plan.
banda=np.array([[-21.6,-44.18],[-17.5,-42.68],[-12.,-40.77],[-9.,-40.07],[-6.,-40.23],[-3.,-41.73],[.0,-43.35],[3.,-45.13],[6.,-46.57],[9.,-47.15],[13.,-47.30],[16.,-47.11],[19.,-46.77],[22.,-46.08],[25.5,-44.54],[26.,-44.3]])
f=CubicSpline(banda[:,0],banda[:,1])
t01=next(q for q in leer(G/'firmes.json')if q['id']=='T01')
valid=(abs(z-rasante)<.255)&(c>=1)&(c<=4)&(abs(y-f(x))<3.25)
def medir(s,t,offset=0.,tipo='normal',umbral=7010.,peso_pts=None):
    pendiente=f(t,1)
    u=np.array([1.,pendiente]);u/=np.linalg.norm(u)
    n=np.array([-u[1],u[0]])
    o=np.array([t,f(t)])
    du=(eco[:,:2]-o)@u;dv=(eco[:,:2]-o)@n
    m=valid&(abs(du)<1.76)&(abs(dv)<2.05)
    if peso_pts is not None:m&=peso_pts
    along=np.arange(-.99,1.,.105);rr=np.arange(-1.64,1.701,.025)
    q=o+np.outer(rr,n)
    orto=np.mean(muestrear(q[:,None,:]+along[None,:,None]*u[None,None,:]),axis=(1,2))
    val=intensidad[m]
    wt=np.exp(-.5*(du[m]/.75)**2)
    wk=wt[:,None]*np.exp(-.5*((dv[m,None]-rr[None,:])/.202)**2)
    # Medias recortadas para no seguir una única señal brillante.
    fuerza=(wk.T@np.clip(val,3300.,11100.))/np.maximum(wk.sum(0),1.e-12)
    p=np.clip((fuerza-umbral)/2300.,-1.2,1.2)
    b=np.clip((orto-177.)/22.,-1.2,1.2)
    pts=np.clip(wk.sum(0)/2.2,0.,1.)
    prob=pts*p+.30*b if tipo=='normal'else p if tipo=='lidar'else b
    prob=gaussian_filter1d(prob,2)
    centr=np.flatnonzero(abs(rr)<.34)
    i=centr[np.argmax(prob[centr])]
    def borde(d):
        j=i
        while 0<=j+d<len(rr)and prob[j+d]>.0:j+=d
        return j
    k,h=borde(-1),borde(1)
    return dict(t=t,centro=o.tolist(),n=n.tolist(),inferior=q[k].tolist(),superior=q[h].tolist(),ancho=rr[h]-rr[k],maximo=prob[i],mediana_I=float(np.median(fuerza[k:h+1])),mediana_O=float(np.median(orto[k:h+1])),n_eco=int(m.sum()),margen_arriba=prob[h],margen_abajo=prob[k])
if __name__=='__main__':
 for i in np.arange(-21,26.,1):
    a=medir(0,i)
    print('%3d %6.2f %6.2f %5.2f %5.2f %6.0f %4.0f'%(i,a['inferior'][1],a['superior'][1],a['ancho'],a['maximo'],a['mediana_I'],a['mediana_O']))
