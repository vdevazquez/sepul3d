"""Alturas de acceso a los cuatro portales del Castrón.
El perfil de la rampa procede de suelo de clase 2. La distribución y la
anchura de las gradas son una hipótesis de las dos vistas y las cotas.
"""
from ajuste import *
from relieve import evaluar,L
from scipy.spatial import cKDTree,Delaunay
from scipy.special import expit
from alrededor import guardar
paso=1.25
def puntos(archivo):
    q=leer_muestras(Path(archivo))
    suelo=q[q['clase']==2]
    vivo=suelo[np.maximum(abs(suelo['E']),abs(suelo['N']))>(L-9)*1000]
    control=np.random.default_rng(140409).random(len(vivo))<.1
    m=(vivo['E']>-112000)&(vivo['E']< -56000)&(vivo['N']>528000)&(vivo['N']<579000)
    a=np.column_stack([vivo[k][m] for k in ('E','N','Z')])*.001
    return a,control[m]
def coser(caja,coordenadas,g,aGlobal):
    x0,y0,x1,y1=caja
    p=np.asarray([(x,y)for x in np.arange(x0,x1+.01,paso) for y in np.arange(y0,y1+.01,paso)if x in [x0,x1] or y in [y0,y1]])
    n=len(p)
    p=np.c_[p,evaluar(g,p)]
    uv=np.asarray(coordenadas)
    xy=aGlobal(uv)
    assert (xy[:,0]>x0).all()and(xy[:,0]<x1).all()and(xy[:,1]>y0).all()and(xy[:,1]<y1).all(),(xy.min(0),xy.max(0),caja)
    # Puntos del campo original para evitar tender planos largos al empalmar en el borde.
    af=[]
    K=cKDTree(xy)
    for x in np.arange(x0+.625,x1,.625):
        for y in np.arange(y0+.625,y1,.625):
            if K.query([x,y])[0]>.398:af.append((x,y))
    z=np.where(np.isnan(uv[:,2]),evaluar(g,xy),uv[:,2])
    af=np.array(af)
    ptr=np.vstack([p,np.c_[xy,z],np.c_[af,evaluar(g,af)]])
    ptr=ptr.round(6)
    red=Delaunay(ptr[:,:2])
    tri=red.simplices
    assert len(tri)==2*len(ptr)-n-2
    T=ptr[tri,:2]
    A=np.linalg.det(T[:,1:]-T[:,:1])*.5
    assert A.min()>1.e-6 and abs(A.sum()-(x1-x0)*(y1-y0))<1.e-5
    par=dict(x0=x0,x1=x1,y0=y0,y1=y1,puntos=ptr.tolist(),tri=tri.tolist())
    return par,red
def dist(g,par,red,p,):
    if not len(p):return dict(n=0)
    idx=red.find_simplex(p[:,:2])
    assert (idx>=0).all()
    peso=(red.transform[idx,:2]@(p[:,:2]-red.transform[idx,2])[:,:,None])[:,:,0]
    tri=np.asarray(par['puntos'])[red.simplices]
    z=(np.c_[peso,1-peso.sum(axis=1)]*tri[idx,:,2]).sum(axis=1)
    return dict(pre=stats(abs(evaluar(g,p)-p[:,2])),vertical=stats(abs(z-p[:,2])),espacial=stats(distancia3d(tri,p)))

portales=[('Impares',1,1,(-95,545,-90,551.25)),('Impares',4,3,(-92.5,561.25,-87.5,567.5)),
          ('Pares',1,2,(-83.75,542.5,-72.5,550)),('Pares',4,4,(-76.25,558.75,-71.25,565))]
def altura(p,f):
    return np.minimum(p[:,0]*f[0]+p[:,1]*f[1]+f[2],p[:,0]*f[3]+p[:,1]*f[4]+f[5])
def rampas(p):
    u,v,z=p.T
    i=(abs(u)<1.02)&(v>-.036)&(v<6.604)
    x0=np.array([0.,-.021,79.325,0.,-.131,79.45])
    q=least_squares(lambda f:altura(p[i],f)-z[i],x0,loss='cauchy',f_scale=.025)
    assert q.success
    return q.x,dict(n=int(i.sum()),planos=q.x.round(7).tolist(),pendiente_pct=round(float(-100*q.x[4]),2),encuentro=round(float((q.x[2]-q.x[5])/(q.x[4]-q.x[1])),3))
