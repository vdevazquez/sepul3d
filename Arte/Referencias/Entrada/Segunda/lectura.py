"""Segunda cobertura PNOA. Este lector NO descarga ni conserva los puntos de la campaña.
Recibe dos LAZ del catálogo público, primero la tesela sur y después la norte.
Las fechas se calculan en UTC a partir de tiempo GPS ajustado, con 18 s de desfase GPS−UTC en 2018.
"""
from pathlib import Path
import sys,math,datetime,hashlib,json
sys.dont_write_bytecode=True
carpeta=Path(__file__).resolve().parent
sys.path.insert(0,str(carpeta.parent))
from cubierta import *
from lectura_moviles import piso
from scipy.optimize import least_squares
import laspy
URL='https://ftp.itacyl.es/cartografia/02_Altimetria/023_LIDAR/2017-2021/LAZ_RGBIr/Resto-CYL_LAZ_rgbi/H50_0431/'
CNIG='https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec='
HASH={'4572':'edeff4e64a021887799a5e6e98f7b8777466fa290374903d489b90eb9160048d',
      '4574':'459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900'}
def fecha(t):
    return (datetime.datetime(1980,1,6,tzinfo=datetime.timezone.utc)+datetime.timedelta(seconds=float(t)+1.e9-18.)).isoformat()
def cargar(path,franja):
    nominal='LIDAR_PNOA_H10-0431_2-1_xy_436-'+franja+'_SE-17_hu30_rgbi.laz'
    if path.is_dir():path=path/nominal
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    if sha!=HASH[franja]:raise ValueError('La tesela examinada no corresponde al hash del contraste publicado')
    seq=0 if franja=='4572' else 1
    ficha=dict(nombre=nominal,url=URL+nominal,bytes=path.stat().st_size,sha256=sha,
             CNIG_RGB=CNIG+str(10302472+seq),CNIG_IRC=CNIG+str(10308118+seq))
    with laspy.open(path)as l:
        assert l.header.global_encoding.gps_time_type==1
        ficha.update(registros=int(l.header.point_count),creacion_LAS=l.header.creation_date.isoformat())
        trozos=[]
        for d in l.chunk_iterator(380000):
            x=np.asarray(d.x)-437250
            y=np.asarray(d.y)-4572050
            m=(abs(x)<128)&(abs(y)<146)&~np.asarray(d.withheld,dtype=bool)
            if not m.any():continue
            z=np.asarray(d.z)-900
            c=np.asarray(d.classification)
            t=np.asarray(d.gps_time)
            trozos.append(np.c_[x[m],y[m],z[m],c[m],t[m]])
    q=np.vstack(trozos)
    ficha['ventana_n']=len(q);ficha['intervalos_locales_UTC']=[]
    tiempos=np.sort(q[:,4])
    for a in np.split(tiempos,np.where(np.diff(tiempos)>60)[0]+1):
        ficha['intervalos_locales_UTC'].append(dict(desde=fecha(a.min()),hasta=fecha(a.max()),n=len(a)))
    return q,ficha
def n25():
    # XYZ y clase de los datos 2025 de Nube, ya repartidos en el paquete de trabajo.
    f=raiz.parents[1]/'Nube/puntos.xyzc'
    n=f.stat().st_size//10
    v=np.fromfile(f,dtype='<i2',count=3*n).reshape((3,n))
    c=np.fromfile(f,dtype='u1',count=n,offset=9*n)
    return np.column_stack([np.cumsum(v,axis=1,dtype=np.int64).T*.01,c])
def percentiles(v):
    return red(np.percentile(v,[5,50,95]))if len(v) else []
def balance(x):
    if not len(x):return dict(n=0)
    return dict(n=len(x),p05_p50_p95_m=percentiles(x),error_abs_p50_p95_m=red(np.percentile(abs(x),[50,95])))
def parejas(v18,v25):
    if not len(v18)or not len(v25):return dict(n=0)
    # Contraste de estabilidad con vecinos mutuos C2 a menos de 0,30 m en planta.
    x=v18[v18[:,3]==2];y=v25[v25[:,3]==2]
    if not len(x)or not len(y):return dict(n=0)
    d,j=cKDTree(y[:,:2]).query(x[:,:2]); _,k=cKDTree(x[:,:2]).query(y[:,:2])
    m=(d<=.30)&(k[j]==np.arange(len(j)))
    return dict(separacion_xy_m=percentiles(d[m]),z_2025_menos_2018=balance(y[j[m],2]-x[m,2]))
def perfil_tejados(q):
    out={}
    cub=leer(raiz/'Cubiertas.json')['partes']
    for k,c in cub.items():
        i=int(k);p=Polygon(P[i][1][0])
        muestra=q[(q[:,3]==6)&contains_xy(p.buffer(-.5),*q[:,:2].T)]
        tri=np.asarray(c['puntos'])[c['tri']]
        z=corte_vertical(tri,muestra[:,:2])
        assert np.isfinite(z).all()
        out[i]=dict(envolvente_2025_menos_c6_2018=balance(z-muestra[:,2]),
                    mediana_c6_2018_m=red(np.median(muestra[:,2])))
    return out
def transmitir(i,j,x):
    p=np.array(P[i][1][0])
    a,b=(p[j+1],p[j])if i!=396 else (p[5],p[4])
    l=np.linalg.norm(b-a);t=(b-a)/l;n=np.array([t[1],-t[0]])
    return (x[:,:2]-a)@t,(x[:,:2]-a)@n,l
