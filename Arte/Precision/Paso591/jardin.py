"""Diagnóstico en la cara del jardín, solo referencias de borde, sin identificadores."""
from base import *
frente=np.array([[-8.4865,80.9915],[-9.7865,82.8015],[-16.6465,93.232],[-19.2365,96.992],[-26.377,92.172]])
eje=sh.LineString(frente)
ejes=[sh.LineString((a,b))for a,b in zip(frente,frente[1:])]
abscisas=np.r_[0,np.cumsum(sh.length(ejes))]
dirs=np.diff(frente,axis=0)/np.diff(abscisas)[:,None]
normales=np.stack([-dirs[:,1],dirs[:,0]],1)
def estacion(s,d):
    s=np.array(s);i=np.clip(np.searchsorted(abscisas[1:],s),0,len(ejes)-1)
    return frente[i]+dirs[i]*(s-abscisas[i])[...,None]+normales[i]*np.array(d)[...,None]
def proyectar(p):
    p=np.asarray(p);pt=sh.points(p)
    s=sh.line_locate_point(eje,pt)
    n=normales[np.clip(np.searchsorted(abscisas[1:],s),0,len(ejes)-1)]
    v=p-estacion(s,0)
    d=np.linalg.norm(v,axis=1)*np.sign(np.sum(v*n,axis=1))
    return np.c_[s,d]
ecos=observaciones('Jardin')
x,y,z,c=ecos[:,:4].T
s,d=proyectar(ecos[:,:2]).T
puntos=leer(T/'AL.json')['fotogramas']['6447']['lecturas']
if __name__=='__main__':
    print(abscisas)
    print('s  calle exterior        linde              interior ancho   interior 2m              ecos cl1/3/4/5')
    for l in np.arange(0,eje.length,1):
        m=(s>=l)&(s<l+1)
        out=[]
        for a,b in [(-1.5,-.35),(-.35,.35),(.35,1.),(1.,2.)]:
            o=z[m&(d>=a)&(d<b)&(c==2)]
            out.append((f'{len(o):2} {min(o):5.2f} {max(o):5.2f}' if len(o)else '').ljust(16))
        u0=m&(abs(d)<.6)&(c!=2)&(z<84)
        print(f'{l:4}',*out,' | ',','.join(f'{int(k)}:{len(z[u0&(c==k)])} {min(z[u0&(c==k)]):.1f}..{max(z[u0&(c==k)]):.1f}'for k in np.unique(c[u0])))
    print('rayos')
    for t in puntos:
        X,Y,Z=t['xyz'];(ll,dd),=proyectar([[X,Y]])
        if X>-15 or Y>100:continue
        cerca=np.hypot(X-x,Y-y)<.75
        print(t['pixel'],round(ll,2),round(dd,2),round(Z,2),', '.join(f'{int(k)}:{len(z[cerca&(c==k)])} {min(z[cerca&(c==k)]):.1f}..{max(z[cerca&(c==k)]):.1f}'for k in np.unique(c[cerca])))
