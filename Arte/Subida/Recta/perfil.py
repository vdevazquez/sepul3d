"""Dos cambios de pendiente en la calle. Prueba de escalones aislada de la malla de juego."""
from base_recta import *
from scipy.optimize import minimize
class Med:
  def __init__(self,w,filtro):
    self.w=w;self.sel=filtro;self.i=np.flatnonzero(filtro);self.s=w.s[filtro];self.e=w.e[filtro];self.z=zref(w)[filtro];self.c=w.c[filtro]
    self.d=np.column_stack([np.ones(len(self.s)),self.s-90,self.e])
def medir(w,c1=-1.85,c2=2.16,adicional=False,l=87.,r=93.5,lam=.12):
   s,e=w.s,w.e;t=s-lam*e
   i=(t>=l)&(t<=r)&(e>=c1)&(e<=c2)&~w.edif&~w.pretil
   if adicional:i&=(w.l==w.t)&~w.tejado&(np.abs(w.z-suelo(w.xy))<.42)&(w.c<=4)
   else:i&=w.c2
   return Med(w,i)
def estimar(s,e,Q,h=.17):
   aa,bb,cc,al,bl,cl,au,bu,cu=Q
   t=s-90
   center=aa+bb*t+cc*e
   low=al+bl*(t+2)+cl*e
   high=au+bu*(t-1)+cu*e
   if h<.001:return np.minimum(high,np.maximum(low,center))
   def suave(x,n):
      p=max(h*n,.0001)
      return np.maximum(0,x)+np.maximum(0,p-abs(x))**2/(4*p)
   x=low+suave(center-low,bb-bl)
   return x-suave(x-high,bb-bu)
def datosQ(Q):
  aa,bb,cc,al,bl,cl,au,bu,cu=Q
  L=np.array([(al+2*bl-aa)/(bb-bl)+90,(cl-cc)/(bb-bl)])
  H=np.array([(au-bu-aa)/(bb-bu)+90,(cu-cc)/(bb-bu)])
  ZL=np.array([aa+bb*(L[0]-90),cc+bb*L[1]])
  ZH=np.array([aa+bb*(H[0]-90),cc+bb*H[1]])
  return np.stack([L,H,ZL,ZH,H-L,ZH-ZL])
def ajuste(s,e,z,h=.17):
    init=[106.59,.69,-.082,105.31,.10,-.01,107.36,.1,-.036]
    opt=least_squares(lambda Q:estimar(s,e,Q,h)-z,init,loss='soft_l1',f_scale=.025,
     bounds=([106.3,.57,-.16,104.9,-.08,-.14,107.1,-.04,-.15],[106.9,.85,.0,105.7,.32,.14,107.66,.25,.07]))
    p=opt.x;r=opt.fun
    return p,datosQ(p),np.array([np.median(abs(r)),np.mean(r*r)**.5,np.quantile(abs(r),.95)])
def resumen(v,h=.25):
    p,geometria,_=ajuste(v.s,v.e,v.z,h)
    t=distancia(v.s,v.e)
    condicion=(abs(p[4]+.08)<1.e-5 or abs(p[4]-.32)<1.e-5 or abs(p[7]+.04)<1.e-5 or abs(p[7]-.25)<1.e-5)
    y=dict(n=len(t),clases=grupos(v.c),pasadas=grupos(v.w.vuelo[v.i]),
       anclas=[cta(t<88.20),cta((t>=88.20)&(t<=91.12)),cta(t>91.12)],coeficientes=red(p,8),
       limite_de_pendiente_activo=condicion,
       cambios=red(geometria),error=errores(estimar(v.s,v.e,p,h)-v.z))
    return y
def retirar(v,h=.25):
    salida={}
    for nom,bloque in [('longitudinal',np.floor((distancia(v.s,v.e)-87.)/.5)),('transversal',np.floor((v.e+1.85)/.50))]:
        filas=[];d=[];y=[];dependencia=0
        for b in np.unique(bloque):
            i=bloque!=b
            p,borde,_=ajuste(v.s[i],v.e[i],v.z[i],h)
            dif=estimar(v.s[~i],v.e[~i],p,h)-v.z[~i]
            d.extend(dif);y.append(borde[:,0]);dependencia+=int(abs(p[4]+.08)<1.e-5 or abs(p[4]-.32)<1.e-5)
            filas.append(dict(banda=int(b),cambios=red(borde[:,0]),error=errores(dif)))
        salida[nom]=dict(ensayos=len(filas),limite_inferior_o_superior_de_aproximacion=dependencia,
            minimo=red(np.min(y,axis=0)),maximo=red(np.max(y,axis=0)),total=errores(np.array(d)),pruebas=filas)
    return salida
