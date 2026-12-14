"""Verificación inversa de las UV de una banda curva de adoquín.

El desarrollo de Three se contrasta volviendo de (s,d) a (E,N) en lugar de
volver a ejecutar la proyección directa de banda.js. No necesita Blender.
"""
import numpy as np


def planta(eje,sd):
    """Interpola la normal de cada par de estaciones y retrocede d metros."""
    eje=np.asarray(eje,dtype=float)
    tramos=np.diff(eje,axis=0)
    largos=np.linalg.norm(tramos,axis=1)
    assert np.all(largos>1.e-5)
    tangentes=tramos/largos[:,None]
    t=np.vstack([tangentes[0],tangentes[:-1]+tangentes[1:],tangentes[-1]])
    n=np.c_[t[:,1],-t[:,0]] / np.linalg.norm(t,axis=1)[:,None]
    s,d=sd.T
    i=np.r_[0.,np.cumsum(largos)]
    # Las dos estaciones extremas permiten prolongar el eje al exterior.
    k=np.clip(np.searchsorted(i,s,side='right')-1,0,len(largos)-1)
    f=((s-i[k])/largos[k])[:,None]
    v=n[k]+(n[k+1]-n[k])*f
    normal=v/np.linalg.norm(v,axis=1)[:,None]
    base=eje[k]+tramos[k]*f
    return base+d[:,None]*normal


def comprobar(xy,caras,uv,meta):
    xy,uv=(np.asarray(a,dtype=float)for a in (xy,uv))
    assert xy.shape==uv.shape
    sd=uv*meta['periodo']-meta['origen_uv']
    def contar(e):return int(np.count_nonzero(e))
    def n(a):return np.asarray(a).round(8).tolist()
    def resumen(e):return n(np.percentile(e,[0,1,50,99,100]))
    error=np.linalg.norm(planta(meta['eje'],sd)-xy,axis=1)
    df=lambda x:x[caras[:,1:]]-x[caras[:,:1]]
    from_xy=df(xy)
    to_sd=df(sd)
    areas=np.linalg.det(from_xy)*.5
    assert np.all(areas>0.)
    # El segundo eje gráfico se mide hacia la derecha de la progresiva.
    # El determinante esperado es negativo en una planta este,norte.
    orient=-np.linalg.det(to_sd)*.5
    jac=np.linalg.solve(from_xy,to_sd)
    sv=np.linalg.svd(jac,compute_uv=False)
    area=areas.sum()
    def ponderar(a,f=None):
        if f is None:f=np.ones(len(a),dtype=bool)
        ix=np.nonzero(f)[0]
        if len(ix)==0:return None
        k=ix[np.argsort(a[ix])]
        peso=np.cumsum(areas[k])
        return n(a[k[np.searchsorted(peso,peso[-1]*np.array([.01,.5,.99]))]])
    lados=sd[caras,1].mean(axis=1)
    adelante=np.linalg.norm(jac[:,:,0],axis=1)
    lateral=np.linalg.norm(jac[:,:,1],axis=1)
    centroides=xy[caras].mean(1)
    punto_medio=sd[caras].mean(1)
    deriva=np.linalg.norm(planta(meta['eje'],punto_medio)-centroides,axis=1)
    inversion=orient<=0
    ancho=meta['periodo']
    return dict(periodo_m=ancho,estaciones=len(meta['eje']),origen_uv=meta['origen_uv'],
        limites_sd_m=n([sd.min(0),sd.max(0)]),vertices=len(xy),triangulos=len(caras),
        error_inverso_m=resumen(error),error_centro_m=ponderar(deriva),error_centro_max_m=n(deriva.max()),
        planta_m2=n(area),desarrollo_m2=n(orient.sum()),caras_invertidas=contar(inversion),
        superficie_invertida_m2=n(areas[inversion].sum()),cociente_uv_planta=ponderar(orient/areas),
        estiramiento_maximo=ponderar(sv[:,0]),estiramiento_minimo=ponderar(sv[:,1]),
        relacion_maxima=ponderar(sv[:,0]/np.maximum(sv[:,1],1.e-9)),
        por_lado={k:dict(triangulos=contar(mask),planta_m2=n(areas[mask].sum()),
            longitudinal=ponderar(adelante,mask),transversal=ponderar(lateral,mask))
            for k,mask in [('izquierda',lados<0),('derecha',lados>=0)]},
        lectura='El error de vuelta en los vértices muestra mínimo, P01, P50, P99 y máximo. Las demás ternas dan P01, P50 y P99 por área de planta. En el centro se mide el error de volver al plano desde la interpolación lineal de UV de cada cara. Una razón mayor de uno indica más metros gráficos por metro horizontal. Las normales apuntan a la derecha de la progresiva al desarrollar el ancho del paño.')
