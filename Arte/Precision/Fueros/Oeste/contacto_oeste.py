"""Secciones de terreno. Conserva la malla vigente salvo desacuerdo significativo con el firme."""
from ajuste_oeste import *
pr=leer(D1/'Preperfil.json')
P=np.column_stack([pr['x'],pr['y']])
L,B,H=[np.array(pr[k])for k in ('calle','exterior','Z')]
ext=sh.Polygon(np.vstack([L,B[::-1]]))
ala=sh.LineString(L)
inv=sh.LineString(B)
pks=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(L[::-1],axis=0),axis=1))][::-1]
u=pks[0]-sh.line_locate_point(ala,pt)
v=sh.distance(ala,pt)*np.sign(y-np.interp(x,L[:,0],L[:,1]))
zref=np.interp(u,pks[::-1],H[::-1])
m=(v>0)&(v<1.95)&(zref-z>.45)&(zref-z<1.10)&(c==2)&(x>x0-.7)&(x<x1+.5)
def ajuste(a):
    sel=m&(abs(u-a)<1.92)
    M=np.c_[np.ones(sel.sum()),u[sel]-a,v[sel]]
    w=np.exp(-.5*((u[sel]-a)/.83)**2-.5*(v[sel]/.65)**2)
    w=w/np.sum(w)
    w1=w.copy()
    for _ in range(5):
        q=np.linalg.solve(M.T@(w1[:,None]*M)+np.diag([0.,.004,.033]),M.T@(z[sel]*w1))
        w1=w/np.sqrt(1.+((M@q-z[sel])/.03)**2)
    return [q[0],q[1],q[2],np.min(np.linalg.norm(M[:,1:],axis=1)),sel.sum()]
control=np.array([ajuste(q)for q in pks])
Z=control[:,0];zed=tri(L,dem)
if __name__=='__main__':
 print(stats(zed-Z),stats(control[:,3]),stats(control[:,4]))
 print(stats(zed),stats(H-Z))
 for k in range(0,134,5):
    sel=(pks>=k)&(pks<k+5)
    ang=np.gradient(zed,pks)
    cm=m&(u>=k)&(u<k+5)
    ev=tri(xy[cm],dem)-z[cm]
    print('%3d z %5.2f %5.2f : %+.2f %+.2f : p %.2f : e %3i %+.2f %+.2f'%(k,np.median(Z[sel]),np.median(H[sel]-Z[sel]),min((zed-Z)[sel]),max((zed-Z)[sel]),np.max(abs(ang[sel])),sum(cm),min(ev),max(ev)))
