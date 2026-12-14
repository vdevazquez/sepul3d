"""Superficies candidatas para la franja exterior al recorte central de 305 m.
La malla central y todas sus correcciones se conservan. Se mide el conjunto de
retornos de terreno reservado antes del ajuste. La grilla se guarda en cm.
"""
from datos import *
import sys
paso=1.25
R=747.5
L=152.5
N=int(2*R/paso)+1
def local(p,tree,xyz):
    k,idx=tree.query(p,14,workers=1)
    z=xyz[idx,2]
    off=xyz[idx,:2]-p[:,None]
    X=np.concatenate([np.ones((*idx.shape,1)),off],axis=-1)
    w0=np.exp(-np.square(k/np.maximum(.68,k[:,0:1]+.38)))
    med=np.median(z[:,:7],axis=1,keepdims=True)
    w=w0/(1+np.square((z-med)/.55))
    for _ in range(3):
        A=X.transpose(0,2,1)*w[:,None,:]
        co=np.linalg.solve(A@X+np.diag([.0000001,.02,.02]),A@z[...,None])
        error=z-(X@co)[...,0]
        w=w0/(1+np.square(error/.145))
    values=np.clip(co[:,0,0],z[:,:6].min(1)-.04,z[:,:6].max(1)+.04)
    r=np.clip((k[:,0]-.54)/.88,0,1)
    f=(1-r)*values+r*med[:,0]
    # En el borde de la malla central se toma la misma rasante MDT05.
    dist=np.maximum(0,(np.abs(p).max(axis=1)-L)/8.75)
    a=np.clip((3.5-k[:,0])/2.3,0,1)*np.minimum(1,dist)
    a=a*a*(3-2*a)
    return (1-a)*altura(p)+a*f,k[:,0]
def evaluar(g,p):
    k=(g.shape[0]-1)/(R*2)
    u,v=np.clip((p[:,0]+R)*k,0,len(g)-1.00000001),np.clip((R-p[:,1])*k,0,len(g)-1.00000001)
    x,y=u.astype(int),v.astype(int);u-=x;v-=y
    return np.where(u+v<=1,(1-u-v)*g[y,x]+u*g[y,x+1]+v*g[y+1,x],(u+v-1)*g[y+1,x+1]+(1-u)*g[y+1,x]+(1-v)*g[y,x+1])
def calles():
    m=[]
    for via,clase,xy,puente,tunel,id in leer(base/'Calles_OSM.json'):
        if puente or tunel:continue
        for p,q in zip(np.array(xy)[:-1],np.array(xy)[1:]):
            n=max(1,int(np.linalg.norm(q-p)/.25))
            m.append(p+(q-p)*np.linspace(0,1,n,endpoint=False)[:,None])
    return np.vstack(m)
def prueba(z,test,distancia):
    p=test[:,:2]
    d=abs(test[:,2]-evaluar(z,p))
    return {'todos_m':stats(d),'cerca_de_via_m':stats(d[distancia<1.6]),
      'errores_gt_1m':int(sum(d>1)),'errores_via_gt_1m':int(sum((d>1)&(distancia<1.6)))}
def ajustar(muestras,destino,final=False):
    dat=leer_muestras(muestras)
    xyz=extraer(dat,2)[0]
    radio=np.abs(xyz[:,:2]).max(axis=1)
    xyz=xyz[radio>L-9]
    rng=np.random.default_rng(140409)
    reserva=rng.random(len(xyz))<.1
    test=xyz[reserva]
    radio=np.abs(test[:,:2]).max(axis=1)
    test=test[(radio>L)&(radio<=R)]
    if not final:xyz=xyz[~reserva].copy()
    print('Muestras de apoyo, control potencial',len(xyz),len(test))
    tree=cKDTree(xyz[:,:2])
    J=np.arange(N)*paso-R
    g=np.zeros((N,N),np.int16)
    d=np.zeros((N,N),np.uint8)
    for i in range(0,N,10):
        y=-J[i:i+10]
        P=np.column_stack([np.tile(J,len(y)),np.repeat(y,N)])
        use=np.abs(P).max(axis=1)>L
        z=np.zeros(len(P));near=np.zeros(len(P))
        z[use],near[use]=local(P[use],tree,xyz)
        g[i:i+10]=np.rint(z*100).reshape(-1,N)
        d[i:i+10]=np.clip(np.rint(near*10),0,255).reshape(-1,N)
        if i%100==0:print('Fila',i,'de',N)
    # El cuadrado de centro queda sin utilizar. El perímetro usa múltiplos de 1,25 m.
    a=round((R-L)/paso);b=N-1-a
    for v in [a,b]:
        g[v,a:b+1]=np.rint(altura(np.c_[J[a:b+1],np.full(b-a+1,-J[v])])*100)
        g[a:b+1,v]=np.rint(altura(np.c_[np.full(b-a+1,J[v]),-J[a:b+1]])*100)
    np.save(destino/'Cotas.npy',g)
    np.save(destino/'Distancia.npy',d)
    r=dict(fuente=sha(muestras),retornos_ajuste=len(xyz),paso=paso,lado=N,final=final,sha256=sha(destino/'Cotas.npy'))
    if not final:
        dist=cKDTree(calles()).query(test[:,:2])[0]
        for k in (1,2,4):r[str(paso*k)]=prueba(g[::k,::k]*.01,test,dist)
        r['MDT05_modelo']=prueba(dem,test,dist)
        r['MDT05_bilineal']=stats(abs(altura(test[:,:2])-test[:,2]))
    escribir(destino/'Control.json',r)
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':
    origen,dst=map(Path,sys.argv[1:3])
    dst.mkdir(exist_ok=True,parents=True)
    ajustar(origen,dst,'--final' in sys.argv)
