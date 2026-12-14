"""Contraste óptico de la recta. La orientación no usa posiciones de las tabicas ensayadas."""
from base_recta import *
from pelayo import Camara,CAM,xyz,sez,j as opts,camara,homologos
from referencias import LEV,APOYO_E,LINEAS as L
def fuente(nombre):return SAL/nombre if (SAL/nombre).exists()else D/nombre
serie=leer(fuente('Trazos.json'))
perfil=leer(fuente('Perfil_recta.json'))
terraza=leer(fuente('Terraza.json'))
perfiles=leer(S/'Tabicas/Camara_con_banda.json')['perfiles']
def lecturas(tipo):
    v=[]
    for f in serie[tipo]['filas']:
        x,y,g,h,sel=np.asarray(f['lecturas']).T
        v.append((x,y,g,h,sel.astype(bool),f['polinomio']))
    return v
lejos30=lecturas('F30');cerca4=lecturas('F4')
def proy(q,p):
    z=q.proyectar(sez(p))
    return (z+.5)*16./15.-.5 if q.numero==30 else z
def cam4(o):
 q=o['camaras']['4']
 return Camara(np.r_[q['centro_sez'],q['angulos']],[q['f'],q['k']],4,np.array(q['centro_px'])-[480,319])
def yx(c,x):return c.proyectar(sez(x))
def linea(q,x,y):
    p=q.inversa(np.c_[x,y],8)*q.f
    a=np.polyfit(p[:,0],p[:,1],1)
    return p[:,1]-np.polyval(a,p[:,0])
def ajustar_k(f,centro,lecturas,usar=[0,1,2],fijar=None,imp=False):
 def muestra(k):return Camara(np.zeros(6),[f,k],4,centro)
 def err(k):
    q=muestra(k[0]);return np.concatenate([linea(q,x[v],y[v])for j,(x,y,_,_,v,_)in enumerate(lecturas)if j in usar])
 k=least_squares(err,[0.],loss='soft_l1',f_scale=.3,bounds=(-.25,.25)).x[0]if fijar is None else fijar
 q=muestra(k)
 if imp:
    print('k,f,centro',k,f,centro)
    for j,(x,y,_,_,v,_)in enumerate(lecturas):
      t=linea(q,x[v],y[v])
      print(j,len(t),np.around(np.percentile(t,[0,5,50,95,100]),3),np.around(np.mean(t*t)**.5,3))
 return k
reg=leer(S/'control_pretil.json');obs=leer(S/'medicion_pretil.json')
ret=reg['retorno'];P=np.array(obs['P']);T=np.array(obs['T']);N=np.array(obs['N'])
hin=ret['coronacion']['coef'];top=obs['perfiles']['coronacion']['ajuste'];origin=ret['desde_s'];centre=ret['centro_e_m'];half=reg['anchura_ensayo']*.5;end=reg['longitud_ensayo']
def izq(t,e=0.):
 t,e=np.broadcast_arrays(np.array(t),np.array(e))
 xy=P+t[...,None]*T+(centre+np.minimum(0.,t)*ret['coef_desvio']+e)[...,None]*N
 z=np.where(t<0,hin[0]+t*(hin[1]+t*hin[2]),top['z'][0]+t*(top['z'][1]-top['z'][0])/end)
 return np.concatenate([xy,z[...,None]],axis=-1)
CIMA=izq(0.)
def n4(q):return np.r_[q.o,q.a,q.f]
tc=np.linspace(-2.2,0,60)
tL=np.linspace(0,20,220)
cerca=izq(tc)
lejos=izq(tL,.195)
def ecerca(q):
    z=yx(q,cerca)[::-1]
    return (np.interp([443,498,551,598],z[:,1],z[:,0])-[270,263,253,244])/21.
def elejos(q):
    z=yx(q,lejos)[::-1]
    return (np.interp([22,89,167,210],z[:,0],z[:,1])-[526,494,454,434])/9.