def analizar(v):
    mask=(v.s-.10*v.e>=88.35)&(v.s-.10*v.e<=90.99)
    return restringir(v,mask)
def restringir(v,mask):
    i=np.zeros_like(v.sel);i[v.i[mask]]=True
    return Med(v.w,i)
def onda(v,delta,lam):
    a=2*np.pi*(v.s-90.-lam*v.e)/delta
    F=np.c_[np.sin(a),np.cos(a)]
    A=np.c_[v.d,F]
    c=np.linalg.lstsq(A,v.z,rcond=None)[0]
    r=factorizar(v.z,v.d)
    err=v.z-A@c
    return dict(periodo=round(float(delta),6),orientacion=round(float(lam),6),r2_sobre_plano=round(float(1.-err@err/(r@r)),6),
       amplitud_m=round(float(np.linalg.norm(c[-2:])),6),residuo=errores(err))
def libre(v):
    # Periodograma de mínimos cuadrados sobre las muestras irregulares.
    # El máximo no constituye un test de detección. Contrastar el efecto de quitar una línea.
    g=np.linspace(.21,.43,67);h=np.linspace(-.10,.30,51)
    D,X=np.meshgrid(g,h,indexing='ij')
    a=v.d;Q=np.linalg.qr(a,mode='reduced')[0];U=np.eye(len(v.s))-Q@Q.T
    z=v.z@U;z=z/np.linalg.norm(z)
    rad=2*np.pi*(v.s-90-X.reshape(-1,1)*v.e)/D.reshape(-1,1)
    bases=np.stack([np.sin(rad),np.cos(rad)],axis=-1)
    normal=np.linalg.qr(U@bases,mode='reduced')[0]
    fuerza=np.sum((z@normal)**2,axis=1)
    def perdida(x):return -onda_simple(v,*x)
    r=[]
    for j in np.argsort(-fuerza)[:5]:
        q=minimize(perdida,[D.ravel()[j],X.ravel()[j]],bounds=[(.21,.43),(-.10,.30)],method='L-BFGS-B')
        r.append(q)
    return onda(v,*min(r,key=lambda t:t.fun).x)
def onda_simple(v,delta,lam):
    a=2*np.pi*(v.s-90.-lam*v.e)/delta
    f=np.c_[v.d,np.sin(a),np.cos(a)]
    x=factorizar(v.z,v.d);y=factorizar(v.z,f)
    return 1.-y@y/(x@x)
def frecuencia(v,variantes,analiza_barridos=False):
    a=v.d;z=v.z
    soporte=np.linalg.lstsq(a,z,rcond=None)[0]
    r=z-v.d@soporte
    ajuste=libre(v)
    y=dict(n=len(z),clases=grupos(v.c),plano=red(soporte),residuo=errores(r),mejor_libre=ajuste,
           propuestas={nombre:onda(v,p['huella'],p['k'])for nombre,p in variantes.items()})
    if analiza_barridos:
        ang=v.w.angle[v.i];e=v.w.gps[v.i]
        orden=np.argsort(e)
        avance=np.diff(np.c_[v.s,v.e][orden],axis=0)
        entre=(np.diff(e[orden])<.000002)
        k=-soporte[2]/soporte[1]
        mismo=avance[entre]
        y['barrido']=dict(pares=len(mismo),en_S=cuant(abs(mismo[:,0])),en_E=cuant(abs(mismo[:,1])),
            distancia_entre_muestras_en_el_eje_corregido=cuant(abs(mismo[:,0]-k*mismo[:,1])),inclinacion=k)
        y['por_angulo']={}
        for i,k0 in [('menor_14',ang<14),('mayor_14',ang>=14)]:
            v1=restringir(v,k0)
            y['por_angulo'][i]=dict(n=len(v1.s),mejor_libre=libre(v1),
                mejor_conjunto=onda(v1,ajuste['periodo'],ajuste['orientacion']))
    return y
def nacimientos(p,n):
    l,u,zl,zu,x,z=datosQ(p)[:,0]
    d=x/n;r=z/n
    # Los n cantos se centran en n celdas iguales, con medio intervalo en cada extremo.
    # Cada canto se representa horizontalmente. La oblicuidad se obtiene del plano observado.
    k=-p[2]/p[1]
    return dict(n=n,huella=round(d,8),contrahuella=round(r,8),k=round(k,8),sesgo_transversal=0.,
        s_superior=round(u-d*.5,8),z_superior=round(zu,8),s_inferior=round(l+d*.5,8),z_inferior=round(zl,8),
        cota_frentes_de_arriba_abajo=red(np.c_[u-d*(np.arange(n)+.5),zu-r*np.arange(n)],8))