def encuentro(centro,umbral,n,caja,g,en,X):
    # No se extrapola la cota levantada de la rampa al parterre contiguo.
    m=[]
    if n==2:
        f,info=rampas(X)
        for v in [-.47,.007,.41,.88,1.36,1.87,2.38,2.87,3.396,3.895,4.4,4.88,5.46,5.97,6.51,7.09]:
            for u in [-1.962,-1.529,-1.185,-.79,-.375,.017,.452,.825,1.246,1.588,1.926]:
                t=altura(np.array([[u,max(0.,v)]]),f)[0]if abs(u)<1.4 and v<6.8 else np.nan
                m.append([u+centro,v,t])
        return coser(caja,m,g,en),info,[]
    # El vuelo de 2025 detalla la rasante al pie. La cámara no resuelve
    # la profundidad de cada canto. Se usan extremos compatibles con el suelo
    # que se guardan para contrastarlos con una toma lateral de campo.
    angulo={1:(.192,.388,.573),3:(.237,.512),4:(.131,.361,.534)}[n]
    apoyo=(abs(X[:,0])<.90)&(X[:,1]>.62)&(X[:,1]<1.327)
    z=float(np.median(X[apoyo,2]))
    paso=(umbral-z)/len(angulo)
    ancho=.923 if n==1 else .882
    vv=[(-.404,0),(.032,0)]+[(r,j)for i,v in enumerate(angulo)for r,j in [(v-.079,i),(v,i+1)]]+[(.90,len(angulo)),(1.405,None)]
    for v,j in vv:
        for u in [-1.578,-1.128,-.917,-.811,-.462,.0,.46,.811,.917,1.128,1.578]:
            t=umbral-.014-paso*j if j!=None and abs(u)<ancho-.02 and v<angulo[-1] else np.nan
            m.append([u+centro,v,t])
    gradas=[[round(centro,6),-.014,round(v+.011,6),round(umbral-i*paso,5),ancho+.034*i]for i,v in enumerate(angulo)]
    info=dict(apoyo=int(apoyo.sum()),base=round(z,4),alto_m=round(paso,4),huella_exterior_m=angulo[-1],gradas=gradas)
    return coser(caja,m,g,en),info,gradas
def calle(raw,base,final,antiguo,out):
    casas=leer(ruta/'Casas.json')['cuerpos']
    XA,k=puntos(raw)
    Y=referencia(antiguo)
    X=XA[:,:3].copy();Y=Y[Y[:,3]==2,:3]
    g=np.load(base/'Cotas.npy')*.01
    f=np.load(final/'Cotas.npy')*.01
    info={'notas':'Propuesta de acceso exterior. En el número 2 se distinguen una rampa y un tramo menos inclinado junto al portal por LiDAR y fotografía. Los dos planos se expresan como Z en función de U-U0, V y constante. Los peldaños de los otros números son hipótesis, en particular los del 4. Los retornos se han examinado al delimitar las zonas, los controles de 2025 comprueban consistencia interna. No hay suficientes puntos de 2017 para verificar cantos individuales.'}
    suelos=[];piezas=[];tramos=[]
    for clave,j,n,caja in portales:
        ids,pol,uv,en,(a,b,c)=marco(clave)
        u=casas[clave]['ejes'][j]
        umbral=casas[clave]['altura_umbral']
        def local(q):return np.c_[uv(q)-[u,0],q[:,2]]
        def parte(q):
            a,b,z=local(q).T
            return q[(abs(a)<(1.028 if n==2 else .988))&(b>=0)&(b<(6.555 if n==2 else 1.174))]
        (par,red),ajuste,_=encuentro(u,umbral,n,caja,g,en,local(X[~k]))
        (salida,rs),fin,gradas=encuentro(u,umbral,n,caja,f,en,local(X))
        info[n]=dict(parte=ids[0 if j==1 else 1],eje_u=u,z_umbral=umbral,
            estimacion=ajuste,completo=fin,control_2025=dist(g,par,red,parte(X[k])),contraste_2017=dist(g,par,red,parte(Y)),
            visita_2025=dist(f,salida,rs,parte(X)))
        print(n,info[n]['control_2025'],info[n]['contraste_2017'],info[n]['visita_2025'])
        suelos.append(salida)
        if gradas:
            piezas.append(dict(portal=n,lado=clave,gradas=gradas))
            tramos.append(dict(origen=a.round(7).tolist(),ejes=(en([[1.,0.],[0.,1.]])-a).round(9).tolist(),
                caja=[u-1.11,-.071,u+1.11,.922],normal=[0,1]))
    escribir(out/'Cotejo.json',info)
    escribir(out/'Piezas.json',piezas)
    (out/'Accesos.json').write_text(json.dumps(dict(suelos=suelos,tramos=tramos),separators=(',',':'))+'\n',encoding='utf-8')
    guardar(out/'Barrio.json',-121.25,528.75,-48.75,585.)
if __name__=='__main__':calle(*map(Path,sys.argv[1:6]))