def ajuste4(k,centro=[0,0],modo='sin_2010',excluir=(),pretil=True,with_eje=False,ini=None,fl=1.,prior=730.,centro_p=[270.,411.],imp=False,peso=1.,con_lejos=True):
    a=opts[modo]
    hom=homologos(a)
    gcp={n:(xy[4],w)for n,_,_,w,xy in LEV if 4 in xy}
    gcp.update({n:(xy[4],w)for n,w,xy in APOYO_E if 4 in xy})
    gcp={n:v for n,v in gcp.items()if n in hom and n not in excluir}
    obs=np.array([hom[n]for n in gcp])
    coords=np.array([q for q,w in gcp.values()]);sig=np.array([w for q,w in gcp.values()])
    lineas=np.array([p for _,_,p in L[4]])
    def cam(z):return Camara(z[:6],[z[6],k*(z[6]/730.)**2],4,centro)
    def err(z,solo=False):
      q=cam(z)
      pix=q.proyectar(obs)-coords
      pos=xyz(q.o)
      e=q.lineas(lineas[:,0],lineas[:,1],np.full(len(lineas),2,int))
      h=pos[2]-suelo(pos[None,:2])[0]
      pt=yx(q,CIMA)-centro_p
      if solo:return {n:np.round(d,1)for n,d in zip(gcp,pix)},pix,e,h,pt
      return np.r_[(pix/sig[:,None]).ravel(),(q.f-prior)/20.,(h-1.6)/.28,e/4.0*fl,pt/[15.,10.]*peso if pretil else [],
                   ecerca(q)*peso if with_eje else [],elejos(q)*peso if con_lejos else []]
    if ini is None:ini=n4(cam4(opts['separadas']))
    sol=least_squares(err,ini,x_scale='jac',loss='soft_l1',f_scale=2.)
    q=cam(sol.x);d,pix,e,h,pt=err(sol.x,True)
    pos=xyz(q.o)
    distancia=np.linalg.norm(pix,axis=1)
    lectura=dict(n=len(d),nombre_controles=list(d),mediana_residuo_px=round(float(np.median(distancia)),3),
      p90_residuo_px=round(float(np.quantile(distancia,.9)),3),verticales_px=red(e,3),
      altura_sobre_malla_m=red(h,3),residuo_esquina_px=red(pt,3),
      eje_en_x_px=red(ecerca(q)*21.,3),borde_en_y_px=red(elejos(q)*9.,3))
    return q,lectura
def evaluar(cam,p,indices,x):
   s,k,z,r,d,h=p
   n,X=np.broadcast_arrays(np.array(indices),np.array(x))
   z0=sez(xyzse(s-n*d,0.,z-n*h))
   z1=sez(xyzse(s+k-n*d,1.,z+r-n*h))
   p0=(z0-cam.o)@cam.R.T
   u=(z1-z0)@cam.R.T
   v=(X+.5)*15./16.-.5 if cam.numero==30 else X
   a=(v-cam.c[0])/cam.f;f=1.
   for _ in range(7):
     t=a/f
     e=(t*p0[...,2]-p0[...,0])/(u[...,0]-t*u[...,2])
     P=p0+e[...,None]*u
     y=P[...,1]/P[...,2]
     f=1.+cam.k*(t*t+y*y)
   V=cam.c[1]+cam.f*y*f
   if cam.numero==30:V=(V+.5)*16./15.-.5
   return V,e
def parametros(m):
    return [m[k]for k in ('s_superior','k','z_superior','sesgo_transversal','huella','contrahuella')]
def muestra(cam):
    return dict(posicion_local=red(xyz(cam.o),6),pk_e=red(recta(xyz(cam.o)[None,:2])[0],5),
             angulos=red(cam.a,7),f_px=red(cam.f,4),k=red(cam.k,7),centro=red(cam.c,4))
def rm(x):
    return float(np.mean(x*x)**.5)
def juntas(x,y):
    # Centrar por el desplazamiento vertical de la toma. El relieve se juzga con igual peso por arista.
    return np.array([np.median(y[x==i])for i in np.unique(x)])
def lectura(cam,inicio=1):
    iz=cam.numero==30
    f=lejos30[1:10]if iz else cerca4[:3]
    rows=np.vstack([np.c_[np.full(cta(v),i+(inicio if iz else 0)),x[v],y[v]]for i,(x,y,_,_,v,_)in enumerate(f)])
    return rows.T
