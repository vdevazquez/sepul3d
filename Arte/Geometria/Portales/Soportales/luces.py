"""Mide las 12 bocas entre apoyos de las galerías norte y sur con respecto a la rasante y los ecos de suelo.
Ejecución en Arte/Geometria, tras pies.py. Pasar un NPZ local con (x,y,z,c) de la cobertura PNOA.
"""
from pies import *
from scipy.ndimage import minimum_filter
from scipy.spatial import cKDTree
def huecos():
    # La nº 6 utiliza como primera jamba un pie de la 5.
    # La nº 18 cierra el segundo hueco con el primer pie de 19.
    return [(5,0,1),(5,1,2),(5,2,3),(6,3,4),(6,4,5),(7,6,7),(7,7,8),
            (18,9,10),(18,10,11),(19,11,12),(19,12,13),(20,14,15)]
def traza(l,r,extremos):
    a=np.array(l['pos']);b=np.array(r['pos'])
    t=b-a;L=np.linalg.norm(t);t/=L
    n=np.array([-t[1],t[0]])
    p=lambda u,d:a+u*t+d*n
    return a,t,n,L,p
def dinteles(a,t,n,dist,s,d,z,geo):
    # Proyección XY ortogonal exacta de los triángulos sobre cada rayo conocido.
    # Subdivisión rectangular. La cota de techo es la primera coordenada Z por encima de la rasante + 1 cm.
    res=np.full(z.shape,np.inf)
    u=(geo[:,:,:2]-a)@t;v=(geo[:,:,:2]-a)@n
    ids=(u.max(1)>=s[0])&(u.min(1)<=s[-1])&(v.max(1)>=d[0])&(v.min(1)<=d[-1])
    for E,N,Z in zip(u[ids],v[ids],geo[ids,:,2]):
        A,B=E[1:]-E[0];C,D=N[1:]-N[0]
        det=A*D-B*C
        if abs(det)<1e-10:continue
        horizont=slice(s.searchsorted(E.min()-1e-8),s.searchsorted(E.max()+1e-8,'right'))
        vertic=slice(d.searchsorted(N.min()-1e-8),d.searchsorted(N.max()+1e-8,'right'))
        if horizont.start==horizont.stop or vertic.start==vertic.stop:continue
        X,Y=(s[horizont]-E[0])[None,:],(d[vertic]-N[0])[:,None]
        b=(D*X-B*Y)/det;c=(A*Y-C*X)/det
        H=Z[0]+b*(Z[1]-Z[0])+c*(Z[2]-Z[0])
        valid=(b>=-1e-7)&(c>=-1e-7)&(b+c<=1+1e-7)&(H>z[vertic,horizont]+.01)
        R=res[vertic,horizont];R[valid]=np.minimum(R[valid],H[valid])
    return res
def bandas(s,b):
    x=np.r_[False,b,False].astype(int);v=np.diff(x)
    return [[round(float(s[i]),4),round(float(s[j]),4)]for i,j in zip(np.flatnonzero(v==1),np.flatnonzero(v==-1)-1)]
def campo(obj):
    pol=sh.Polygon(obj['puntos'])
    valid=sh.contains_xy(pol,eco[:,0],eco[:,1])
    reg=eco[valid]
    x0,y0,x1,y1=pol.bounds
    q=np.mgrid[np.floor(2*x0)/2:x1:.5,np.floor(2*y0)/2:y1:.5].reshape(2,-1).T
    q=q[sh.contains_xy(pol,q[:,0],q[:,1])]
    v=suelo(q)
    m=arbol.query(q)[0]
    return dict(numero=obj['numero'],puntos=obj['puntos'],area_m2=round(pol.area,6),
        clase_2_dentro=int(valid.sum()),z_ecos_min_med_max_m=(np.quantile(reg[:,2],[0,.5,1]).round(4) if len(reg) else None),
        nodos_malla=len(q),z_malla_min_max_m=[round(min(v),4),round(max(v),4)],
        distancia_mediana_maxima_nodo_retorno_suelo_m=[round(np.median(m),4),round(np.max(m),4)])
