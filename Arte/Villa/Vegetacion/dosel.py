"""Indicios de copas en las superficies de 2025.
No se infiere un censo de árboles ni una especie a partir de la clasificación.
La unidad de trabajo es un grupo espacial de retornos de vegetación alta.
"""
from mascaras import *
from scipy.spatial import cKDTree
import zstandard as zstd,base64,time
def raster(muestras):
    q=muestras[(muestras['h']>2.005)&(muestras['h']<39)&(np.maximum(abs(muestras['x']),abs(muestras['y']))<747)]
    idx=(q['y']+R).astype(int)*N+(q['x']+R).astype(int)
    def cuenta(w=None):
        return np.bincount(idx,weights=w,minlength=N*N).reshape(N,N).astype('f4')
    n=cuenta();varios=cuenta(q['multiple'])
    primero=cuenta(q['uno'])
    verde=cuenta(q['espectro']>.25)
    ind=cuenta(q['espectro'])
    valor=cuenta(.25*q['rgb'][:,0]+.625*q['rgb'][:,1]+.125*q['rgb'][:,2])
    def tope(z):
        a=np.full(N*N,-1000.,dtype=np.float32)
        np.maximum.at(a,idx,z)
        return a.reshape(N,N)
    h=tope(q['h']);z=tope(q['z'])
    return n,varios,primero,verde,h,z,ind,valor
def seleccionar(o,formas):
    n,m,f,v,h,z,ind,l=o
    def vec(x):return nd.uniform_filter(x,size=3)*9
    s=vec(n);w=vec(m);i=vec(v)
    # La clase 5 y la altura no bastan. Se necesita soporte en una vecindad,
    # así como evidencia de absorción del rojo y de retornos a varias alturas.
    casas,vias,previo,marco=(formas[k]for k in ['casas','calles','existente','marco'])
    valido=(s>6.9)&(i>=.418*s)&(w>=.274*s)
    sel=(n>0)&(f>0)&valido&(~casas)&(~previo)&marco
    # Ningún centro se coloca a pie de fachada o en la reserva de paso.
    apoyo=sel&(~vias)&(m>0)&(v>0)
    return sel,apoyo
def separar(o,sel,apoyo):
    n,m,f,v,h,z,ind,l=o
    env=np.where(sel,h,0.)
    # El campo se suaviza antes de localizar las crestas y de repartir los ecos.
    r=nd.gaussian_filter(env,1.083)
    picos=apoyo&((r>=nd.maximum_filter(np.where(apoyo,r,0.),5))&(r>.976))
    # Asegurar la representación de un grupo aunque no sea la cima de una ladera.
    for alcance in (5,4):
        lejos=(nd.distance_transform_edt(~picos)>alcance+.132)&apoyo
        campo=np.where(lejos,r,0)
        picos|=lejos&(r>=nd.maximum_filter(campo,5))&(r>.903)
    Y,X=np.where(picos)
    arboles=np.c_[X,Y]
    p,q=np.where(sel)
    xy=np.c_[q,p]
    d,j=cKDTree(arboles).query(xy,k=4)
    dz=np.maximum(0,(h[p,q][:,None]-h[Y[j],X[j]]))
    coste=d*d+np.minimum(45,.46*dz*dz)
    g=coste.argmin(axis=1)
    w=j[np.arange(len(g)),g]
    existe=(d[np.arange(len(g)),g]<6.687)
    w=w[existe];xy=xy[existe];p=p[existe];q=q[existe]
    a=np.argsort(w);i,ini,k=np.unique(w[a],return_index=True,return_counts=True)
    loc=xy.astype(float)-R+.5
    val=np.c_[loc,h[p,q],z[p,q],n[p,q],m[p,q],v[p,q],ind[p,q],l[p,q],apoyo[p,q],f[p,q]].astype('f8')
    return val[a],list(zip(i,ini,k)),picos
