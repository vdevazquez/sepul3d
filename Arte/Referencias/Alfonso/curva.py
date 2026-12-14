"""Pretil en el encuentro de Alfonso VI y la Barbacana.
Los LAZ originales permiten ajustar y verificar la propuesta. Con el recorte de juego
se contrasta la propuesta sobre los puntos redondeados, sin volver a calcularla.
"""
from base import *
from contraste import proyectar
X0=21.06
X1=32.49
ESPESOR=.65
HOLGURA=.06
Z_BASE=73.74
from scipy.optimize import minimize
def perfil(h,actual=True):
    x,y,z,c=h[:,:4].T
    dz=z-suelo(x,y)
    ventana=(x>20.7)&(x<32.72)&(y>71.545)&(y<75.51)
    alto=ventana&(dz>.50)&(dz<1.20)&(c==3 if actual else np.isin(c,[1,3,4,6]))
    suelo0=ventana&np.isin(c,[2,11])
    return h[alto],h[suelo0]
def evaluar(k,X):return np.polyval(k,X-26.)
def ajustar(h,k,d,L):
    X=h[:,0]
    return least_squares(lambda p:evaluar(p,X)-h[:,k],np.polyfit(X-26,h[:,k],d),loss='soft_l1',f_scale=L).x
def cota(A,t,margin,f,x0,x1):
    # Minimizar la suma de las distancias verticales, exigiendo que los retornos de suelo de alta certeza queden fuera.
    x,y=A[:,:2].T
    a,b=t[:,:2].T
    mask=(a>x0-.15)&(a<x1+.15)&(abs(b-evaluar(f,a))<1.45)
    a=a[mask];b=b[mask]
    signo=np.sign(b-evaluar(f,a))
    def limite(p):
        return signo*(b-evaluar(p,a))/np.sqrt(1+evaluar(np.polyder(p),a)**2)-margin
    escala=np.array([.003,.02,.08,.28])
    q=minimize(lambda v:np.sum(np.hypot(.18, y-evaluar(f+escala*v,x))),np.zeros(4),method='SLSQP',
        constraints={'type':'ineq','fun':lambda v:limite(f+escala*v)},options=dict(maxiter=120,ftol=1e-10))
    return q.success,f+escala*q.x
def linea(k,w,z,x0,x1,m=14):
    x=np.linspace(x0,x1,m+1)
    y=evaluar(k,x);zz=evaluar(z,x)
    q=np.c_[x,y]
    # Bisectrices de los ángulos. La sección de cada franja conserva el ancho.
    e=np.diff(q,axis=0);e=e/np.linalg.norm(e,axis=1)[:,None]
    n=e[:,[1,0]]*[-1,1]
    a=np.vstack([n[:1],n]);b=np.vstack([n,n[-1:]])
    normal=(a+b)/(1+(a*b).sum(axis=1))[:,None]
    up=q+w*.5*normal;dn=q-w*.5*normal
    h=Polygon(np.r_[up,dn[::-1]])
    return q,h,up,dn,zz

def error(z):
    if not len(z):return {'n':0}
    return dict(n=len(z),mediana_m=r(np.median(z)),absoluto_med_p95_max_m=res(np.quantile(abs(z),[.5,.95,1])))
def medir(pol,kz,h,c):
    pts=sh.points(h[:,:2])
    ff=sh.covers(pol,pts)
    pie=sh.points(c[:,:2])
    dist=sh.distance(pol.boundary,pie)
    solape=sh.covers(pol,pie)
    return dict(altos_z=error(h[:,2]-evaluar(kz,h[:,0])),sobre_planta=int(sum(ff)),
        altos_en_huella_z=error(h[ff,2]-evaluar(kz,h[ff,0])),separacion_fuera_m=niveles(sh.distance(pol,pts[~ff])),
        suelo_n=len(c),suelo_en_huella=int(sum(solape)),holgura_minima_suelo_m=r(min(np.where(solape,-dist,dist))))
