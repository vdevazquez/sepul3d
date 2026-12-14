from cruce import *
def horizontal(n,d,j,a,b):
    q=curva(n,d,j)
    x=np.arange(a,b,.05)
    xx=np.polyval(np.polyfit(q[:,0],q[:,1],1),x)
    N=np.arange(-2.,2.1,.08)[:,None]
    X=np.broadcast_to(x,(len(N),len(x)))
    L=muestra(n,d,X,xx[None]+N)
    # Brillo relativo de la banda horizontal con respecto a sus dos flancos.
    k=np.abs(N[:,0])<.38
    l=np.abs(N[:,0])>1.15
    amp=L[k].mean(axis=0)-L[l].mean(axis=0)
    return x,amp
def continuidad(n,d):
    u=(191,223)if n==17 else (439,519)
    step=1 if n==17 else 2
    for j in (0,1,2,3):
        x,r=horizontal(n,d,j,*u)
        vx=np.arange(*u,step)
        val=np.array([np.median(r[(x>=a)&(x<a+step)])for a in vx])
        print(n,j,'fuerza',np.round(val,1).tolist())
    return
if __name__=='__main__':
 for n in (17,19):continuidad(n,foto(n))
