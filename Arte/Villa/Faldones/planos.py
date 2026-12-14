"""Modelo por planos detectados dentro de cada parte. Metros locales ENU.
Agrupación robusta de pendientes a dos escalas y comparación con el ajuste plano.
Los controles de la segunda cobertura quedan fuera del ajuste y la selección.
"""
from muestras import *
from superficie import soporte
from collections import Counter
import itertools,time
from relieve import evaluar
def matriz(p):
    return np.c_[p[:,:2],np.ones(len(p))]
def acumulado(X,w,Z,L=.03):
    XtW=X.transpose(0,2,1)*w[:,None]
    return np.linalg.solve(XtW@X+np.diag([L,L,.00000003]),XtW@Z[...,None])[...,0]
def locales(pts,num,k=1654):
    x=pts[:,:2]
    count=min(k,len(x))
    index=np.linspace(0,len(x)-1,count,dtype=int)
    d,idx=cKDTree(x).query(x[index],k=min(len(x),num))
    z=pts[idx,2]
    xx=x[idx]-x[index,None]
    X=np.concatenate([xx,np.ones(xx.shape[:2]+(1,))],axis=2)
    w0=np.exp(-np.square(d/np.maximum(d[:,-1:]*.91,.73)))
    w=w0/(1+np.square((z-np.median(z[:,:9],axis=1,keepdims=True))/.41))
    for _ in range(4):
        p=acumulado(X,w,z,.008)
        resid=z-(X@p[...,None])[...,0]
        w=w0/(1+np.square(resid/.091))**1.5
    p[:,2]-=np.sum(x[index]*p[:,:2],axis=1)
    usar=(np.linalg.norm(p[:,:2],axis=1)<1.17)&(np.mean(abs(resid)<.11,axis=1)>.55)
    return p[usar]
def corregir(X,z,g,radio=.078,pasos=5):
    for _ in range(pasos):
        dif=(X@g-z)/radio
        w=1/(1+np.square(dif))**1.5
        a=X.T*w
        g=np.linalg.solve(a@X+np.diag([.01,.01,.00000001]),a@z)
    return g
def planos(p,maximo=13,minimo=12):
    anclas=p[:,:2].mean(0)
    pts=np.copy(p[:,:3]);pts[:,:2]-=anclas
    X=matriz(pts);z=pts[:,2]
    propuestas=np.vstack([locales(pts,19),locales(pts,45,250)])
    if not len(propuestas):return np.empty((0,3))
    # Sólo una votación aproximada por celda de parámetros.
    _,sel=np.unique(np.rint(propuestas*np.array([54.,54.,27.])),axis=0,return_index=True)
    propuestas=propuestas[sel]
    mask=np.ones(len(pts),bool)
    res=[]
    def valido(g,usados):
        return (np.linalg.norm(g[:2])<1.17 and int(sum(usados))>=minimo and
                np.linalg.eigvalsh(np.cov(X[usados,:2].T))[0]>.026)
    for it in range(maximo):
        if mask.sum()<minimo or not len(propuestas):break
        Y,h=X[mask],z[mask]
        cuenta=[]
        for bloque in np.array_split(propuestas,len(propuestas)//200+1):
            d=(Y@bloque.T-h[:,None])/.135
            cuenta.extend(np.maximum(0,1-np.square(d)).sum(axis=0))
        c=np.asarray(cuenta)
        j=c.argmax()
        if c[j]<minimo*.66:break
        g=corregir(Y,h,propuestas[j])
        usados=(np.abs(X@g-z)<.124)&mask
        if valido(g,usados):
            res.append(g)
            mask&=~usados
        sirve=c>=minimo*.66
        sirve[j]=False
        propuestas=propuestas[sirve]
    if not res:return np.empty((0,3))
    res=np.stack(res)
    for t in range(3):
        diff=abs(X@res.T-z[:,None])
        clase=diff.argmin(axis=1)
        nuevos=[]
        for k,r in enumerate(res):
            peso=(clase==k)&(diff[:,k]<.145)
            if int(peso.sum())<minimo:continue
            g=corregir(X[peso],z[peso],r,.062,4)
            if valido(g,peso):nuevos.append((int(peso.sum()),g))
        if not nuevos:break
        res=np.stack([g for _,g in sorted(nuevos,key=lambda k:-k[0])])
    res[:,2]-=res[:,:2]@anclas
    return res
def robusto(d):
    return np.minimum(1,np.abs(d)/.29)**1.62
def simple(pts,g):
    # Buscar una cubierta plana o la envolvente de hasta seis planos.
    if not len(g):return None
    y=matriz(pts)@g.T
    z=pts[:,2]
    def opciones():
        for j in range(len(g)):yield (j,),1,y[:,j]
        for j in [-1,1]:
            for n in range(2,min(len(g)+1,7)):
                for ids in itertools.combinations(range(min(len(g),n+3,8)),n):
                    if ids[0]!=0:continue
                    yield ids,j,j*(y[:,ids]*j).min(axis=1)
    mejor=None
    for ids,j,r in opciones():
        coste=robusto(r-z).mean()+.0067*(len(ids)-1)
        if mejor is not None and coste>=mejor[0]:continue
        mejor=(coste,ids,j,r-z)
    return mejor
def estudiar(i,q):
    p=huella(i)
    pts=q[:,:3]
    if len(pts)<32 or not p.is_valid:return None,'pocos apoyos'
    it,ic,iv=separacion(i,pts)
    h=pts[it]
    g=planos(h)
    if not len(g):return None,'sin plano'
    # Ninguna decisión incluye la última reserva.
    c,ids,j,r=simple(h,g)
    grupo=g[list(ids)]
    def medir(pts):return (matriz(pts)@grupo.T*j).min(1)*j-pts[:,2]
    f=medir(pts[ic])
    mc=soporte(h,pts[ic])
    mv=soporte(h,pts[iv])
    dc=stats(abs(f))
    ef=stats(abs(f[mc]))
    info=dict(forma=j,planos=grupo.round(8).tolist(),total=len(g),todos=g.round(8).tolist(),error=round(float(c),5),
       area_m2=round(p.area,3),n_total=len(q),calibracion=dc,compatible=ef,numero=len(ids))
    return info,'plano'if len(ids)==1 else 'dos'if len(ids)==2 else 'varios'
def diagnostico(origen,salida,lista=None):
    todo,buenas,iniciales=regiones()
    ini=time.monotonic();datos={};sin=[];c=Counter();s=Counter()
    with np.load(origen/'Nuevas.npz')as f:
        for i in lista or todo+buenas:
            if len(datos)%100==99:print('Partes',len(datos),round(time.monotonic()-ini,1),c,flush=True)
            q=f[str(i)]
            z,k=estudiar(i,q)
            if z is None:sin.append(i)
            else:
                datos[i]=z
                n=z['compatible']
                if not n['n']or n['p95']>.29 or z['error']>.19:k='parcial'
                if i in buenas:continue
            c[k]+=1;s[k]+=huella(i).area
    salida.mkdir(exist_ok=True,parents=True)
    escribir(salida/'Planos.json',datos)
    print(c,{k:round(s[k])for k in s},len(datos),len(sin),round(time.monotonic()-ini,2))
if __name__=='__main__':diagnostico(Path(sys.argv[1]),Path(sys.argv[2]),list(map(int,sys.argv[3:])))
