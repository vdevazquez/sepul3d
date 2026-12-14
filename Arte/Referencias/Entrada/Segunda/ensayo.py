"""Comprobación aislada del tramo bajo el portón de 0490.
No sustituye ni escribe la cuadrícula activa. La cota del vano no es un punto de apoyo.
"""
from registro import *
from scipy.optimize import minimize
from lectura_moviles import suelo
ORIGEN=305.
dim=suelo.shape[0]
def reaccion(q):
    grupos=[]
    otros=[]
    for j in (6,5):
        a=sector(490,j,q,1.15,4.45)
        u,d,l=transmitir(490,j,a)
        s=u-l if j==6 else u
        g=np.c_[a,s,d,np.full(len(u),j)]
        z=a[:,2]<(77.45 if j==5 else 76.87)
        grupos.append(g[(a[:,3]==2)&z])
        otros.append(g[np.isin(a[:,3],[1,6,11,17])&z])
    pts=np.vstack(grupos)
    assert len(pts)==39 and (pts[:,4]>220.e6).all()
    return pts,np.vstack(otros)
def xy(ij):
    return np.c_[ij[:,1]-ORIGEN,ORIGEN-ij[:,0]]*.5
def indice(pts):
    return np.floor(ORIGEN+2*np.c_[-pts[:,1],pts[:,0]]).astype(int)
def tri(q,dem):
    a,b=indice(q).T
    u,v=(ORIGEN+2*np.c_[-q[:,1],q[:,0]]).T-[a,b]
    return np.where(u+v<=1,(1-u-v)*dem[a,b]+u*dem[a+1,b]+v*dem[a,b+1],
        (u+v-1)*dem[a+1,b+1]+(1-u)*dem[a,b+1]+(1-v)*dem[a+1,b])
def bloquear(n):
    # Las coordenadas a resolución de 1 cm y las de máxima precisión pueden tocar celdas distintas.
    cubierto=np.zeros_like(suelo,dtype=bool)
    for nube in [n,datos()]:
        pt=nube[(nube[:,3]==2)|(nube[:,3]==12)]
        pt=pt[(abs(pt[:,0]-A[0])<18)&(abs(pt[:,1]-A[1])<15)]
        u,v=indice(pt).T
        for i in (0,1):
            for j in (0,1):cubierto[u+i,v+j]=True
    return cubierto
def observaciones(pts,nodos):
    # Función de forma por vértice de las dos caras con diagonal SO–NE.
    d=(pts[:,None,:2]-xy(nodos)[None,:,:])*2
    return (1.-np.maximum(abs(d).max(axis=-1),abs(d[:,:,1]-d[:,:,0]))).clip(0.,1.)
def dominio(pts,cubierto,radio=2.6,umbral=4.25):
    v=np.argwhere(~cubierto)
    pos=xy(v)
    k=(abs(pos[:,0]-A[0])<14.)&(abs(pos[:,1]-A[1])<10.)
    pos=pos[k];v=v[k]
    d=cKDTree(pts[:,:2]).query(pos)[0]
    puntos=sh.points(pos)
    front=sh.Polygon(P[490][1][0])
    limite=sh.distance(puntos,front)
    eje=sh.distance(puntos,sh.LineString(L))
    u,_,_=transmitir(490,6,pos)
    # Conservar contorno de la fachada, esquina occidental y pie de la contención.
    m=(u>umbral)&(limite>.94)&(eje>1.05)&(d<radio)
    return v[m]
def operador(nodos):
    # Curvaturas del firme y variación espacial de su corrección. El contorno se conserva.
    idx={tuple(e):k for k,e in enumerate(nodos)}
    n=len(idx)
    curvas=[]; cambios=[]; z=[]
    tocado=set()
    for u,v in nodos:
        for du,dv in [(1,0),(0,1),(1,1),(1,-1)]:
            for d in (-1,0,1):
                if (u+d*du,v+d*dv,du,dv) in tocado:continue
                tocado.add((u+d*du,v+d*dv,du,dv))
                e=(u+d*du,v+d*dv)
                c=np.zeros(n);r=np.zeros(n);h=0.
                for a,k,b in [(-1,1,0),(0,-2,-1),(1,1,1)]:
                    t=(e[0]+du*a,e[1]+dv*a)
                    h+=suelo[t]*k
                    if t in idx:
                        c[idx[t]]=k
                        r[idx[t]]=b
                denom=du*du+dv*dv
                curvas.append(c/denom);z.append(h/denom)
                if r.any():cambios.append(r/math.sqrt(denom))
    return np.array(curvas),np.array(z),np.array(cambios)
