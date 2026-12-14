"""Propuesta de una única delimitación de material y sus curvas de lectura.
El recorte usa el terreno del juego sin cambios de cota, paso, cámara o cierre.
"""
from canal import *
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Point
from shapely.ops import unary_union
from scipy.spatial import cKDTree
def interpolar(x,g,a):return np.column_stack([np.interp(x,g,y)for y in a.T])
def versor(v):return v/np.maximum(norma(v)[...,None],1.e-13)
def preparar_base():
    casos=json.loads((R/'Orientacion.json').read_text())['sectores']
    s=np.round(np.arange(53.2,85.801,.2),3)
    por_tramo=[]
    for clave in ['recta','curva_alta','abside']:
        A=np.median(np.array([t['lineas']for t in casos[clave]['ensayos']]),axis=0)
        # Transferir en las normales perpendiculares a cada segmento del eje original.
        D=np.column_stack([np.median(A[:,1:4],axis=1),A[:,4:7]])
        por_tramo.append(interpolar(s,A[:,0],D))
    def mezcla(iz,de,a,b):
        u=np.clip((s[:,None]-a)/(b-a),0,1)
        return iz+(de-iz)*(u*u*(3-2*u))
    return np.column_stack([s,mezcla(mezcla(*por_tramo[:2],64.6,67.4),por_tramo[2],76.4,80.2)])
def suavizar(B,sigma=.68):
    s,c,r,l,delta=B.T
    p=EJE.xy(s,c)
    u=np.r_[0.,np.cumsum(norma(np.diff(p,axis=0)))]
    t=np.linspace(0,u[-1],int(u[-1]*10)+1)
    dt=t[1]
    def smooth(v,sg=sigma):
        a=interpolar(t,u,v)
        # Prolongación tangente para no acortar extremos.
        m=int(sg*4/dt)+2
        b=np.arange(1,m+1)[:,None]
        con=np.vstack([a[0]+(a[0]-a[5])*b[::-1]*.2,a,a[-1]+(a[-1]-a[-6])*b*.2])
        return gaussian_filter1d(con,sg/dt,axis=0)[m:-m]
    centro=smooth(p)
    tang=versor(np.gradient(centro,axis=0));n=tang[:,::-1]*[-1.,1.]
    N=interpolar(u,t,n)
    q=interpolar(u,t,centro)
    dist=np.column_stack([np.sum((EJE.xy(s,j)-q)*N,axis=1)for j in (r,l)])
    b=smooth(dist,.78)
    longitud=np.r_[0.,np.cumsum(norma(np.diff(centro,axis=0)))]
    pk=np.interp(t,u,s)
    return np.column_stack([pk,centro,b,longitud,n])
def lineas(A):
    s,x,y,r,l,u,nx,ny=A.T
    p=A[:,1:3]
    return [p,p+A[:,-2:]*r[:,None],p+A[:,-2:]*l[:,None]]
def aplicar(A,D=.65,I=.76):
    # Acotar las bandas lisas con el apoyo exterior de clase 2, no con los árboles.
    s,x,y,r,l,u,nx,ny=A.T
    p=A[:,1:3];N=A[:,-2:]
    a=p+N*(r-D)[:,None];b=p+N*(l+I)[:,None]
    g=np.asarray(FIRME.exterior.coords)[:-1]
    cortes=np.array([EJE.xy(v,limites(v))for v in [50.68,88.75]])
    # Los puntos de corte se sitúan sobre las aristas originales.
    for x in cortes.reshape(-1,2):assert Point(x).distance(FIRME.exterior)<1.e-6
    J=EJE.se(g)[0]
    assert J[21]<50.68<J[22]and J[32]<88.75<J[33]and J[36]>88.75>J[37]and J[50]<50.68<J[49]
    def side(z):
        return np.array(LineString(z).simplify(.017,preserve_topology=True).coords)
    arr=np.vstack([g[:22],cortes[0,0],side(a),cortes[1,0],g[33:37],cortes[1,1],side(b)[::-1],cortes[0,1],g[50:]]).round(5)
    m=Polygon(arr)
    assert m.is_valid
    return m
