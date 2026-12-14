from anclajes import *
from lidar_o import s,e,z,c,i,k,l,t,source,angle
def serie_vertical():
 Q={}
 for n in [17,19]:
    d=foto(n);Q[n]=[curva(n,d,j)for j in range(4)]
 return Q
def punto(n,datos,v,e,s):
    cam=getcam(n,v);return corte(datos,n,cam,s,e)
def probar(Q):
 T=[]
 for v,a in A.items():
    base=a['centro'][1]
    s0,d0=cruce(v)
    dv=float(np.median(d0)-base);scentro=a['centro'][0]
    h=[]
    for n in Q:
        c=getcam(n,v)
        x=[punto(n,f,v,dv+base,scentro)[2]for f in Q[n]]
        u=corte(np.array(BANDAS_O['sombra_base'][n]),n,c,scentro,dv+base)[2]
        h.append(np.r_[x,u])
    h=np.array(h)
    T.append((v,scentro,base,dv,h))
 return T
def pulsos():
    # Medir el recorrido de cada pulso por el plano de frente y por detrás.
    out=[]
    for id in [75402,75403,75404,75752,75751]:
        sel=np.where(k==id)[0];a,b=sel[np.argmin(l[sel])],sel[np.argmax(l[sel])]
        p=np.array([s[a],e[a],z[a]]);q=np.array([s[b],e[b],z[b]])
        def at(d):return p+(q-p)*(d-p[1])/(q[1]-p[1])
        out.append((id,p,q,at(-.24),at(-.48)))
    return out
if __name__=='__main__':
 Q=serie_vertical()
 T=probar(Q)
 print('comun',T[1])
 h=np.array([x[4]for x in T])
 print('z',np.quantile(h.mean(axis=1),[0,.5,1],axis=0).round(3))
 print('altura',np.quantile((h-h[:,:,-1:]).mean(axis=1),[0,.5,1],axis=0).round(3))
 print('deltas',np.quantile(abs(h[:,0]-h[:,1]),[0,.5,1],axis=0).round(3))
 for id,*v in pulsos():print('pulso',int(id),np.round(v,3).tolist())
 for v,a in A.items():
    z0=np.array([cruce(v,i)[1].std()for i in range(4)])
    d0=np.array([np.median(cruce(v,i)[1])-a['centro'][1]for i in range(4)])
    print(v,z0.round(4),d0.round(4))