def cercania(pts,nodos,desfase,r):
    # Apoyo blando de planos móviles. Ajuste local de altura y dos pendientes en cada nodo.
    # Observaciones repetidas muy cercanas no multiplican su autoridad respecto a las demás.
    p=xy(nodos);q=pts[:,:2]
    t=cKDTree(q)
    d=t.query(p)[0]
    k=np.array(t.query_ball_point(q,.45,return_length=True),float)
    W=1./k
    f0=np.c_[q-A,np.ones(len(q))]
    z=pts[:,2]+desfase
    valor=[]
    for y in p:
        w=np.exp(-.5*np.sum((q-y)**2,axis=1)/(3.**2))*W
        gh=f0.T*w
        plano=np.linalg.solve(gh@f0,gh@z)
        valor.append(np.dot([*(y-A),1.],plano))
    return np.array(valor)-suelo[tuple(nodos.T)],(1.-(d/r)**2)**2
def bandas_paso(nodos):
    # Penalización de nuevas rampas bruscas junto al eje. Se evalúan las dos pendientes de cada celda.
    import scipy.sparse as sp
    idx={tuple(ij):k for k,ij in enumerate(nodos)}
    c=pendientes_reales(nodos)
    v=xy(c)+[.25,-.25]
    base=np.asarray(principal.coords)
    parte=base[(base[:,0]>=-63)&(base[:,0]<=-22)&(base[:,1]>-72)]
    dx=(np.diff(parte,axis=0))
    g=dx/np.linalg.norm(dx,axis=1)[:,None]
    a=[];b=[]
    for (i,j),p in zip(c,v):
        for u,t in enumerate(g):
            if abs((p-parte[u])@[t[1],-t[0]])>1.1:continue
            if (p-parte[u])@t<-.4 or (p-parte[u+1])@t>.4:continue
            for e,d in [((i,j),1),((i+1,j+1),-1)]:
                row=np.zeros(len(nodos))
                offset=0.
                for x,w in [((e[0],e[1]+d),2*d*t[0]),((e[0]+d,e[1]),-2*d*t[1]),(e,2*d*(t[1]-t[0]))]:
                    offset+=w*suelo[x]
                    if x in idx:row[idx[x]]+=w
                a.append(row);b.append(offset)
    return sp.csr_matrix(np.array(a)),np.array(b)
def resolver(pts,bloqueado,offset,radio=2.7,suavidad=.08,cambio=.01,cota=.75,apoyo=1.,umbral=4.25,penal=3.,taper=None):
    nodos=dominio(pts,bloqueado,radio,umbral)
    C,h,E=operador(nodos)
    B=observaciones(pts,nodos)
    residual=pts[:,2]+offset-tri(pts,suelo)
    K=B.T@B+suavidad*(C.T@C)+cambio*(E.T@E)+.001*np.eye(len(nodos))
    v=B.T@residual-suavidad*(C.T@h)
    if apoyo:
        objetivo,w=cercania(pts,nodos,offset,radio)
        K+=apoyo*np.diag(w)
        v+=apoyo*w*objetivo
    G,c=bandas_paso(nodos)
    maximo=np.maximum(abs(c),.205)
    def funcion(z):
        a=K@z
        h=G@z+c
        excess=h-h.clip(-maximo,maximo)
        return (.5*a-v)@z+.5*penal*(excess@excess), a-v+penal*(G.T@excess)
    caps=np.full(len(nodos),cota)
    if taper is not None:
        d=sh.distance(sh.points(xy(nodos)),sh.MultiPoint(pts[:,:2]).convex_hull)
        # Descenso progresivo hasta el nivel existente al aumentar la distancia al soporte del vuelo.
        f=np.clip(d/taper,0.,1.)
        caps*=(1.-f)**2*(1.+2.*f)
    sol=minimize(funcion,np.zeros(len(nodos)),method='L-BFGS-B',jac=True,bounds=[(0.,z)for z in caps],options=dict(ftol=1.e-12,gtol=1.e-9,maxiter=1200))
    assert sol.success
    dz=np.round(sol.x,6)
    dem=suelo.copy();dem[tuple(nodos.T)]+=dz
    assert np.max(abs(tri(pts,dem)-tri(pts,suelo)-B@dz))<1.e-8
    assert not (abs(dem[bloqueado]-suelo[bloqueado])>1.e-7).any()
    return dem