def medir(cam,p,inicio):
    iz=cam.numero==30
    j,x,y=lectura(cam,inicio)
    v,e=evaluar(cam,p,j,x);raw=v-y
    esc=juntas(j,raw)
    offset=np.mean(esc)
    centro=210. if iz else 620.
    probadas=lejos30[1:10]if iz else cerca4[:3]
    yref=[v[-1][0]for v in probadas]
    calculado,eu=evaluar(cam,p,np.unique(j),centro)
    pendiente_ref=[v[-1][1]for v in probadas]
    py,pu=evaluar(cam,p,np.unique(j)[:,None],centro+np.array([-2.,2.]))
    pendiente_calculada=(py[:,1]-py[:,0])*25.
    if iz:
        j2=np.array([inicio-1,9+inicio,10+inicio])
        base=np.array([lejos30[i][-1][0]for i in (0,10,11)])
        vy,_=evaluar(cam,p,j2,210.)
        fuera=red(vy-base-offset,3)
    else:
        xa,ya,_,_,valid,_=cerca4[3]
        vy,_=evaluar(cam,p,3,xa[valid])
        fuera=red(np.median(vy-ya[valid])-offset,3)
    return dict(n=len(raw),indices=red(np.unique(j),0),intervalo_e=cuant(e),
        fuera_de_corte=cta((e< -2.165)|(e>2.866)),medianas_residuo_vertical=red(esc,3),
        rms_medianas=red(rm(esc),4),offset=red(offset,4),rms_medianas_centradas=red(rm(esc-offset),4),
        rms_completa=red(rm(raw),4),rms_centrada=red(rm(raw-offset),4),
        diferencia_de_intervalos=red(np.diff(calculado)-np.diff(yref),3),
        diferencia_pendiente_por_100px=red(pendiente_calculada-pendiente_ref,3),
        extrapolaciones_centradas=fuera)
def modulo_continuo(cam,inicio=1,shift=0.,kval=None,altura=None):
    v=perfil['modulos']['10']
    grad=v['contrahuella']/v['huella']
    k=v['k']if kval is None else kval
    r=grad*(k-v['k'])
    S1=perfil['ajuste_2025']['cambios'][1][0]
    Z1=v['z_superior']if altura is None else altura
    j,x,y=lectura(cam,inicio)
    def f(d):
        p=[S1+shift-.5*d[0],k,Z1,r,d[0],d[0]*grad]
        vy,_=evaluar(cam,p,j,x)
        t=juntas(j,vy-y)
        return t-t.mean()
    q=least_squares(f,[.3],bounds=(.20,.44),loss='soft_l1',f_scale=.3)
    return dict(huella=red(q.x[0],6),contrahuella=red(q.x[0]*grad,6),equivalente=red(v['huella']*10/q.x[0],4),
        rms=red(rm(q.fun),5))
def sensibilidad(cam):
    out=[]
    for n in (9,10,11):
        p=parametros(perfil['modulos'][str(n)])
        i=0 if n==9 else 1
        r=medir(cam,p,i)
        out.append([r['rms_medianas'],r['rms_medianas_centradas']])
    return dict(**muestra(cam),modulo=modulo_continuo(cam),rms_9_10_11=out)
def remate(c4,c30):
    from optica import cruce
    pc=terraza['picos']['actual'][0]
    ra=.188
    punto=np.array([pc[-2],pc[-1],pc[2]-ra])
    pos={4:np.array([937.,444.]),30:np.array([797.,727.])}
    tomas={4:c4,30:c30}
    xyz_est,ang=cruce(tomas,{4:pos[4],30:(pos[30]+.5)*15./16.-.5})
    xyz_est=xyz(xyz_est)
    fondos=np.array(terraza['diseño']['secciones'])
    def en(q):
        p=proy(q,punto)
        r=proy(q,punto+np.array([0.,0.,ra]))
        t=proy(q,fondos[:,1:4])
        return dict(centro_leido=red(pos[q.numero],1),centro_proyectado=red(p,2),desvio_px=red(p-pos[q.numero],2),
            radio_vertical_proyectado=red(abs(r[1]-p[1]),2),borde_proyectado=red(t[[0,5,10,15,20,22,25,30,35,-1]],2))
    return dict(motivo='Centro aproximado del volumen redondeado, lectura manual. Se estima el radio a partir de unos diez píxeles en F30. No interviene en la orientación ni en la solución de la escalera. Los dos centros de cámara usan apoyos arquitectónicos comunes. La imagen próxima corta el lado izquierdo del remate con el árbol.',
        centro_del_modelo=red(punto,5),radio_m=ra,F30=en(c30),F4=en(c4),angulo_rayos_grados=red(ang,3),
        cruce_libre=red(xyz_est,5),cruce_menos_modelo=red(xyz_est-punto,5))
