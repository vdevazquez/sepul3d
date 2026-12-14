"""Elección del borde interior para reducir triángulos muy agudos junto a los retornos del firme."""
from contacto import *
def umbrales():
    m=C2&(x>=-18)&(x<=20.8)&(D0>.3)&(D0<4.)
    obs=eco[m,:3]
    emax=np.abs(obs[:,2]-tri(obs[:,:2],dem))
    def energia(p,q,normal):
        v=q-p
        if not np.any(v):return 0.
        delta=obs[:,:2]-p
        f=np.clip(delta@v/(v@v),0.,1.)
        rho=np.linalg.norm(delta-np.outer(f,v),axis=1)
        pendiente=emax/np.maximum(rho,.002)
        sel=(delta@normal>0.)
        suma=np.maximum(0.,pendiente[sel]-.152)
        return 140.*np.sum(suma**2)
    anterior={None:(0,[])}
    for j in range(270,346):
        t=(j-305)*.5+np.arange(3)*.25
        yy=yc(t);u=np.hypot(1.,yc(t,1))
        lim0=np.ceil(np.max(yy+.835*u)*2)/2
        lim1=np.ceil(np.max(yy+1.78*u)*2)/2
        if j>=343:lim0=lim1=-53.
        opciones={}
        for upper in np.arange(lim0,lim1+.1,.5):
            p=np.array([t[0],upper]);q=np.array([t[-1],upper])
            sep=eje.distance(sh.LineString([p,q]))
            if sep<.7:continue
            altura=float(np.min((upper-yy)/u))
            coste=energia(p,q,np.array([0.,-1.]))+.035*(altura-1.28)**2+.01*max(0.,altura-1.3)
            candidatos=[]
            for prev,(s,hist) in anterior.items():
                dx=0 if prev==None else prev-upper
                v=energia(p,p+[0.,dx],np.array([np.sign(-dx),0.]))
                candidatos.append((s+v+coste+.007*abs(dx),hist+[upper]))
            opciones[upper]=min(candidatos)
        assert opciones,j
        anterior=opciones
    return min(anterior.values())[1]
