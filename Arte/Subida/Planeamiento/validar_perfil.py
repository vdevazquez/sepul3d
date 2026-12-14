"""Reestima ambas superficies sin los grupos de control e interpola las caras definitivas."""
from perfil_apoyo import *

def regular(observaciones,where):
    # Reproducción del algoritmo de Arte/Nube/superficie.py en los nodos necesarios,
    # con el mismo redondeo de 32 bits de recortar.py.
    obs=observaciones[:,:3].astype('f4').astype(float)
    i0=np.floor((152.5-where[:,1])*2).astype(int)
    j0=np.floor((where[:,0]+152.5)*2).astype(int)
    nij=np.c_[i0,j0][:,None,:]+np.array([[0,0],[0,1],[1,0],[1,1]])
    ij,idx=np.unique(nij.reshape(-1,2),return_inverse=True,axis=0)
    p=np.column_stack([.5*ij[:,1]-152.5,152.5-.5*ij[:,0]])
    distance,k=cKDTree(obs[:,:2]).query(p,14)
    v=obs[k,2]
    delta=obs[k,:2]-p[:,None,:]
    X=np.concatenate([np.ones((*k.shape,1)),delta],axis=-1)
    weights=np.exp(-np.square(distance/np.maximum(.68,distance[:,0:1]+.38)))
    median=np.median(v[:,:7],axis=1)
    w=weights/(1+np.square((v-median[:,None])/.55))
    for _ in range(3):
        B=X.transpose(0,2,1)*w[:,None,:]
        coeff=np.linalg.solve(B@X+np.diag([.0000001,.02,.02]),B@v[...,None])
        res=v-(X@coeff)[...,0]
        w=weights/(1+np.square(res/.145))
    fitted=np.clip(coeff[:,0,0],v[:,:6].min(1)-.04,v[:,:6].max(1)+.04)
    far=np.clip((distance[:,0]-.54)/.88,0,1)
    assert np.max(distance[:,0])<=1.2
    val=np.round(fitted*(1-far)+median*far,2)[idx.reshape(len(where),4)]
    u=(152.5-where[:,1])*2-i0
    t=(where[:,0]+152.5)*2-j0
    a,b,c,d=val.T
    return np.where(u+t<=1,a*(1-u-t)+b*t+c*u,d*(u+t-1)+b*(1-u)+c*(1-t))

def simular(v,n):
    _,_,aux=plantilla_ajustada(v,n)
    s,e,z,_,idx=elegir(v)
    xy=v[idx,:2]
    pts,fac,borde=[aux[k]for k in ('nodos','caras','perimetro')]
    W,inside=interpolador(pts.astype('f4').astype(float),fac,xy)
    z0=regular(v,pts)
    assert np.max(abs(z0-aux['origen']))<1e-6
    si,ei=recta(pts).T
    # Se mantienen todos los datos de suelo externos en la cuadrícula. Se apartan solo
    # los ecos simples de la ventana seleccionada en ambos algoritmos.
    grupos={'E042':np.floor((e-.1)/.42).astype(int).clip(0,4),
            'S050':np.floor((s-77.5)/.5).astype(int),
            'S100':np.floor((s-77.5)).astype(int),
            'eco':np.arange(len(s))}
    resultados={}
    for nombre,gr in grupos.items():
        pred=np.zeros_like(z)
        cambios={k:np.zeros_like(z)for k in (.35,.5,.65,.80,1.)}
        for j in np.unique(gr):
            test=gr==j
            train=~test
            observaciones=np.delete(v,idx[test],0)
            base=regular(observaciones,pts)
            pred[test]=regular(observaciones,xy[test])
            assert np.max(abs((W@base-pred)[test&inside]),initial=0)<2.e-5
            sol=mejor(buscar(s[train],e[train],z[train]))
            ajuste=matriz(si,ei,sol[1])@sol[2]
            peso=pesos(pts,fac,xy[train],borde,.56)[0]
            for potencia in cambios:
                valores=base+potencia*peso*(ajuste-base)
                neq=test&inside
                cambios[potencia][neq]=(W@valores.astype('f4').astype(float))[neq]
                cambios[potencia][test&~inside]=pred[test&~inside]
        resultados[nombre]=dict(n_particiones=len(np.unique(gr)),malla_regular=medir_error(pred-z),
            candidatos={str(k):medir_error(v0-z)for k,v0 in cambios.items()})
        print(n,nombre,round(float(np.sqrt(np.mean((pred-z)**2))),6),
                [round(float(np.sqrt(np.mean((u-z)**2))),6)for u in cambios.values()],flush=True)
    return dict(subdivision=n,reproduccion_malla_regular_max_abs_m=round(np.max(abs(z0-aux['origen'])),9),
            resultados=resultados)

if __name__=='__main__':
    v=suelo()
    salida=[simular(v,n)for n in (2,3,4)]
    guardar('Validacion_perfil.json',dict(
        metodo='En cada partición se reconstruyen la malla de 50 cm, las posiciones y amplitudes de los cambios y la envolvente de observación. Se interpolan caras con vértices almacenados en 32 bits.',
        nota='Las comparaciones son controles internos de un vuelo. La búsqueda y las ventanas se eligieron explorando el conjunto.',
        resultados=salida))