def retirar(pts,bloqueado,offset,**kwargs):
    # Cada iteración rehace el dominio sin usar ni XY ni altura de los ecos retirados.
    g=np.floor(pts[:,5]/2).astype(int)
    h=np.zeros(len(pts))
    p=[]
    for a in np.unique(g):
        hold=g==a
        trial=resolver(pts[~hold],bloqueado,offset,**kwargs)
        h[hold]=tri(pts[hold],trial)
        z=pts[hold,2]+offset
        p.append(dict(s_min_max_m=[int(2*a),int(2*a+2)],antes=balance(tri(pts[hold],suelo)-z),ensayo=balance(h[hold]-z)))
    return h,p
def perfiles_iguales(r1,r2):
    return abs(r1-r2).max()<1.e-7
def vial(x0,x1,bandas=None):
    if bandas is None:bandas=np.arange(-.6,.61,.15)
    base=np.asarray(principal.coords)
    tramo=base[(base[:,0] >=-63)&(base[:,0]<=-22)&(base[:,1]>-72)]
    t=np.arange(x0,x1,.027)
    # Offsets de cada segmento con unión por intersección en el quiebro.
    tg=np.diff(tramo,axis=0)
    tg/=np.linalg.norm(tg,axis=1)[:,None]
    ns=np.c_[-tg[:,1],tg[:,0]]
    v=[ns[0],*[(a+b)/(1+a@b)for a,b in zip(ns,ns[1:])],ns[-1]]
    return [np.c_[t,np.interp(t,*(tramo+np.array(v)*z).T)]for z in bandas]
def pendiente(way,rel):
    return np.diff(tri(way,rel))/np.linalg.norm(np.diff(way,axis=0),axis=1)
def relieve(vias,dem):
    z=np.hstack([pendiente(w,dem)for w in vias])
    return dict(inclinacion_p05_med_p95=percentiles(z),p95_absoluto=red(np.percentile(abs(z),95)),extremos=red([z.min(),z.max()]),n=len(z))
def pendientes_reales(nodos):
    m=set()
    for i,j in nodos:
        for a,b in [(i,j),(i-1,j),(i,j-1),(i-1,j-1)]:
            m.add((a,b))
    return np.array(sorted(m),int)
def campo(c,dem):
    i,j=c.T
    u=2*(dem[i,j+1]-dem[i,j]);v=2*(dem[i+1,j]-dem[i,j])
    w=2*(dem[i+1,j+1]-dem[i+1,j]);r=2*(dem[i+1,j+1]-dem[i,j+1])
    grad=np.r_[np.hypot(u,v),np.hypot(w,r)]
    return dict(triangulos=len(grad),pendiente_p05_med_p95=percentiles(grad),max_abs=red(np.max(grad)))
def perfil_calle(j,x,d):
    a,b=P[490][1][0][j+1],P[490][1][0][j]
    t=np.array(b)-a
    t=t/np.linalg.norm(t)
    return a+np.asarray(x).reshape(-1,1)*t+np.asarray(d).reshape(-1,1)*[t[1],-t[0]]
def comprobacion_porton(dem):
    from optica import eje
    from lectura_moviles import proyectar
    v=leer(raiz/'V21.json')
    u,xyz=eje(490)
    proy=[]
    for s in np.linspace(11.19,14.49,7):
        punto=np.array(xyz(s,0.))[:2]
        rayo=LineString([punto,v['pose'][:2]])
        altura=[]
        for lado in (L,C,B):
            corte=rayo.intersection(LineString(lado))
            cruce=np.array(corte.coords[0])
            h=np.interp(cruce[0],lado[:,0],R)
            razon=np.linalg.norm(cruce-punto)/np.linalg.norm(np.asarray(v['pose'][:2])-punto)
            altura.append((h-v['pose'][2]*razon)/(1.-razon))
        hs=max(altura)
        zf=tri(punto[None,:],dem)[0]
        px=proyectar(v['pose'],[xyz(s,h)for h in [79.18,75.84,hs,zf]],v['focal_px'],[1000.,666.5])
        proy.append(dict(abscisa=red(s),superior_px=red(px[0]),remate_px=red(px[2]),plano_bajo_px=red(px[1]),
            z_oculto_hasta=red(hs),z_base_malla=red(zf),pie_malla_px=red(px[3])))
    return dict(origen='Interpolación de ambos bordes y eje de la coronación de estudio 2025 sobre rayos de V21. El año de toma de la foto es desconocido. Puede haber cambiado el elemento.',
        credito='V21, Michael Jean, CC BY-SA 3.0. Observaciones en imagen y su interpretación publicadas con esa misma licencia.',
        caja_exterior_observada_px=[669,730,712,766],
        cota_inferior_puerta_modelada=75.84,
        lectura='El dintel permite estimar el emplazamiento. El corte de visibilidad del pretil impide resolver el encuentro inferior. La cota mínima de la pieza se prolongó como cierre oculto.',
        ejes=proy)