def sector(i,j,x,d0,d1,u0=0.,u1=1.e6):
    u,d,l=transmitir(i,j,x)
    z0,z1=(73.,81.) if i==490 else (107.,112.)
    m=(u>=u0)&(u<min(l,u1))&(d>=d0)&(d<d1)&(x[:,2]>=z0)&(x[:,2]<=z1)
    return x[m]
def resumen(i,j,x):
    if not len(x):return {}
    u,d,l=transmitir(i,j,x)
    z=x[:,2];dif=piso(*x[:,:2].T)-z
    salida={}
    for clase in np.unique(x[:,3]):
        m=x[:,3]==clase
        r=dict(n=int(m.sum()),d_min_max_m=red([d[m].min(),d[m].max()]),z_p05_p50_p95_m=percentiles(z[m]),
              dz_malla_base_menos_ecos_m=balance(dif[m]))
        if x.shape[1]>4:r['fechas_utc']=sorted(set(fecha(t)[:10]for t in x[m,4]))
        salida[int(clase)]=r
    return salida
def reja(q,nueva):
    out=[]
    # franja de luz libre de unos 2,29 m centrada en el vano del modelo. Se evitan los extremos.
    for lo,hi in [(0,.25),(.25,.75),(.75,1.2),(1.2,1.6),(1.6,2.1),(2.1,2.6),(2.6,3.5),(3.5,4.5)]:
        seccion=lambda t:sector(396,5,t,lo,hi,1.06,3.11)
        a,b=seccion(q),seccion(nueva)
        out.append(dict(d_m=[lo,hi],clases_2018=resumen(396,5,a),clases_2025=resumen(396,5,b)))
    return out
def calles(q,nueva):
    out={}
    for j in [6,5]:
        a=sector(490,j,q,0.,6.)
        b=sector(490,j,nueva,0.,6.)
        o=dict(controles_c2=parejas(a,b),por_franja=[])
        for d0,d1 in [(0,1.),(1.,2.),(2.,3.4),(3.4,4.4),(4.4,6.)]:
            r=sector(490,j,a,d0,d1)
            s=sector(490,j,b,d0,d1)
            o['por_franja'].append(dict(d_m=[d0,d1],clases_2018=resumen(490,j,r),clases_2025=resumen(490,j,s)))
        # Por debajo del nivel occidental del zócalo se obtienen estimaciones conservadoras.
        # Nunca se reclasifica C7 como suelo. El ajuste no utiliza las clases 1,3,6,7,11,17.
        u,d,l=transmitir(490,j,a)
        cand=a[(a[:,3]==2)&(d>=1.15)&(d<4.45)&(a[:,2]<(77.45 if j==5 else 76.87))]
        if len(cand)>=5:
            y=transmitir(490,j,cand)[0]
            t=np.c_[np.ones(len(y)),y]
            c=least_squares(lambda v:t@v-cand[:,2],[76.,.06],loss='soft_l1',f_scale=.065)
            g0,g1=(10.5,11.62638)if j==6 else (0,3.05)
            m=(y>=g0)&(y<=g1)
            o['ajuste_1D']=dict(n=len(y),parametros_z0_dzdu=red(c.x),residuo=balance(t@c.x-cand[:,2]),
                u_cubierta_m=red([y.min(),y.max()]),ecos_bajo_porton=int(m.sum()),
                z_porton_p05_p50_p95_m=percentiles(cand[m,2]),
                dz_malla_base_menos_c2_bajo_porton=balance(piso(*cand[m,:2].T)-cand[m,2]))
        out[j]=o
    return out
def registro(q,n):
    zonas={}
    for nom,x,y,w,h in [('DosAlas',-82,-58,13,4),('Porton',-42,-50,16,8),('Bajada',-17,-39,8,5),('Galeria',-76,42,12,8),('Plaza',72,-22,18,9),('Azogue',28,59,8,12)]:
        def cerca(v):return v[(abs(v[:,0]-x)<w)&(abs(v[:,1]-y)<h)]
        zonas[nom]=parejas(cerca(q),cerca(n))
    return zonas
def trabajo(sur,norte):
    a,f=cargar(sur,'4572');b,g=cargar(norte,'4574')
    q=np.vstack([a,b])
    n=n25()
    return dict(serie='Segunda cobertura PNOA. Inicio de campaña SE-17. Las marcas de tiempo del recorte son de 2018.',
        credito='Obra derivada de LiDAR-PNOA-cob2 2017 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',
        control='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',
        unidad='Metros locales de Blender en E−437250, N−4572050 y H−900. EPSG 25830. H en altura ortométrica.',
        limites='Solo contraste. Clases y coberturas diferentes, sin correspondencia punto a punto. Sin cambios de rasante o modelos.',
        fuentes=[f,g],comparacion_C2=registro(q,n),cubiertas=perfil_tejados(q),frentes_0490=calles(q,n),reja_oriental_0396=reja(q,n))
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('Uso: python lectura.py ruta_a_436-4572.laz ruta_a_436-4574.laz')
    j=trabajo(*[Path(v)for v in sys.argv[1:]])
    (carpeta/'Contraste.json').write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Fechas de vuelo',sorted({r['desde'][:10]for f in j['fuentes']for r in f['intervalos_locales_UTC']}))
    for k,v in j['frentes_0490'].items():print(k,v.get('ajuste_1D'))
