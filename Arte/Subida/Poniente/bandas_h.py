from metal import *
from scipy.optimize import least_squares
# Intervalos de búsqueda, coordenadas del original a anchura 960
R={19:[(549,445,511,.02),(597,445,511,.02),(600.5,445,511,.02),(606.5,445,511,.02),(635.4,445,511,.02)],
   17:[(434.7,201,219,.075),(470.5,201,219,.125),(474.,201,219,.125),(478.,201,219,.125),(500.4,201,219,.19)]}
ANCHOR={17:210,19:478}
def curva(n,f,j,imprime=False):
    y,a,b,s=R[n][j]
    x=np.arange(a,b+.125,.25)
    g0=ANCHOR[n]
    v=np.arange(-3.25,3.26,.08)
    h=np.arange(-6.,6.,.08)
    X,H=np.meshgrid(x,h)
    raw=muestra(n,f,X,y+(X-g0)*s+H)
    z=gaussian_filter1d(raw,.21/.08,axis=0)-gaussian_filter1d(raw,1.14/.08,axis=0)
    mask=(abs(h)<(2.25 if j not in [1,2] else 1.45))
    scores=np.mean(np.clip(z,-3,4),axis=1)
    peaks=find_peaks(scores,prominence=.16,distance=1.15/.08)[0]
    if imprime:print(n,j,np.round(np.c_[y+h[peaks],scores[peaks]],2).tolist())
    if j==4:return
    m=np.argmax(scores*mask)
    u=np.argmax(z-np.abs(h[:,None]-h[m])*.76-1e4*(abs(h[:,None]-h[m])>1.44),axis=0)
    val=z[u,np.arange(len(x))];good=val>1.
    A=np.c_[np.ones(len(x)),x-g0]
    sol=least_squares(lambda p:(h[u]-A@p)[good],[h[m],.0],loss='cauchy',f_scale=.22)
    r=abs(h[u]-A@sol.x)
    yy=y+sol.x[0];ss=s+sol.x[1]
    q=np.c_[x,yy+(x-g0)*ss]
    e=good&(r<.5)
    if imprime:print('   ',round(yy,3),round(ss,3),round(float(np.mean(e)),2),np.round([np.mean(e[k])for k in np.array_split(np.arange(len(e)),6)],2).tolist())
    return q
if __name__=='__main__':
 from types import SimpleNamespace
 from perfiles import reconstruir
 d={n:foto(n)for n in [17,19]}
 C={n:getcam(n)for n in d}
 for n in d:
    for j in range(5):curva(n,d[n],j,True)
 for j in range(4):
    q={n:curva(n,d[n],j)for n in d}
    r,c,_=reconstruir(SimpleNamespace(camaras=C),q,.91)
    print(j,r,c)
