"""Contraste de periodicidad al final de la Subida. No convierte el desnivel en un recuento."""
from contrastar_subida import *

def explorar(s,e,z,grado=1,pruebas=0,fijo=None):
    """Regresión armónica en residuo de tendencia. Solo describe patrones, sin ajustar una escalera."""
    x,y=s-s.mean(),e-e.mean()
    X=np.column_stack([np.ones_like(x),x,y,x*y,x*x,y*y])[:,:3 if grado==1 else 6]
    Q=np.linalg.qr(X)[0]
    r=z-Q@(Q.T@z)
    periodos=np.linspace(.16,.52,200)
    giros=np.linspace(-.14,.36,80) if fijo is None else np.array([fijo])
    d,g=np.meshgrid(periodos,giros,indexing='ij')
    a=2*np.pi*(x[:,None]-y[:,None]*g.ravel())/d.ravel()
    c,sn=np.cos(a),np.sin(a)
    c-=c.mean(axis=0)
    sn-=sn.mean(axis=0)
    c/=np.linalg.norm(c,axis=0)
    sn-=c*np.sum(c*sn,axis=0)
    sn/=np.linalg.norm(sn,axis=0)
    def score(p):
        return ((c.T@p)**2+(sn.T@p)**2)/np.sum(p*p,axis=0)
    eta=score(r).reshape(d.shape)
    picos=[]
    for i in range(3):
        ii,jj=np.unravel_index(eta.argmax(),eta.shape)
        picos.append(dict(periodo_m=round(periodos[ii],6),
            giro=round(giros[jj],6),fraccion_varianza=round(eta[ii,jj],6)))
        eta[max(0,ii-10):min(len(periodos),ii+10)]=-np.inf
    salida=dict(n=len(r),grado=grado,rmse_tendencia_m=round(np.sqrt(np.mean(r**2)),6),
        giro_fijo=fijo,picos=picos)
    if pruebas:
        rng=np.random.default_rng(2025)
        perm=np.column_stack([rng.permutation(r)for i in range(pruebas)])
        perm-=Q@(Q.T@perm)
        maxima=np.concatenate([np.max(score(perm[:,i:i+32]),axis=0)for i in range(0,pruebas,32)])
        salida['control_permuta']=dict(n=len(maxima),p50_p95_p99=np.quantile(maxima,[.5,.95,.99]).round(6),
            n_mayor_o_igual=int(np.sum(maxima>=picos[0]['fraccion_varianza'])))
    return salida

def resolver():
    v=suelo()
    filas=[]
    for limites in [(88.3,91.1,-1.7,2.1),(88.5,91.0,-1.7,2.1),(88.5,90.75,-1.35,1.35),
                    (88.48,90.75,-1.8,.5),(88.48,90.75,.5,2.3)]:
        s,e,z,_,idx=elegir(v,*limites)
        for grado in (1,2):
            a=explorar(s,e,z,grado,500 if limites[0]==88.3 else 0)
            filas.append(dict(intervalo=limites,**a))
            if limites[0]==88.3:
                filas.append(dict(intervalo=limites,**explorar(s,e,z,grado,fijo=.07684)))
            print(limites,grado,len(s),a['picos'][0],a.get('control_permuta'))
    guardar('Escalinata.json',dict(
        aviso='Análisis exploratorio con varias ventanas. Ni la frecuencia ni la altura prueban el número de tabicas. El muestreo oblicuo y los bordes generan periodos aparentes.',
        metodo='Ajuste de tendencia y búsqueda de una sinusoide sobre su residuo. Se evita confundir la fracción de varianza del residuo con la de la altitud total.',
        parametros=dict(periodo_m=[.16,.52],n_periodos=200,giro=[-.14,.36],n_giros=80,
            exclusión_indices_periodo=10,semilla=2025),
        resultados=filas))

if __name__=='__main__':
    resolver()
