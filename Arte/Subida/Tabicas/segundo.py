"""Validación a ciegas en la segunda cobertura del PNOA. Se emplean solo ecos de suelo.
La altura de 2018 se contrasta con y sin nivel externo, y con desalineaciones de planta.
No se extrae una nueva superficie de la nube antigua ni se impone ajuste de peldaños."""
from modelo import *
from scipy.spatial.distance import cdist
from datetime import datetime,timezone
R=ART/'Referencias/Entrada/Segunda'
control=leer(R/'Registro0396.json')
REF=control['directos']['directos_25m']['mediana_m']
F18=dict(archivo='436_4574.laz',sha256='459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900',
    consulta='https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=10302473',credito=control['credito'],
    referencia=REF,criterio='Mediana de 55 bloques vecinos de la iglesia. Independiente del ajuste de los escalones, puede compartir puntos con la zona estudiada.',
    fuente_registro='Arte/Referencias/Entrada/Segunda/Registro0396.json',sha256_registro=sha(R/'Registro0396.json'))
def fecha(t):return datetime.fromtimestamp(t+315964800+1e9-18.,timezone.utc).date().isoformat()
def recoger():
    src=os.environ.get('LAZ18')
    return antiguo(src)
def distancia(v18,v25,toda_fecha=False):
    # Comparación fuera de la ventana ±1,5 m para descontar el desplazamiento de nivel
    # a escala del entorno. Solo pares mutuos cercanos de C2.
    pje=mundoV(82.5,0.)
    def proximos(v):
        r=np.linalg.norm(v.xy-pje,axis=1)
        return (r<29.)&((v.s<76.)|(v.s>89.75)|(abs(v.d)>3.1))&(v.c==2)&((v.t>220.e6) if v.t is not None and not toda_fecha else True)
    p=proximos(v18);q=proximos(v25);x,y=v18.xy[p],v25.xy[q]
    a,b=cKDTree(x),cKDTree(y)
    d,j=b.query(x);_,i=a.query(y)
    par=(i[j]==np.arange(len(j)))&(d<.24)
    # Estimar pendiente local 2025 sobre vecinos exteriores al área de ensayo.
    hit=[];xy=[]
    for k in np.flatnonzero(par):
        jj=b.query_ball_point(x[k],.92)
        if len(jj)<5:continue
        m=np.c_[y[jj]-x[k],np.ones(len(jj))];z=v25.z[q][jj]
        u=np.linalg.lstsq(m,z,rcond=None)[0]
        if np.max(np.abs(m@u-z))>.10 or np.linalg.norm(u[:2])>.42:continue
        hit.append(float(u[2]-v18.z[p][k]))
        xy.append(x[k])
    mu=np.median
    if not hit:return dict(n=0)
    k=np.floor(np.array(xy)/3.).astype(int)
    bloques=[mu(np.array(hit)[(k==u).all(axis=1)])for u in np.unique(k,axis=0)]
    return dict(n=len(hit),mediana=round(mu(hit),6),n_bloques=len(bloques),mediana_bloques=round(mu(bloques),6),
        percentiles_bloques=cuant(bloques),dispersion_bloques=round(mu(np.abs(bloques-mu(bloques))),6))
def pares(m,g,ds=0.,de=0.,ws=.74,wd=.76):
    # La pendiente continua de referencia se calcula sin incremento brusco.
    # Cada pareja consiste en un punto inferior y uno superior de la misma campaña.
    s,e=g.s+ds,g.e+de;t,d=referir(s,e)
    h=m.desnivel(s,e);u=g.z-m.fondo(s,e)
    dc=abs(d[:,None]-d);v=u[None,:]-u[:,None]
    out=[]
    for k in range(h.shape[1]):
        b=h[:,k];i,j=np.where((b[:,None]<-.075)&(b[:,None]>-ws)&(b>.075)&(b<ws)&(dc<wd))
        if not i.size:out.append(dict(pares=0,independientes=0));continue
        # Selección codiciosa por mínima separación lateral, con penalización de lejanía.
        orden=np.argsort(dc[i,j]+.25*(b[j]-b[i]))
        usados=set();unicos=[]
        for q in orden:
            if i[q]in usados or j[q]in usados:continue
            unicos.append(float(v[i[q],j[q]]));usados.update([i[q],j[q]])
        out.append(dict(pares=len(i),independientes=len(unicos),puntos_bajos=len(np.unique(i)),puntos_altos=len(np.unique(j)),
            medianas=red([np.median(v[i,j]),np.median(unicos)]),intervalo_total=cuant(v[i,j]),
            individuales_rango=cuant(np.array(unicos)),porcentaje_positivo=round(100*np.mean(np.array(unicos)>0),2)))
    return out