def comprobar(w,B,A,D,I,m):
    s,c,r,l,d=B.T
    cen,der,izq=lineas(A)
    aristas={}
    for k,y,t in [('canal',cen,c),('derecha',der,r),('izquierda',izq,l)]:
        z=LineString(y)
        dr=np.array([Point(g).distance(z)for g in EJE.xy(s,t)])
        k70=(s>=69)&(s<=72)
        aristas[k]=dict(distancia_m=qs(dr),pk_maxima=float(s[dr.argmax()]),giro_m=qs(dr[k70]))
    perfiles=Datos(w)
    soportes={}
    cen2=Tramo(cen)
    k=(w.c==2)&(perfiles.s>49)&(perfiles.s<89)&(abs(perfiles.e)<6)
    t=np.zeros(len(k));e=np.full(len(k),99.)
    t[k],e[k]=cen2.se(w.xy[k])
    puntos=np.interp(t,A[:,5],A[:,0])
    for k,signo,dist,ancho in [('derecha',-1.,A[:,3],D),('izquierda',1.,A[:,4],I)]:
        separacion=(e-np.interp(t,A[:,5],dist))*signo
        coincide=(w.c==2)&(separacion>0)&(separacion<ancho+.25)&(abs(perfiles.dh)<.46)&(t>0)&(t<A[-1,5])
        a=[]
        for pk in np.arange(53.,86.):
            h=coincide&(puntos>=pk)&(puntos<pk+1)
            a.append([int(pk),int(h.sum()),int((h&(w.m==1)).sum()),round(float(np.max(separacion[h])),3) if h.any()else None])
        q=A[:,1:3]+A[:,-2:]*(dist+ancho*signo)[:,None]
        d2=w.suelo_k.query(q)[0]
        soportes[k]=dict(ancho_m=ancho,ecos=int(coincide.sum()),pulsos_simples=int((coincide&(w.m==1)).sum()),
            distancia_de_extremo_a_clase_2_m=qs(d2),pk_maxima=round(float(A[d2.argmax(),0]),3),
            separacion_m=qs(separacion[coincide]),campos=['pk','ecos','simples','mayor_separacion_m'],por_metro=a)
    curvas={}
    for h in [.38,.50,.95,1.2]:
        alt=suavizar(B,h)
        curvas[h]=dict(maximo_desplazamiento_centro_m=round(float(norma(alt[:,1:3]-A[:,1:3]).max()),5),diferencia_area_m2=round(float(m.symmetric_difference(aplicar(alt,D,I)).area),4))
    cierres={}
    for k,archivo in [('cierre',R.parent/'prismas_cierre.json'),('pretil',M.aqui/'mobiliario_pretil.json')]:
        piezas=unary_union([Polygon(v['puntos'])for v in M.leer(archivo)])
        cierres[k]=dict(interseccion_nueva_m2=round(m.intersection(piezas).area,6),interseccion_anterior_m2=round(FIRME.intersection(piezas).area,6),distancia_nueva_m=round(m.distance(piezas),4))
    return dict(centro_sobre_corte_transversal=True,longitud_eje_m=round(float(A[-1,5]),4),ancho_entre_bordes_m=qs(A[:,4]-A[:,3]),ancho_total_soporte_m=qs(A[:,4]-A[:,3]+D+I),desviacion_de_ejes=aristas,variacion_al_suavizar=curvas,
        bandas=soportes,area_anterior_m2=round(FIRME.area,5),area_propuesta_m2=round(m.area,5),area_retirada_m2=round(FIRME.difference(m).area,5),area_incorporada_m2=round(m.difference(FIRME).area,5),
        cierres=cierres,perimetro_vertices=len(m.exterior.coords)-1,pk_desplazamiento_maximo_m=round(float(B[:,4].max()),5))
def generar(w,escribir):
    B=preparar_base()
    A=suavizar(B);D,I=.65,.76
    p=aplicar(A,D,I);c=comprobar(w,B,A,D,I,p)
    for k,v in c.items():
        if k=='bandas':
            for lado,t in v.items():print(lado,{a:b for a,b in t.items()if a!='por_metro'},[f for f in t['por_metro']if f[1]<2])
        else:print(k,v)
    # Guía de lectura cada 40 cm para los fragmentos del material. Los extremos no son juntas.
    take=np.unique(np.r_[np.arange(0,len(A),4),len(A)-1])
    m=M.leer(R/'Firme_anterior.json')[0].copy()
    m.update(estado='Estudio de material. La sección visible del empedrado y de sus bordes se estima con el perfil transversal de la nube entre los metros 53,20 y 85,80. Los límites lisos laterales, despiece y anchura de la canaleta son provisionales. El soporte no clasifica escalones ni anchura transitable.',
             puntos=np.array(p.exterior.coords)[:-1])
    E=dict(serie='ES01',sistema='Ejes locales sobre ETRS89 / UTM 30N. Metros al este y norte respecto a 437250 y 4572050.',campos=['pk_osm','este','norte','borde_derecho','borde_izquierdo','longitud_sobre_canal','normal_este','normal_norte'],
        datos=A[take].round(5),ancho_canal=.355,ancho_bordillo=.145,
        referencias='Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © Colaboradores de OpenStreetMap, ODbL 1.0, vía 292662915. Material provisional según observación de los elementos exteriores, sin calco de fotografías.')
    if escribir:
        guardar('Firme_estudio.json',[m])
        guardar('Bandas_estudio.json',E)
        guardar('Control_mascara.json',c)
if __name__=='__main__':generar(Nube(sys.argv[1]),'--guardar'in sys.argv)