def exclusion(p):
    bandas=np.arange(20.,34.,2)
    resultado=[];union=[]
    # Validación espacial de la altura con los retornos completos.
    for a in bandas:
        test=(p[:,0]>=a)&(p[:,0]<a+2)
        if not sum(test):continue
        kz=ajustar(p[~test],2,2,.08)
        e=p[test,2]-evaluar(kz,p[test,0])
        resultado.append(dict(x=[a,a+2],z=error(e)))
        union.extend(e)
    return dict(bandas=resultado,combinada=error(np.array(union)))
def altos(h):
    x,y,z,c=h[:,:4].T
    dz=z-suelo(x,y)
    v=(x>20.7)&(x<31.3)&(y>72.48)&(y<75.51)&(dz>1.55)&(dz<2.5)&(c==4)
    q=h[v]
    intro=dict(lectura='Indicios situados fuera de la serie baja, a más de 1,55 m del suelo. Se excluyen del modelo por falta de identificación del objeto y su permanencia.',n=len(q))
    if h.shape[1]>=8:
        filas=[]
        for val in q:
            f=h[(h[:,4]==val[4])&(h[:,5]>val[5])]
            if len(f)==1:filas.append([int(f[0,3]),val[2]-f[0,2],val[7],f[0,7]])
        a=np.array(filas)
        if len(a):
            intro.update(pares=len(a),ultimo_en_suelo=int(np.sum(a[:,0]==2)),diferencia_z=niveles(a[:,1]),intensidad_mediana_por_orden=res(np.median(a[:,2:],axis=0)))
    return intro
def ficha(L,Y,Z,M):
    cam=leer(D/'Opticas.json')['Hastial']
    fr=proyectar(cam,np.c_[Z,M])
    nota='Lecturas aproximadas en el primer plano de la ficha 572. No intervienen en el ajuste del muro. La foto pudo preceder a una intervención en la vía.'
    p=np.array([[118,444],[150,447],[230,455],[302,464],[370,470]])
    v=np.interp(p[:,0],fr[:,0],fr[:,1])
    return dict(criterio=nota,anotaciones_px=res(p),frente_superior_px=res(fr[:5]),pie_proyectado_px=res(proyectar(cam,np.r_[Z[0],suelo(*Z[0])][None,:])[0]),
        pie_anotado_aproximado=[89,494],desfase_vertical_px=[None if x<fr[0,0] else r(a-y)for (x,y),a in zip(p,v)])
def solidos(up,dn,z,clave='Curva'):
    salida=[]
    for i,(a,b,c,d,h,H)in enumerate(zip(up,up[1:],dn,dn[1:],z,z[1:])):
        p=np.array([a,c,d,b])
        pol=Polygon(p)
        assert pol.is_valid and pol.area>.01 and pol.convex_hull.area-pol.area<.000001
        # La envolvente superior de la colisión protege el extremo más alto.
        # La geometría reproduce las diferentes alturas de sus cuatro esquinas.
        salida.append(dict(id=clave,elemento='Pretil de Alfonso VI · '+str(i+1),puntos=res(p),
            Zsuperior=r(max(h,H)),Zinferior=Z_BASE,alto=r(max(h,H)-Z_BASE),Zcorona=res([h,h,H,H])))
    return salida