def principal():
    k=ajustar_k(730,[0,0],cerca4);kx=[ajustar_k(730,[0,0],cerca4,usar=[j])for j in range(3)]
    def error(curv):
        q=Camara(np.zeros(6),[730.,curv],4,[0.,0.])
        return [red(rm(linea(q,x[v],y[v])),4)for x,y,_,_,v,_ in cerca4]
    lente=dict(k=red(k,8),k_por_trazo=red(kx,8),rms_sin=error(0.),rms_con=error(k),
        modelo='Modelo radial de un término en la convención del estudio de las puertas. Referido a f 730 px. Se estiman solo los tres primeros trazos. El cuarto queda fuera.')
    lejos={n:camara(v['parametros'],v['centro'])for n,v in perfiles.items()if n in ['todos','altura','sin_altura','centro','libre']}
    cerca={};gcp={}
    for modo in ('comun','separadas','sin_2010','sin_2017'):
        cerca[modo],gcp[modo]=ajuste4(k,modo=modo,with_eje=True)
    for nombre,peso,curv in [('ligera',.8,k),('fuerte',1.4,k),('primera_lente',1.,kx[0]),('tercera_lente',1.,kx[2])]:
        cerca[nombre],gcp[nombre]=ajuste4(curv,modo='comun',with_eje=True,peso=peso)
    Q=lejos['todos'];V=cerca['comun']
    print('K',lente)
    print('camera4',muestra(V),gcp['comun'])
    lado={};arriba={}
    for n in (9,10,11):
        p=parametros(perfil['modulos'][str(n)])
        lado[str(n)]=medir(V,p,0)
        arriba[str(n)]=medir(Q,p,0 if n==9 else 1)
        if n>9:arriba[str(n)+'_banda_fuera']=medir(Q,p,0)
        print('n',n,'F4',lado[str(n)],'F30',arriba[str(n)])
    ensayos={}
    for nombre,q in [('F30',Q),('F4',V)]:
        casos=[]
        for shift in (-.085,0.,.085):
            for kk in (.08,.12913951,.17):
                casos.append(dict(cambio_cabeza_m=shift,inclinacion_k=kk,**modulo_continuo(q,shift=shift,kval=kk)))
        ensayos[nombre]=casos
    alturas={}
    for nombre,q in [('F30',Q),('F4',V)]:
        alturas[nombre]={f'{i:+.3f}':modulo_continuo(q,altura=perfil['modulos']['10']['z_superior']+i)for i in [-.04,0.,.04]}
    contraste=dict(F30={k:sensibilidad(cam)for k,cam in lejos.items()},F4={k:sensibilidad(cam)for k,cam in cerca.items()})
    for t,d in contraste.items():print(t,[(k,v['modulo'])for k,v in d.items()])
    pico=remate(V,Q)
    print('pico',pico)
    datos=entorno()
    datos.update(estado='Medición de coherencia de formas. Las elecciones de línea y numeración son hipótesis. No mide directamente el número de tabicas.',
        fotos=serie['fuentes'],licencia=serie['licencia'],
        magnitudes='Diferencias en píxeles equivalentes de cada toma, positivas cuando el modelo cae más abajo en la imagen. Se evalúa la recta 3D a la abscisa de cada lectura. Se busca la mediana por canto, y luego cada canto cuenta una vez. Offset es la media de esas medianas. Centrar suprime solo una traslación vertical global por foto. No se suprimen ni escala ni rotación. Fuera de corte cuenta las lecturas prolongadas fuera del ancho del estudio.',
        limites='En F30 la numeración de 9 asocia el primer trazo oscuro al canto de cabeza y los demás a los ocho inferiores. La de 10 y 11 asigna la banda clara al canto de cabeza. Se ensayan también las dos con la banda fuera. Las extrapolaciones son para banda clara y dos primeros trazos por debajo de los nueve principales, incluso si caen fuera del tramo. F4 mide las tres aristas superiores y extrapola la cuarta.',
        modulo='Ajuste continuo de profundidad por el mismo principio, manteniendo el gradiente de la nube y la mitad de una huella entre el canto superior y el encuentro de planos. Equivalente es el desarrollo de los tres planos entre la profundidad óptica. No es un conteo. Se exige el mismo desplazamiento en todas las aristas de cada imagen. La numeración inicial es 1 en F30 y 0 en F4.',
        camaras='F30 usa las orientaciones de Tabicas/Camara_con_banda.json. La nominal es todos. Centro y libre son pruebas extremas. En F4 se orienta respecto de la cabecera y el pretil sin utilizar la posición de las gradas, con corrección radial estimada de su rectitud. La nominal es comun. Las alternativas varían la solución arquitectónica, el peso del pretil o la distorsión. En rms_9_10_11 cada pareja expresa el error de las medianas directo y centrado.',
        lente_F4=lente,apoyos_F4=gcp['comun'],comparacion_F30=arriba,comparacion_F4=lado,
        pruebas_camaras=contraste,pruebas_traza=ensayos,pruebas_altura=alturas,
        pico=pico)
    datos['fuentes'].update({x:sha(fuente(x+'.json'))for x in ('Trazos','Perfil_recta','Terraza')})
    datos['fuentes']['camara30']=sha(S/'Tabicas/Camara_con_banda.json')
    escribir('Perspectiva.json',datos)
if __name__=='__main__':principal()