def amp(g,m,ds=0.,de=0.):
    # Fracción del patrón 2025 que queda en el vuelo anterior tras permitir cambio de nivel
    # y dos pendientes. No se da por positiva la fracción.
    s,e=g.s+ds,g.e+de;t,d=referir(s,e)
    A=base(t,d,'U');z=g.z
    y=m.estimar(s,e)
    def rem(v):return v-A@np.linalg.lstsq(A,v,rcond=None)[0]
    y0=rem(y);z0=rem(z)
    frac=(y0@z0)/(y0@y0);v=z0-y0*frac
    sa=np.sqrt(np.mean(v*v)*len(v)/(len(v)-A.shape[1]-1)/(y0@y0)) if len(v)>A.shape[1]+1 else np.nan
    return dict(escala=round(float(frac),5),error_formal=round(float(sa),5)if np.isfinite(sa)else None,
        rms_basico=round(np.mean(z0*z0)**.5,6),rms_modelo=round(np.mean((z0-y0)**2)**.5,6),
        rms_reescalado=round(np.mean(v*v)**.5,6))
def cotejar(g,m,m0,desfase,ds=0.,de=0.):
    z=g.z+desfase
    s,e=g.s+ds,g.e+de
    res=[m0.estimar(s,e)-z,m.estimar(s,e)-z,m.estimar(s,e,brusco=True)-z]
    comp=[media_m(r)for r in res];ajustes=[media_m(r-np.median(r))for r in res]
    return dict(cambio_Se=[ds,de],base_modelo_tabicas=comp,
        sin_mediana=ajustes,escala_libre=amp(g,m,ds,de)if len(s)>8 else None,
        ganan_bruto=[int(np.sum(np.abs(r)<np.abs(res[0])))for r in res[1:]],n=len(s))
def calcular(p,v,m,m0,ancho=1.15):
    g=consulta(p,ancho,77.5,87.6)
    indep=distancia(p,v)
    fechas=[fecha(t)for t in p.t[g.i]]
    if len(set(fechas))>1:print('Dos pasadas en la propia ladera',np.unique(fechas,return_counts=True))
    if not len(fechas):return dict(n=0,entorno=indep)
    desf=indep['mediana_bloques']if indep['n']>10 else REF
    resumen=cotejar(g,m,m0,desf)
    ensayos=[cotejar(g,m,m0,desf,float(ds),float(de))for ds in [-.15,-.075,0.,.075,.15]for de in [-.15,-.075,0.,.075,.15]]
    escala=np.array([t['escala_libre']['escala']for t in ensayos]) if len(fechas)>8 else np.array([])
    a=np.array([[w['rms']for w in t['sin_mediana']]for t in ensayos])
    zona=[]
    h=m.desnivel(g.s,g.e)
    for j,vec in enumerate(h.T):
        k=abs(vec)<.86
        f=m.estimar(g.s[k],g.e[k])-g.z[k]-desf
        zona.append(dict(cambio=j+1,n_antes=int((k&(vec<0)).sum()),n_despues=int((k&(vec>=0)).sum()),residuo=media_m(f)))
    return dict(n=len(g.s),ancho_cada_lado=ancho,fechas={f:fechas.count(f)for f in sorted(set(fechas))},
        simples=int(p.sencillo[g.i].sum())if p.r is not None else None,
        entorno=indep,altura_aplicada=desf,centro=resumen,
        centro_referencia_0396=cotejar(g,m,m0,REF),zona=zona,pares=pares(m,g),
        pares_control_25=pares(m,consulta(v,ancho,77.5,87.6)),
        sensibilidad=dict(n=len(a),mejora_continuo=int((a[:,1]<a[:,0]).sum()),mejora_vertical=int((a[:,2]<a[:,0]).sum()),
            escala=cuant(escala)if len(escala)else None,ensayos=ensayos))
