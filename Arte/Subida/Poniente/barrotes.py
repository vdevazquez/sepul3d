from escala import *
from fase import reco,pred
from scipy.interpolate import CubicSpline
def alineados(n,d,ini,fin,ref,dx=0.125,show=False):
    x,y,l=vertical(n,d,*(((438.,520.),(545.,641.),592)if n==19 else ((189,223),(434,504),470)),step=dx)
    s=1.6 if n==19 else .65
    t=gaussian_filter1d(l,.14/dx,axis=1)-gaussian_filter1d(l,s/dx,axis=1)
    mask=(x>462)&(x<507) if n==19 else (x>201)&(x<219)
    mejor=(-1,None,None)
    for slope in np.linspace(-.04,.04,41):
        v=(y>=ini)&(y<fin)
        X,Y=np.meshgrid(x,y[v])
        W=map_coordinates(t,np.array([(Y-y[0])/.20,(X+slope*(Y-ref)-x[0])/dx]),order=1,mode='nearest')
        # Buscar el vector más persistente dentro de las barras.
        h=np.median(W,axis=0)
        v=h[mask]
        q=W[:,mask]
        sen=np.median(q@v/np.maximum(np.linalg.norm(q,axis=1)*np.linalg.norm(v),1.e-8))
        if sen>mejor[0]:mejor=(sen,slope,h)
    a,b,h=mejor
    if show:
        print(n,ini,fin,'coh',round(float(a),2),'pend',round(float(b),3))
        idx=find_peaks(h,prominence=.58,distance=(3.2 if n==19 else 1.35)/dx)[0]
        print('picos',np.c_[x[idx],h[idx]].round(2).tolist())
    return x,h,b
def ajustar(d):
 s={}
 for n in (17,19):
    ini,fin,ref=(438,468,470)if n==17 else (552,595,592)
    x,h,b=alineados(n,d[n],ini,fin,ref,show=True)
    s[n]=x,h
 c17=getcam(17);c19=getcam(19)
 x=np.arange(201.,218.,.025)
 f=CubicSpline(*s[17]);g=CubicSpline(*s[19])
 r=[]
 for e in np.arange(-.78,.0,.002):
    u=c17.plano(np.c_[x,x*0+470.],1,e)[:,0]
    y=ordx(c19,u,e,592)
    mask=(y>444.)&(y<509.)
    if mask.mean()<.72:continue
    a=f(x[mask]);b=g(y[mask])
    k=np.corrcoef(a,b)[0,1]
    r.append([e,k,y[0],y[-1]])
 v=np.array(r)
 for i in find_peaks(v[:,1],prominence=.17)[0]:print(v[i].round(3))
if __name__=='__main__':
 d={n:foto(n)for n in (17,19)}
 ajustar(d)
 for n in (17,19):
    ini,fin,ref=(438,468,470)if n==17 else (552,595,592)
    a=(fin-ini)/3
    for k in range(3):alineados(n,d[n],ini+k*a,ini+(k+1)*a,ref,show=True)
