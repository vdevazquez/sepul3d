"""Contrastación local. Los observables admitidos se limitan al volumen de calle y a las cotas de cubierta y vuelos.
El dato de control de cámara procede de la sonda del juego, sin fotografía de referencia.
"""
from base import *
from collections import Counter,defaultdict
from scipy.spatial.transform import Rotation
G=P/'Arte/Geometria'
Y=np.array(parts[556][1][0])[[6,5,4]]
W=np.linalg.norm(Y[1]-Y[0])
T=(Y[1]-Y[0])/W
N=T[[1,0]]*[1,-1]
def local556(h):
    return np.c_[(h[:,:2]-Y[0])@T,(h[:,:2]-Y[0])@N,h[:,2:]]
def limites(h):
    return {k:niveles(v)for k,v in zip(['u','v','Z'],h.T[:3])}
def esquina(h):
    g=local556(h)
    u,v,z,c=g[:,:4].T
    m=(u>0)&(u<W)&(v>0)&(v<1.15)&(c==6)
    e=m&(z>76)&(z<83.85)
    dos={}
    for k,zt,v0,v1 in [('primera',78.487,78.21,78.62),('segunda',81.536,81.20,81.67)]:
        s=g[m&(u>4.70)&(u<7.20)&(z>v0)&(z<v1)]
        dos[k]=dict(filtro_z_m=[v0,v1],z_plataforma_m=zt,retornos_c6=limites(s),diferencia_con_cara_alta=niveles(s[:,2]-zt),
            pulsos_distintos=len(np.unique(s[:,4]))if s.shape[1]>4 else None)
    return dict(sector=[0,r(W),0,1.15],clase=6,entre_76_y_83_85_m=int(sum(e)),vuelos_derechos_u_m=[4.70,7.20],indicadores=dos)
def dobles(h):
    activos=defaultdict(list)
    for (u,v),a in zip(uv(h),h):
        if -1<u<w+1 and -2<v<1.5 and a[6]>1:
            activos[a[4]].append([u,v,a[2],int(a[3]),int(a[5])])
    coleccion=[]
    for q in activos.values():
        for u,v,z,c,i in q:
            if not (0<u<w and abs(v)<.32 and c==6 and 78.25<z<78.63):continue
            for U,V,Z,C,j in q:
                if not (j>i and C==2 and Z<75.5):continue
                coleccion.append([u,v,z,U,V,Z])
    q=np.array(sorted(coleccion))
    return dict(pares_tejado_suelo=len(q),sobre_cubierta=limites(q[:,:3]),sobre_calle=limites(q[:,3:]),
        ultimos_interiores=int(np.count_nonzero(q[:,4]<0)),variacion_horizontal=niveles(np.linalg.norm(q[:,3:5]-q[:,:2],axis=1)))
def proyectar(ori,X,medio_pixel=False):
    q=(np.asarray(X)-ori['posicion'])@np.array(ori['base'])@np.diag([1,-1,-1])
    return np.array([ori['ancho'],ori['alto']])*.5-(.5 if medio_pixel else 0)+ori['focal']*q[:,:2]/q[:,2,None]
def camara():
    a=leer(D/'Opticas.json')
    ruta=P/a['control']['fuente']
    s=leer(ruta);obs=np.array([m['pixel']for m in s['muestras']]);X=np.array([m['local']for m in s['muestras']])
    v=Counter(m['arista_DGC_proxima']['tramo']for m in s['muestras'])
    o=np.array(s['camara']);f=288/np.tan(np.radians(s['lente']/2))
    A=X-o;A/=np.linalg.norm(A,axis=1)[:,None]
    Q=np.c_[obs-[511.5,287.5],np.full(len(X),f)]
    Q/=np.linalg.norm(Q,axis=1)[:,None]
    base=Rotation.align_vectors(Q,A)[0].as_matrix().T@np.diag([1,-1,-1])
    err=np.linalg.norm(proyectar(a['Ruta'],X,True)-obs,axis=1)
    assert np.allclose(a['Ruta']['base'],base,atol=1e-8) and max(err)<.01
    # Reserva. El emisor es el centro del farol modelado por el control independiente de Geometría.
    x=np.array(parts[556][1][0])
    tang=(x[6]-x[0])/np.linalg.norm(x[6]-x[0])
    farol=np.r_[Y[0]-.127*tang+.77*tang[[1,0]]*[1,-1],79.932+.48]
    return dict(sha256_sonda=sha(ruta),s=r(s['real']),reparto=v,muestras=len(X),error_maximo_px=float(max(err)),
        criterio='Óptica virtual a partir de 7 rayos del juego. Error de reproyección en doble precisión, sin cuantificar exactitud física.',
        control_hastial=dict(luz=res(farol),centro_proyectado_px=res(proyectar(a['Hastial'],farol[None,:])[0]),estimacion='Centro aparente de la luz en torno a (16, 199) en el marco de 390 × 519. Dato de reserva aproximado.'))
def programa_alfonso(args):
    h,y,d=campanas(args)
    d['sistema']='EPSG 25830. Sumar [437250,4572050,900] m al XYZ local. v exterior.'
    d['camara']=camara()
    c=G/'Portales/Corral/Corral554.json'
    cc=leer(c)
    d['F0554_5']=dict(xy=res([A,B]),ancho_m=r(w),vuelo_2025_control=dict(archivo='Geometria/Portales/Corral/Corral554.json',sha256=sha(c),
        n=cc['2025']['ajustados'],abs_mediana_p95_max_m=cc['2025']['residuo_z_absoluto'][2:]),criterio='La pared queda opaca. Ninguno de los pares de suelo por sí solo decide si existe un paso bajo la cubierta.')
    d['F0556_5_y_4']=dict(xy=res(Y),ancho_m=res(np.linalg.norm(np.diff(Y,axis=0),axis=1)),T=res(T),N=res(N),
        indicador='Se comprueba el posicionamiento de dos vuelos en el extremo alejado. Los ecos C6 no determinan el número de aberturas ni garantizan la permanencia de cada balcón.',
        campanas={'2025-09-13':esquina(h)})
    if y is not None:
        d['F0554_5']['pulsos_2025']=dobles(h)
        for nombre,m in [('2018-08-15',y[:,4]<220e6),('2018-09-13',y[:,4]>220e6)]:
            d['F0556_5_y_4']['campanas'][nombre]=esquina(y[m])
    return d
if __name__=='__main__':
    if len(sys.argv) not in (2,4):raise SystemExit('Uso: python contraste.py [437_4573.laz 436_4574.laz] salida.json')
    guardar(sys.argv[-1],programa_alfonso(sys.argv[1:]))
