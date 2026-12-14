from metal import *
def bandas(n):
    return ((439,520),(545,641),592)if n==19 else ((189,223),(434,504),470)
def reco(n,d):
    x,y,l=vertical(n,d,*bandas(n))
    g=1.6 if n==19 else .63
    z=gaussian_filter1d(l,.18*8,axis=1)-gaussian_filter1d(l,g*8,axis=1)
    return x,y,l,z
def ordx(c,s,e,y):
    xy=c.c[0]+np.zeros_like(s)
    for k in range(4):
        obs=np.column_stack([xy,np.full_like(s,y)])
        z=c.plano(obs,1,e)[:,2]
        v=np.column_stack([s,np.full_like(s,e),z])
        xy=c.proyectar(v)[:,0]
    return xy
def pred(x19,e,v='comun'):
    c17=getcam(17,v);c19=getcam(19,v)
    s=c19.plano(np.column_stack([x19,np.full_like(x19,592)]),1,e)[:,0]
    return ordx(c17,s,e,470)
if __name__=='__main__':
 for n in (19,17):
    a=foto(n);x,y,l,z=reco(n,a)
    for cut in range(0,len(y)-48,49):
        t=np.median(z[cut:cut+49],axis=0)
        p=find_peaks(t,distance=36 if n==19 else 13,prominence=.66 if n==19 else 1.)[0]
        print(n,round(y[cut]),np.round(x[p],2).tolist())
    if n==19:
        m=(y>552)&(y<634)
        avg=np.median(z[m],axis=0)
        print('x prom',np.round(x[find_peaks(avg,distance=28,prominence=.35)[0]],2).tolist())
        x19=np.array([446.,451.1,456.0,461.8,468.,473.1,479.4,484.2,489.4,494.5,499.6,504.9,509.9,512.5])
        for e in(-.15,-.32,-.48,-.64,-.80):
            print(e,np.round(pred(x19,e),2).tolist())
