"""Evita confundir la mezcla hacia MDT05 con una caída real al final del pretil."""
from datos import *
from scipy.optimize import minimize,LinearConstraint,Bounds
from scipy.spatial import cKDTree
p=leer(D1/'Perfil.json')
L=np.array(p['calle']);B=np.array(p['exterior'])
Z=np.array(p['z_calle']);Z0=np.array(p['z_original'])
ext=sh.Polygon(np.vstack([L,B[::-1]]))
x,y,z,c,*_=leerobs()
t=(x>=-152.5)&(x<-142.)&(y>-90.)&(y<-78.)
x,y,z,c=[a[t]for a in (x,y,z,c)]
xy=np.c_[x,y]
def base(t):
    dz=(L[4,1]-L[0,1])/(L[4,0]-L[0,0])
    return np.where(t<L[0,0],L[0,1]+dz*(t-L[0,0]),np.interp(t,L[:,0],L[:,1]))
def generar(t0=-151.5,bajo=-1.90,suave=1.2,curva=.8,margen=1.0,fluidez=.0):
    p=np.array([[i,j]for i in range(464,486)for j in range(1,18)])
    u=(p[:,1]-305)*.5;v=(305-p[:,0])*.5
    a=(u>=t0)&(u<=-144.)&(v>=base(u)+bajo)&(v<base(u)+2.01)
    # Los ecos con desviación nula o negativa quedan inalterados.
    osm=leer(D.parents[1]/'Calles/Atributos_OSM.json')
    caminos=sh.union_all([sh.LineString(q['xy'])for q in osm['vias']if q['id']in[1080409808,292739206,1080409809]])
    a&=sh.distance(sh.points(u,v),caminos)>=margen
    nodos=p[a];q=np.c_[u[a],v[a]]
    def construir(obs):
        d=(obs[:,None]-q)*2.
        di=np.abs(d[:,:,0]);dj=np.abs(d[:,:,1]);resto=np.abs(d[:,:,0]-d[:,:,1])
        # Función lineal de sombrero sobre la diagonal SO–NE.
        return np.maximum(0.,1.-np.maximum(np.maximum(di,dj),resto))
    A=construir(xy)
    U=construir(L)
    objetivo=z-tri(xy,dem)
    x2=(c==2)&(A.max(axis=1)>0)
    anular=np.any(A[x2&(objetivo<=0.)]>0,axis=0)
    seleccionar=~anular
    # Se pondera el respaldo bajo el borde del firme y no se fuerza la cara de caída.
    mask=x2&(objetivo>.0)
    top=y-base(x)
    W=.15+.85*((top>0)&(top<1.65)&(x>=-149.)).astype(float)
    G=A[mask]*W[mask,None];d=objetivo[mask]*W[mask]
    T=U[(Z-Z0)>.02];dz=(Z-Z0)[(Z-Z0)>.02]
    j=np.eye(len(q));J=np.c_[q[:,0],q[:,1]]
    # Diferencias suaves de corrección en planta, también hacia el contorno fijo.
    M=[];M2=[];coef=[]
    idx={tuple(z0):k for k,z0 in enumerate(nodos)}
    for k,(i1,j1)in enumerate(nodos):
        zero=np.zeros(len(q))
        for ia,ja in [(1,0),(0,1)]:
            a=idx.get((i1-ia,j1-ja));b=idx.get((i1+ia,j1+ja))
            m=j[a]if a is not None else zero
            n=j[b]if b is not None else zero
            M.extend([j[k]-m,n-j[k]])
            M2.append(2*j[k]-m-n)
    M=np.array(M);M2=np.array(M2)
    K=G.T@G+3.75*T.T@T+suave*.5*M.T@M+curva*M2.T@M2+.005*j
    theta=G.T@d+3.75*T.T@dz
    if fluidez:
        # Contraste de las pendientes a lo largo de la calle en trayectorias
        # a 0,275–1,80 m de la cara interior. No se penaliza el desnivel transversal.
        ts,ds=np.meshgrid(np.arange(-151.,-143.,.17),np.arange(.275,1.85,.15))
        tx=ts.ravel();dxy=ds.ravel()
        p0=np.c_[tx,base(tx)+dxy]
        p1=np.c_[tx+.17,base(tx+.17)+dxy]
        Gx=(construir(p1)-construir(p0))/.17
        dx=(tri(p1,dem)-tri(p0,dem))/.17
        t0=(np.interp(tx+.17,L[:,0],Z)-np.interp(tx,L[:,0],Z))/.17
        K+=fluidez*Gx.T@Gx
        theta+=fluidez*Gx.T@(t0-dx)
    X=K[seleccionar][:,seleccionar]
    y0=theta[seleccionar]
    Ar=A[mask][:,seleccionar]
    def loss(z):return .5*z@X@z-z@y0, X@z-y0
    sol=minimize(loss,np.zeros(len(y0)),jac=True,method='SLSQP',bounds=Bounds(0.,.50),constraints=[LinearConstraint(Ar,-np.inf,1.94*objetivo[mask])],options={'ftol':1.e-10,'maxiter':150})
    assert sol.success
    w=np.zeros(len(q));w[seleccionar]=sol.x
    ref=dem.copy()
    ref[nodos[:,0],nodos[:,1]]+=w
    ref=np.round(ref,6)
    diff=tri(xy,ref)-tri(xy,dem)
    assert np.max(abs(diff-A@w))<1e-6
    assert np.max(abs(diff[x2]-objetivo[x2])-abs(objetivo[x2]))<1.e-6
    return ref
def resumen(ref):
    cambiado=np.argwhere(abs(ref-dem)>1.e-7)
    x1,z1=cambiado.T
    zcor=ref[x1,z1]-dem[x1,z1]
    ecos=tri(xy,ref)-z
    otros=tri(xy,dem)-z
    ant=(abs(ecos-otros)>1.e-7)&(c==2)
    ns=(c==12)&(y-base(x)>.0)&(y-base(x)<1.75)&(x>=-148.5)&(x<=-144.)&(abs(z-74.85)<.30)
    ap=tri(L,ref)-Z
    print('n',len(cambiado),'max',red(max(zcor)),'C2',sum(ant),'cota',np.round([min(ap),max(ap)],3))
    print('rmse c2/c12',*[np.round(np.sqrt(np.mean(s[m]**2)),4)for m in (ant,ns)for s in (otros,ecos)])
    osm=leer(D.parents[1]/'Calles/Atributos_OSM.json')
    for o in [1080409808,292739206,35913295]:
        p=sh.LineString(next(a['xy']for a in osm['vias']if a['id']==o))
        co=sh.get_coordinates(sh.segmentize(p,.012))
        t=(co[:,0]>-152.5)&(co[:,0]<-142.)
        v=co[t];h=tri(v,ref);h0=tri(v,dem)
        print(o,red(max(abs(h-h0))),*[red(np.max(abs(np.diff(ch))/np.linalg.norm(np.diff(v,axis=0),axis=1)))for ch in (h0,h)])
if __name__=='__main__':resumen(generar())