def contraste_terreno(pts,otros,q,n,reg):
    offset=reg['fechas']['2018-09-13']['suelo']['calzada_70m']['mediana_m']
    credito=reg['credito']
    lock=bloquear(n)
    dem=resolver(pts,lock,offset)
    h,p=retirar(pts,lock,offset)
    ij=np.argwhere(dem!=suelo)
    c=pendientes_reales(ij)
    assert np.all(suelo[lock]==dem[lock])
    x=xy(ij)
    z=pts[:,2]+offset
    deltas=dem[tuple(ij.T)]-suelo[tuple(ij.T)]
    exposicion=sh.MultiPoint(pts[:,:2]).convex_hull
    out=dict(credito=credito,control=reg['control'],ejes=reg['vias'],version='Prueba independiente del suelo ante 0490. Sin activar en la malla, la colisión ni los motores.',
       confianza='Contraste entre campañas. Las retiradas son controles espaciales internos, sujetos al sesgo de selección de parámetros y a cambios reales del pavimento. No certifican la cota actual.',
       parametros=dict(seleccion='39 C2 del barrido del 13/09/2018, d entre 1,15 y 4,45 m y cotas menores que 76,87 m en /6 y 77,45 m en /5. Se excluyen C2 altos sobre el muro y C7.',
        ajuste_vertical_m=offset,radio_apoyo_m=2.7,celda_m=.5,limite_elevacion_m=.75,peso_curvatura=.08,peso_variacion=.01,peso_apoyo_local=1.,peso_pendiente_al_eje=3.),
       dominio=dict(n=len(ij),celdas=len(c),superficie_tocada_m2=len(c)*.25,incremento_maximo_m=red(max(deltas)),
          rango_xy_m=red([x.min(axis=0),x.max(axis=0)]),nodos_en_casco_convexo=int(sh.covers(exposicion,sh.points(x)).sum()),
          distancia_soporte_C2_2018_max_m=red(cKDTree(pts[:,:2]).query(x)[0].max()),
          distancia_fachada_min_m=red(sh.distance(sh.points(x),sh.Polygon(P[490][1][0])).min()),
          distancia_pretil_min_m=red(sh.distance(sh.points(x),sh.LineString(L)).min()),
          nodos_con_C2_o_12_2025_modificados=int((dem[lock]!=suelo[lock]).sum()),
          sha256_suelo_base=hashlib.sha256((raiz.parents[1]/'Nube/suelo2025.json').read_bytes()).hexdigest()),
       muestra=dict(antes=balance(tri(pts,suelo)-z),ajuste=balance(tri(pts,dem)-z),retirada_en_bloques=balance(h-z),por_bloque=p),
       ptos_aparte=dict(),
       geometria=dict(antes=campo(c,suelo),ensayo=campo(c,dem)),
       proyeccion_vano=comprobacion_porton(dem))
    assert perfiles_iguales(tri(L,dem),tri(L,suelo))
    for j in (5,6):
        w=transmitir(490,j,np.zeros((1,2)))[2]
        banda=np.vstack([perfil_calle(j,np.arange(.0,w,.025),d)for d in [.0,.05,.14,.22]])
        d=tri(banda,dem)-tri(banda,suelo)
        assert max(abs(d))<1.e-7
        m=pts[:,-1]==j
        out['ptos_aparte']['cara_'+str(j)]=dict(base=balance(tri(pts[m],suelo)-z[m]),
            ajuste=balance(tri(pts[m],dem)-z[m]),bloques=balance(h[m]-z[m]),control_pie_0_22_m=dict(n=len(d),maximo_cambio_m=red(max(abs(d)))))
    for nom,s in [('Fueros',vial(-53.,-35.)),('central',vial(-49.6,-37.25)),('eje',vial(-53.,-35.,[0.]))]:
        out['geometria'][nom]=dict(antes=relieve(s,suelo),ensayo=relieve(s,dem),cambio_max_m=red(max(np.max(abs(tri(w,dem)-tri(w,suelo)))for w in s)))
    for name,cloud in [('nube2025_cm',n),('observaciones2025',datos())]:
        cerca=cloud[(np.linalg.norm(cloud[:,:2]-A,axis=1)<15.)]
        for clase in [2,12]:
            a=cerca[cerca[:,3]==clase]
            dif=tri(a,dem)-tri(a,suelo)
            assert not (abs(dif)>1.e-7).any()
            out['ptos_aparte'][name+'_C'+str(clase)]=dict(n=len(a),modificados=int((abs(dif)>1.e-7).sum()))
    for nombre,w in [('conjunto',otros),('bajo_la_propuesta',otros[abs(tri(otros,dem)-tri(otros,suelo))>1.e-7])]:
        o=w[:,2]+offset
        out['ptos_aparte']['C1_6_11_17_ocurrencia_'+nombre]=dict(
            clases={int(c):int((w[:,3]==c).sum())for c in np.unique(w[:,3])},
            cautela='No entran en el ajuste. Clasificación de objeto sin identificar y cotas recortadas. No se dan por suelo.',
            antes=balance(tri(w,suelo)-o),ensayo=balance(tri(w,dem)-o))
    varios=[]
    for yy,xv in fechas(q).items():
        a=sector(490,5,xv,4.45,6.)
        a=a[(a[:,3]==2)&(a[:,2]>=74.)&(a[:,2]<77.6)]
        b=a[:,2]+reg['fechas'][yy]['suelo']['calzada_70m']['mediana_m']
        varios.append(dict(fecha=yy,antes=balance(tri(a,suelo)-b),ensayo=balance(tri(a,dem)-b)))
    out['ptos_aparte']['c2_2018_4_45_a_6_m_cara_5']=varios
    pruebas=[]
    alt=reg['fechas']['2018-09-13']['hipotesis_3d']
    for nombre,dxy,dz in [('XYZ_tejados',alt['mediana_3_casas_dx_dy_m'],alt['suelo']['calzada_70m']['mediana_m']),
             ('Z_alto',[0.,0.],-.04),('Z_bajo',[0.,0.],-.15)]:
        corr=pts.copy()
        corr[:,:2]+=dxy
        tr=resolver(corr,lock,dz)
        i=tri(pts,tr)-tri(pts,dem)
        pruebas.append(dict(nombre=nombre,dxy_m=dxy,dz_m=dz,delta_cota_en_los_39=balance(i),
            diferencia_maxima_nodo_en_dominio_extendido=red(abs(tr-dem).max())))
    out['sensibilidad']=pruebas
    zcm=np.round(dem,2)
    # Comprobar una serialización de los vértices de ensayo a centímetros sin redondear los demás.
    zcm[dem==suelo]=suelo[dem==suelo]
    out['cm']=dict(ajuste=balance(tri(pts,zcm)-z),max_dif_m=red(abs(zcm-dem).max()),
        eje=relieve(vial(-53.,-35.),zcm),triangulos=campo(c,zcm))
    out['dominio']['incremento_total_m3_malla_interior']=red(np.sum(deltas)*.25)
    dentro=sh.covers(exposicion,sh.points(x))
    out['dominio']['nodos_fuera_envolvente_2018']=dict(n=int((~dentro).sum()),incrementos=percentiles(deltas[~dentro]),
        maximo_m=red(max(deltas[~dentro])),porcentaje_volumen=red(sum(deltas[~dentro])/sum(deltas)*100.))
    out['dominio']['envolvente_2d_m2']=red(exposicion.area)
    altitud=np.round(np.c_[ij,suelo[tuple(ij.T)],dem[tuple(ij.T)]],6).tolist()
    for fila in altitud:
        fila[0]=int(fila[0]);fila[1]=int(fila[1])
    tabla=dict(credito=credito,control=reg['control'],ensayo='Propuesta aislada. No incorporada a la rejilla ni a los motores.',
               sha256_suelo_base=out['dominio']['sha256_suelo_base'],columnas=['fila','columna','z_antes_m','z_propuesta_m'],nodos=altitud)
    return dem,out,tabla
if __name__=='__main__':
    q=leerq(sys.argv[1:])
    a,e=reaccion(q)
    dem,out,nodos=contraste_terreno(a,e,q,n25(),leer(carpeta/'Registro.json'))
    for j,k in [('Ensayo',out),('Nodos_prueba',nodos)]:
        (carpeta/(j+'.json')).write_text(json.dumps(k,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(out['dominio'])
    print(out['geometria'])
