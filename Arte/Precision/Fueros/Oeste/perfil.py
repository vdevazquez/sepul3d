"""Cotas de contraste con el eje de Fueros y la barrera OSM en el lado de la caída."""
from datos import *
from scipy.ndimage import median_filter
from scipy.interpolate import CubicSpline
x,y,z,c,I,Rc,Gc,Bc=leerobs()
xy=np.c_[x,y]
pt=sh.points(xy)
s1=sh.line_locate_point(vial,pt)
sep=sh.distance(vial,pt)*np.sign(np.interp(x,via[:,0],via[:,1])-y)
# Separación normal positiva hacia el sur. La abscisa crece hacia el oeste.
contacto=np.array(leer(D/'Perfil.json')['eje'][0])
k0=vial.project(sh.Point(contacto));pk=k0-s1
s=np.arange(-18.,244.5,.50)
def apoyo(u):
    v=z[(abs(pk-u)<1.25)&(abs(sep)<1.)&(c==2)]
    return np.median(v) if len(v)>0 else np.nan
h=np.array([apoyo(u)for u in s])
k=np.isfinite(h)
Z0=np.interp(pk,s[k],h[k]);r=z-Z0
m=(sep>1.4)&(sep<7.1)
alto=m&(r>.475)&(r<1.18)&(c>=2)&(c<=5)
pie=m&(r<-.48)
piso=(abs(sep)<7.1)&(abs(r)<.30)&(c>0)&(c<6)
dominio=(x>=alineacion[:,0].min())&(x<=alineacion[:,0].max())
a=sh.distance(traza,pt)*np.sign(y-np.interp(x,alineacion[::-1,0],alineacion[::-1,1]))
if __name__=='__main__':
 for u in range(0,236,5):
    g=(pk>=u)&(pk<u+5)
    p=g&alto
    f=g&pie
    q=g&piso&(sep>=1.)
    n=vial.interpolate(k0-u-2.5)
    print('%3i %5.1f %5.1f %5.2f : %3i %4.2f %4.2f %4.2f |%5.2f %5.2f %5.2f'%(u,n.x,n.y,apoyo(u+2.5),p.sum(),np.median(sep[p])if p.any()else -1,np.median(r[p])if p.any()else -1,np.median(a[p])if (p&dominio).any()else -1,np.max(sep[q])if q.any()else -1,np.min(sep[f])if f.any()else -1,np.median(r[f])if f.any()else -1))
