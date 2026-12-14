from pelayo import *
from scipy.interpolate import PchipInterpolator as pchip
from scipy.ndimage import gaussian_filter1d
MESA=base_grid()
tramos=np.linspace(56.,85.8,291)
def curva(d):
    ds=ELI[:,3]if d<0 else ELI[:,4]if d>0 else np.zeros(len(ELI))
    xy=ELI[:,1:3]+ELI[:,6:8]*ds[:,None]
    t=pchip(ELI[:,0],xy,axis=0)(tramos)
    z=gaussian_filter1d(interp(MESA,t),3.)
    return sez(np.c_[t,z])
DERECHA=curva(-1)
CENTRO=curva(0)
def dist(c,arista,perc):
    m=c.proyectar(arista)
    vis=(arista-c.o)@c.R[2]>1.4
    p=m[:-1];u=np.diff(m,axis=0)
    a=perc[:,None,:]-p
    b=(a*u).sum(axis=2)/np.maximum(.00001,(u*u).sum(axis=1))
    b=np.clip(b,0.,1.)
    r=p[None,:,:]+u*b[:,:,None]-perc[:,None,:]
    w=np.linalg.norm(r,axis=2)
    w[:,~(vis[:-1]&vis[1:])]=1.e5
    k=np.argmin(w,axis=1)
    row=np.arange(len(perc))
    t=tramos[k]+b[row,k]*(tramos[k+1]-tramos[k]);q=r[row,k]
    return q,t
def ajustar(modo='todos',nombre='comun',inicio=None,quitar=None,fl=1.,ex=(),peso=1.):
    aristas=LIMITE_D[:10];centrales=VALLE
    if quitar is not None:aristas=np.delete(aristas,quitar,axis=0)
    def control(c):
        fallos=[]
        if modo not in ['centro','libre','altura']:fallos.extend((dist(c,DERECHA,aristas)[0]/11.*peso).ravel())
        if modo not in ['derecha','libre','altura']:fallos.extend((dist(c,CENTRO,centrales)[0]/14.*peso).ravel())
        if modo not in ['libre','sin_altura']:
            pos=xyz(c.o);fallos.append((pos[2]-interp(MESA,pos[None,:2])[0]-1.56)/.29)
        return np.array(fallos)
    c,r=orientar(j[nombre],ampliar=control,inicio=inicio,fl=fl,excluir=ex)
    for key,m,obs in [('lados',DERECHA,LIMITE_D),('valle',CENTRO,VALLE)]:
        q,t=dist(c,m,obs);r[key]=dict(estacion=red(t,3),residuo_px=red(np.linalg.norm(q,axis=1),2),err=red(q,3))
    return c,r
def mostrar(r):
    print('pk_ojo',np.round(r['pk_y_e'],1),r['ojo_sobre_el_suelo'],'error',r['mediana_px'],'coste',r['coste'])
    print('estaciones',np.round(r['lados']['estacion'],2),'error',np.round(r['lados']['residuo_px'],1))
    print('central',np.round(r['valle']['estacion'],2),'error',np.round(r['valle']['residuo_px'],1))
if __name__=='__main__':
    a={}
    for mode in ['todos','sin_altura','derecha','centro','altura','libre']:
        q,r=ajustar(mode);a[mode]=r
        print(mode,q.o,q.f)
        mostrar(r)
    salvar('Camara_con_banda.json',dict(foto=F30,perfiles=a))
