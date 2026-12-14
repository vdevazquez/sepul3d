"""Spline métrica de cara y coronación con exclusión de todos los pulsos de suelo."""
from perfil import *
from scipy.optimize import LinearConstraint
# Barrera occidental, eje OSM conjuntado solo como contraste, no para el ajuste.
osm=next(q for q in leer(A/'Calles/Atributos_OSM.json')['vias']if q['id']==958658351)
x0,x1=osm['xy'][2][0],parts[549][1][0][0][0]
y1=parts[549][1][0][0][1]
assert x1==19.73 and y1==-55.54
gnd=marco&(c==2)&(abs(e)<.985)
calle2=gnd&(e>0)
bajo2=gnd&(e<0)
# Puntos intermedios de la cara alta hacia la calle. Se toleran huellas y retornos mixtos.
frente=marco&(e>.09)&(e<.49)&(r<=-.105)&(r>=-.625)&(c!=6)
def basis(delta):
    t=np.r_[[-22]*3,np.linspace(-22,19.8,round(41.8/delta)+1),[19.8]*3]
    return BSpline(t,np.eye(len(t)-4),3)
def extension(r):
    # La anchura aparente depende de la dirección del vuelo. Se estima con medias por bloques.
    return np.sqrt(12.)*np.std(r,ddof=1)
def contraste():
    v=[]
    for a in [-22,-12,-2,8]:
        m=cima&(x>=a)&(x<a+10)
        v.append({'desde':a,'hasta':a+10,'n':int(m.sum()),'espesor_equivalente':red(extension(e[m]))})
    return v
# Un solo espesor a partir de la mediana por grupos de 10 m si los pulsos ocupasen la banda uniformemente.
espesor=round(float(np.median([q['espesor_equivalente']for q in contraste()])),2)
def fit(excluir=False,diam=espesor):
    w=diam/2
    B=basis(1.14)
    V=B(x);w0=np.hypot(1,yc(x,1))
    ts=np.linspace(-22,19.8,210)
    C=B(ts,nu=2);C3=B(ts,nu=3)
    J=.25*C.T@C+.010*C3.T@C3
    n=J.shape[0]
    K=np.zeros((2*n,2*n));K[:n,:n]=J;K[n:,n:]=.25*J+.55*B(ts).T@B(ts)
    q=np.r_[np.linalg.lstsq(B(ts),yc(ts),rcond=None)[0],np.zeros(n)]
    alta=cima&~np.asarray(excluir)
    fx=frente&~np.asarray(excluir)
    sx=calzada&(e<.625)&~np.asarray(excluir)
    bx=fondo&(e>-.625)&~np.asarray(excluir)
    indices=alta|fx|sx|bx
    ix,fx,sx,bx=[v[indices]for v in [alta,fx,sx,bx]]
    for j in range(3):
        W=V/w0[:,None];T=y/w0
        V1=W[indices];yV=T[indices]
        def evaluar(q):
            d=yV-V1@q[:n]
            w1=w+V[indices]@q[n:]
            # Eje, concentración cerca del borde y retornos mixtos.
            dif=np.stack([d,d-w1,np.maximum(0,np.abs(d)-w1)*np.sign(d),np.minimum(0,d-w1),np.maximum(0,d+w1)])
            wt=np.stack([.3*ix,1.7*fx,11.*ix,4.*sx,2.1*bx])
            v=wt*dif
            k=K@q
            a=B(x1)
            delta=(a@q[:n]-(y1+.064))
            dc=2*a*delta-v.sum(axis=0)@V1
            dw=(-v[1]-v[2]*np.sign(d)-v[3]+v[4])@V[indices]
            return .5*(np.sum(v*dif)+k@q+2*delta*delta),k+np.r_[dc,dw]
        # El ajuste no puede incluir ningún retorno c2 en planta.
        restr=[LinearConstraint(np.c_[W[calle2],V[calle2]],-np.inf,T[calle2]-w-.024),
               LinearConstraint(np.c_[W[bajo2],-V[bajo2]],T[bajo2]+w+.024,np.inf),
               LinearConstraint(np.c_[np.zeros((len(ts),n)),B(ts)],.165-w,.35-w)]
        sol=minimize(evaluar,q,jac=True,constraints=restr,method='SLSQP',options={'ftol':1.e-10,'maxiter':600})
        assert sol.success,sol.message
        q=sol.x
        w0=np.hypot(1,B(x,nu=1)@q[:n])
    return BSpline(B.t,q[:n],3),BSpline(B.t,q[n:]+w,3)
def cota(excluir=False):
    m=cima&~np.asarray(excluir)
    B=basis(2.15);V=B(x[m]);t=np.linspace(-22,19.8,210)
    C=B(t,nu=2);K=1.9*C.T@C
    f=np.ones(sum(m))
    for _ in range(5):
        u=np.linalg.solve(V.T@(V*f[:,None])+K,V.T@(z[m]*f))
        f=1./np.sqrt(1.+((V@u-z[m])/.049)**2)
    return BSpline(B.t,u,3)
ejeY,ancho=fit()
cenit=cota()
D0=(y-ejeY(x))/np.hypot(1,ejeY(x,1))
R0=z-cenit(x)
mitad=espesor/2
def centro(t):
    return np.c_[t,ejeY(t)]
def ncalle(t):
    t=np.array(t);N=np.column_stack((-ejeY(t,1),np.ones(t.size)))
    return N/np.linalg.norm(N,axis=1)[:,None]
def preparado():
    # Ligera adaptación del corte final a la cara DGC, (0,02 / 0,14).
    k=np.linspace(x0,x1,121)
    m=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centro(k),axis=0),axis=1))]
    tt=np.interp(np.linspace(0,m[-1],round(m[-1]/.31)+1),m,k)
    P=centro(tt)
    V=ncalle(tt)
    a=ancho(tt)[:,None];L=P+a*V;B=P-a*V
    a=parts[549][1][0][:3]
    p=np.vstack([parts[548][1][0][:1],a])
    def ajustar(v,u):
        s=sh.LineString((u,v+(v-u)*4))
        q=sh.intersection(s,sh.LineString(p))
        assert q.geom_type=='Point'and not q.is_empty
        return np.array([q.x,q.y])
    for arr in (L,B):
        arr[-1]=ajustar(arr[-1],arr[-3])
    P=(L+B)/2
    return P,L,B,cenit(P[:,0])
if __name__=='__main__':
 print(espesor,contraste())
 for m in [cima,calzada,frente,calle2,bajo2]:
    print(stats(D0[m]),stats(R0[m]))
 P,L,B,H=preparado()
 print('ancho',stats(2*ancho(P[:,0])))
 print('fin',P[-1],L[-1],B[-1],H[-1])
 malla=sh.Polygon(np.vstack([L,B[::-1]]));p=sh.points(x,y)
 print('max curv',max(abs(ejeY(np.linspace(-22,19,900),2))))
 print('c2',sh.distance(malla,p[c==2]).min(),sh.contains(malla,p[c==2]).sum())
 print('calzada',sh.contains(malla,p[calzada]).sum())
 print('cima',sh.contains(malla,p[cima]).sum())
 print('cara',stats(sh.distance(sh.LineString(L),p[frente])))
 print('alzado',stats(cenit(x[calzada])-z[calzada]))
 print('extremos',np.array([P[0],P[-1]]))