def prueba(v,p,variantes):
    t=distancia(v.s,v.e)
    sel=(t>=88.25)&(t<=91.10)
    r=estimar(v.s,v.e,p)
    tot=dict(n=cta(sel),continuo=errores((r-v.z)[sel]))
    for key,q in variantes.items():
        d=q['huella'];f=q['contrahuella']
        x=(v.s-q['k']*v.e)[:,None]-np.array(q['cota_frentes_de_arriba_abajo'])[:,0]
        trial={}
        for radio in [0.,.04,.08,.12,.16,.20]:
            if radio==0.:a=x>=0.
            else:
                from scipy.special import ndtr
                a=ndtr(x/radio)
            z=q['z_inferior']+f*a.sum(axis=1)
            trial[round(radio*100)]=errores((z-v.z)[sel])
        tot[key]=trial
    return tot
def calcular():
    w=Vuelo(25);a=medir(w);b=medir(Vuelo(18));b1=medir(b.w,adicional=True)
    ref=resumen(a);p=np.array(ref['coeficientes'])
    variantes={str(n):nacimientos(p,n)for n in (9,10,11)}
    r=entorno()
    r.update(
        estado='Estudio independiente de hipótesis de modulación. Sin cambios en la rasante, sin inventario certificado de peldaños.',
        filtro='87 ≤ S − 0,12 E ≤ 93,5 m. −1,85 ≤ E ≤ 2,16 m. Sin edificación ni huella previa de pretil más 25 cm. Suelo de clase 2. La opción de contraste añade clases 1, 3 y 4 y exige último retorno a menos de 42 cm de la malla de referencia, antes de registrar cota.',
        lectura='Coeficientes de los planos central, inferior y superior referidos a S 90, 88 y 91 m, con término constante, pendiente longitudinal y pendiente transversal. Empalmes parabólicos de radio 25 cm. Ajuste robusto soft_l1 con escala 25 mm.',
        columnas_cambios='Constante y pendiente respecto a E de S pie, S cabeza, Z pie, Z cabeza, recorrido horizontal y desnivel.',
        anclas='Muestras por debajo de S−0,12 E=88,20, entre 88,20 y 91,12 y por encima de 91,12.',
        ajuste_2025=ref,por_bandas=retirar(a),contraste_2018=dict(suelo=resumen(b),ampliada=resumen(b1)),
        alternativas={'estrecha':resumen(medir(w,-1.35,1.35)),'ultimos':resumen(medir(w,adicional=True)),
           'aproximacion_corta':resumen(medir(w,l=87.45)),'sin_radio':resumen(a,0.),'radio_35':resumen(a,.35),
           'progresiva_sin_giro':resumen(medir(w,lam=0.)),'dirección_CP':resumen(medir(w,lam=PARC['recta_s_en_funcion_e'][1]))},
        central_2018_frente_a_2025=errores(analizar(b1).z-estimar(analizar(b1).s,analizar(b1).e,p)),
        modulos=variantes,
        ondas=dict(metodo='Líneas sinusoidales sobre un plano, periodo de 21 a 43 cm y oblicuidad de −0,10 a 0,30. Banda 88,35 ≤ S − 0,10 E ≤ 90,99. La fase y amplitud son libres. La mejor frecuencia es exploratoria. Un barrido oblicuo por sí solo puede generar una repetición aparente.',
          suelo_2025=frecuencia(analizar(a),variantes,True),ampliada_2018=frecuencia(analizar(b1),variantes)),
        error_de_forma_2025=prueba(a,p,variantes),
        criterio_de_forma='Comparar con los puntos de suelo entre 88,25 y 91,10 m. Contrahuellas verticales en cero y suavizado gaussiano de 4 a 20 cm. Los radios comprueban sensibilidad al desenfoque. No se conoce la respuesta física exacta del sensor en cada pulso.')
    escribir('Perfil_recta.json',r)
    print('Apoyos',ref['n'],ref['anclas'],'Cambios',ref['cambios'])
    print('Omitiendo bandas',[(k,v['total'])for k,v in r['por_bandas'].items()])
    print('Paso de barrido',r['ondas']['suelo_2025']['barrido'])
if __name__=='__main__':calcular()