def comprobar(geometria,h,b=None):
    k=geometria['planta']
    kz=geometria['cota']
    L,pol,Y,Z,M=linea(k,ESPESOR,kz,X0,X1)
    ret=dict(altura_incierta=altos(h),control_de_foto=ficha(L,Y,Z,M))
    p,t=perfil(h)
    ret['vuelo_2025']=medir(pol,kz,p,t)
    if b is not None:
        for i,k0 in enumerate([b[:,4]<220e6,b[:,4]>220e6]):
            a,f=perfil(b[k0],False)
            ret[['agosto_2018','septiembre_2018'][i]]=medir(pol,kz,a,f)
    for nombre,m in [('norte',Y),('sur',Z)]:
        nube=np.array([np.linspace(a,b,21) for a,b in zip(m,m[1:])]).reshape(-1,2)
        alturas=np.concatenate([np.linspace(a,b,21)for a,b in zip(M,M[1:])])
        suelo_nube=suelo(*nube.T)
        ret[nombre]=dict(resalto_sobre_rejilla=niveles(alturas-suelo_nube),cierre_bajo_rejilla=niveles(suelo_nube-Z_BASE))
    ejes={q[-1]:r(pol.distance(LineString(q[2]))) for q in vias if q[-1] in ('32451179','31729919','32451172')}
    rut=leer(P/'Arte/Geometria/Opticas.json')
    ret.update(longitud_m=r(LineString(L).length),superficie_m2=r(pol.area),separaciones_ejes_OSM_m=ejes,
        distancia_minima_camaras_m=sorted([(r(pol.distance(Point(cam['xyz'][:2]))),nom)for nom,cam in rut.items()])[:3],
        distancia_XY_a_0554_m=r(pol.distance(Polygon(parts[554][1][0]))),distancia_XY_a_0556_m=r(pol.distance(Polygon(parts[556][1][0]))))
    return ret,solidos(Y,Z,M)
def estimar(h,b):
    p,t=perfil(h)
    a,u=perfil(b,False)
    bruto=ajustar(p,1,3,.18)
    kz=ajustar(p,2,2,.08)
    opciones=[]
    for w in [.4,.5,.55,.6,.65,.68,.7,.75]:
        ok,d=cota(p,t,w/2+HOLGURA,bruto,X0,X1)
        if not ok:
            opciones.append(dict(espesor_m=w,solucion=False))
            continue
        L,pol,Y,Z,M=linea(d,w,kz,X0,X1)
        opts=dict(espesor_m=w,solucion=True)
        for k,q,w0 in [('2025',p,t),('2018',a,u)]:
            j=medir(pol,kz,q,w0)
            opts[k]={key:j[key]for key in ['sobre_planta','suelo_en_huella','holgura_minima_suelo_m']}
        opciones.append(opts)
    ok,ky=cota(p,t,ESPESOR/2+HOLGURA,bruto,X0,X1)
    assert ok
    geom=dict(planta=np.round(ky,12).tolist(),cota=np.round(kz,12).tolist(),explicacion='Polinomios en X local menos 26 m, coeficientes en orden descendente. Espesor nominal en la normal a cada segmento.',
        espesor_m=ESPESOR,holgura_calculo_m=HOLGURA,x_m=[X0,X1],z_inferior_m=Z_BASE)
    return dict(geometria=geom,sensibilidad=opciones,exclusion=exclusion(p))
def programa(arg):
    h,b,fuente=campanas(arg,(19.9,34.,70.8,76.4))
    if b is None:
        q=leer(D/'Curva.json')['geometria']
        c,v=comprobar(q,h)
        assert v==leer(D/'Prismas.json')
        return dict(**fuente,verificacion=c)
    z=estimar(h,b)
    c,v=comprobar(z['geometria'],h,b)
    assert c['vuelo_2025']['suelo_en_huella']==0 and c['vuelo_2025']['sobre_planta']>=31
    assert min(c['sur']['cierre_bajo_rejilla']['min_med_max_m'])>.35
    ruta=Path(arg[2]);ruta.mkdir(exist_ok=True,parents=True)
    guardar(ruta/'Prismas.json',v)
    return dict(**fuente,**z,verificacion=c,sha256_prismas=sha(ruta/'Prismas.json'),sistema='ETRS89 UTM 30N. Coordenadas relativas a 437250, 4572050 y cota 900 m.',
        alcance='Hipótesis de cerramiento curvo. El espesor y los límites longitudinales son provisionales. La cota inferior solo cierra la malla. La selección de pulsos se detalla en LEEME.md.')
if __name__=='__main__':
    if len(sys.argv) not in (1,4):raise SystemExit('Uso: python curva.py [437_4573.laz 436_4574.laz directorio_salida]')
    if len(sys.argv)==4:guardar(Path(sys.argv[3])/'Curva.json',programa(sys.argv[1:]))
    else:print(json.dumps(programa([]),indent=1,ensure_ascii=False))