def lectura(entrada):
    global eco,arbol
    fuente=np.load(entrada)
    dentro=(fuente['x']>59)&(fuente['x']<118)&(fuente['y']<-2)&(fuente['y']> -60)&(fuente['c']==2)
    eco=np.column_stack([fuente[k][dentro]for k in ['x','y','z']])
    arbol=cKDTree(eco[:,:2])
    bajos=leer(D/'Soportales_sin_suelo_observado.json')
    otros=[]
    for num,ini,fin,d in [(18,(87.34,-50.84),(79.31,-46.95),2.094),(19,(79.17,-47.19),(72.55,-43.21),2.461),(20,(72.55,-43.21),(69.83,-41.05),2.116)]:
        a,b=np.array(ini),np.array(fin)
        t=(b-a)/np.linalg.norm(b-a)
        n=np.array([-t[1],t[0]])
        otros.append(dict(numero=num,puntos=np.array([a,b,b-d*n,a-d*n]).round(5).tolist()))
    galeria=[campo(o)for o in bajos+otros]
    for f,g in zip(bajos,galeria):assert abs(f['area_m2']-g['area_m2'])<.002 and f['clase_2_dentro']==g['clase_2_dentro']==0
    cargar()
    superficies=sh.union_all(list(edificios.values()))
    geo=np.concatenate(list(trias.values()))
    test=[]
    espacio=[]
    seen={}
    paso=.0125
    radio=.275
    # Control de holgura vertical de un cuerpo de 1,84 m con sección horizontal circular.
    k=round(radio/paso)
    xy=np.arange(-k,k+1)*paso
    disco=(xy[:,None]**2+xy[None,:]**2<=radio**2+1e-10)
    for num,i,j in huecos():
        l,r=pilares[i],pilares[j];a,t,n,L,p=traza(l,r,None)
        seen[num]=seen.get(num,0)+1
        ref=('%d-%d'%(num,seen[num]))
        s=L*.5+np.arange(-np.floor(L*.5/paso),np.floor(L*.5/paso)+1)*paso
        d=np.arange(-84,91)*paso
        xx=a[0]+n[0]*d[:,None]+t[0]*s[None,:]
        yy=a[1]+n[1]*d[:,None]+t[1]*s[None,:]
        puntos=np.stack([xx,yy],axis=-1)
        z=suelo(puntos)
        front=(d>=-.75-1e-9)&(d<=.8+1e-9)
        techo=dinteles(a,t,n,L,s,d,z,geo)
        cabe=minimum_filter(techo,footprint=disco,mode='constant',cval=-np.inf)-z
        h=cabe[front].min(axis=0)
        clear=(h>1.84)
        shows=bandas(s,clear)
        centers=techo[front,len(s)//2]-z[front,len(s)//2]
        fcent=centers[np.isfinite(centers)]
        q=geo[0,0]
        intersectan=[b for b,B in edificios.items()if B.intersects(sh.LineString([p(L/2,-.75),p(L/2,.80)]))]
        dgc=sh.contains_xy(superficies,xx,yy)
        longitud=lambda key:np.min((np.array(r[key])-a)@t)-np.max((np.array(l[key])-a)@t)
        def redondear(x):
            return round(float(x),4) if np.isfinite(x) else None
        flujo=dict(boca=ref,numero=num,izq=l['clave'],der=r['clave'],ejes_m=redondear(L),
                 pie_m=redondear(longitud('pie_xy')),colision_m=redondear(longitud('origen')),
                 frente_fisico_m=redondear(max([b-a for a,b in shows]+[0.])),
                 galibo_centro_m=redondear(fcent.min() if len(fcent)else np.inf),
                 galibo_cuerpo_centro_m=redondear(h[len(s)//2]),altura_a_1_84=bool(clear[len(s)//2]),
                 cota_rejilla_centro_m=redondear(z[84,len(s)//2]),desnivel_centro_m=redondear(np.ptp(z[front,len(s)//2])),
                 max_pendiente_pct=redondear(np.max(np.abs(np.diff(z[front,len(s)//2])))/paso*100),
                 cruza_dgc=' '.join(map(str,intersectan)))
        espacio.append(flujo)
        test.append(dict(**flujo,intervalos_m=shows,s_abscisa=s.round(6),A=a,T=t,N=n,L=L,centro=p(L/2,0),
             cota_xy_centro=round(float(suelo(p(L/2,0))),6),niveles_centro=[list(q)for q in np.c_[d[front],z[front,len(s)//2]].round(6)]))
        print(str(ref),*(flujo[f]for f in ['pie_m','colision_m','frente_fisico_m','galibo_cuerpo_centro_m','desnivel_centro_m','max_pendiente_pct','cruza_dgc']))
    for q in galeria: print(q['numero'],q['area_m2'],q['clase_2_dentro'],q['z_malla_min_max_m'],q['distancia_mediana_maxima_nodo_retorno_suelo_m'])
    csvd('Luces.csv',espacio)
    guardar('Luces.json',dict(sha256=programas,vuelo='LiDAR-PNOA-cob3 2022-2025, 13 de septiembre de 2025, IGN, ITACyL, CC BY 4.0 scne.es. Datos propios derivados en EPSG 25830 con origen 437250,4572050,900.',
         muestreo_m=paso,radio_m=radio,alto_m=1.84,limites='Boca exterior de −0,75 a +0,80 m respecto al eje de basas. Las alturas de cada rayo se cuentan a partir de Z de la rasante interpolada más 1 cm. La distancia entre basas se proyecta sobre el eje de centros. Se informa del intervalo más amplio de centros que permite el paso de un cilindro sin interceptar techos. No acredita el acceso si hay pendientes, colisión catastral o provisionales.',
         franjas=galeria,bocas=test))
if __name__=='__main__':lectura(sys.argv[1])