def grupo(P):
    # Centro robusto en la celda con testigo más cercana al centro ponderado.
    x,y,h,z,n,m,v,ind,l,ok,prim=P.T
    cant=n.sum()
    if len(P)<5 or cant<22 or ok.sum()<3 or ind.sum()<.286*cant:return
    if m.sum()<max(5,cant*.291)or v.sum()<max(6,cant*.437):return
    xy=P[:,:2]
    w=np.maximum(.17,(h/np.median(h))**1.25)*(.5+np.minimum(5,prim)*.135)
    media=(w@xy)/w.sum()
    q=((xy-media)**2).sum(axis=1)
    cx,cy=xy[np.where(ok,q+(.44/(1+h)),1e8).argmin()]
    if (cx-media[0])**2+(cy-media[1])**2>4.24:return
    dx=x-cx;dy=y-cy
    # Elipsoide en ejes propios. Los extremos no implican una poda exacta.
    a=.5*np.arctan2(np.sum(2*dx*dy),np.sum(dx*dx-dy*dy))
    du=dx*np.cos(a)+dy*np.sin(a);dv=-dx*np.sin(a)+dy*np.cos(a)
    A=np.sqrt(np.mean(du*du)*4.12+.365)
    B=np.sqrt(np.mean(dv*dv)*4.12+.365)
    if A/B>2.65:A=B*2.65
    A=max(.823,min(6.7,A));B=max(.771,min(6.44,B))
    # La cota observada de la copa se guarda en absoluto para conservarla en laderas.
    tope=np.percentile(z,97.8);slope=z-h
    foot=slope[(dx*dx+dy*dy).argmin()]
    H=tope-foot
    if H<2.6 or H>38.7 or abs(H-np.median(h))>max(5.,H*.773):return
    if H>18 and len(P)<10:return
    if np.ptp(slope)>6.5 and np.percentile(h,75)<.518*H:return
    if np.ptp(slope)>14 and np.median(h)<4.4:return
    # El pie de copa solo determina el volumen de follaje, no la altura del primer retorno.
    base=max(1.0,H*.203,min(H*.54,np.percentile(z,12)-foot-.459*min(A,B)))
    if H>=12:base=max(base,H*.36)
    alcance=max(1.36,H-base)
    # Cuatro cotas cardinales para la irregularidad vertical del borde de copa.
    sector=np.floor(np.arctan2(dv/B,du/A)*2/np.pi+.5).astype(int)%4
    altos=[]
    for i in range(4):
        u=z[(sector==i)&(du*du/(A*A)+dv*dv/(B*B)>.154)]
        altos.append(float(np.clip((tope-np.median(u))/alcance,0,.81)) if len(u)else .345)
    return [cx,cy,tope,H,A,B,a,base,ind.sum()/cant,l.sum()/cant,*altos,len(P),cant,m.sum()/cant,v.sum()/cant]
def centrar(m,t,formas):
    # La proyección de un eco del grupo ancla cada centro en planta. No es
    # la posición conocida del tronco, y por ello se evita bloquear el paso.
    # El retorno debe caer en una celda válida a menos de 95 cm del centro.
    d=(m['multiple']>0)&(m['uno']>0)&(m['espectro']>.25)&(m['h']>2)&(m['h']<39)&(np.maximum(abs(m['x']),abs(m['y']))<745)
    p=m[d]
    x=p['x'];y=p['y'];i=(x+R).astype(int);j=(y+R).astype(int)
    ok=~(formas['casas'][j,i]|formas['calles'][j,i]|formas['existente'][j,i])
    pos=np.c_[x[ok],y[ok]]
    dist,indice=cKDTree(pos).query(t[:,:2],1,distance_upper_bound=.945)
    valido=np.isfinite(dist)
    t=t[valido]
    indice=indice[valido]
    t[:,:2]=pos[indice]
    # Evitar dos ejes coincidentes cuando dos grupos compiten por una copa delgada.
    _,f=np.unique(indice,return_index=True)
    t=t[np.sort(f)]
    g=terreno(abrir()['Terreno'])*.01
    floor=suelo(g,t[:,:2])
    z=t[:,2]-floor
    t[:,7]*=np.clip(z/t[:,3],.60,1.3)
    t[:,3]=z
    valido=(z>=2.61)&(z<38.81)&(z-t[:,7]>.967)&(np.maximum(abs(t[:,0]),abs(t[:,1]))<744.9)
    t=t[valido]
    return t
def proponer(q,masc):
    bruto=raster(q)
    sel,ok=seleccionar(bruto,masc)
    print('Muestras, celdas, seleccionadas, apoyos',len(q),int((bruto[0]>0).sum()),sel.sum(),ok.sum(),flush=True)
    x,grupos,picos=separar(bruto,sel,ok)
    print('Picos',picos.sum(),len(grupos),'preselección',len(x),flush=True)
    tops=[]
    for i,b,n in grupos:
        alto=grupo(x[b:b+n])
        if alto:tops.append(alto)
    print('Copas apoyadas',len(tops),flush=True)
    return centrar(q,np.array(tops),masc),bruto,sel
def piloto(inicio,salida,final):
    salida.mkdir(exist_ok=True,parents=True)
    muestras=np.load(inicio/'Muestras.npy',mmap_mode='r')
    formas=np.load(inicio/'Mascaras.npz')
    t=time.monotonic()
    p,bruto,usados=proponer(muestras if final else muestras[muestras['reservado']==0],formas)
    np.save(salida/'Copas.npy',p)
    np.savez(salida/'Soporte.npz',n=bruto[0],h=bruto[4],sel=usados)
    print(len(p),np.percentile(p[:,3:6],[5,50,95],axis=0),np.round((np.pi*p[:,4]*p[:,5]).sum(),1),time.monotonic()-t)
if __name__=='__main__':piloto(Path(sys.argv[1]),Path(sys.argv[2]),'--final'in sys.argv)
