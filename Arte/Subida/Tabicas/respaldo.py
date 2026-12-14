"""Acota las caras interiores a partir de parejas. No se continúa un canto al otro lado
de una zona sin luz en la nube. Los umbrales definen un recorte de ensayo."""
from modelo import *
from segundo import pares
def intervalos(d,acepta):
    pos=np.flatnonzero(acepta)
    return [[round(float(d[a[0]]),5),round(float(d[a[-1]]),5)]for a in np.split(pos,np.flatnonzero(np.diff(pos)>1)+1)if len(a)]
def metros(l):return round(float(sum(b-a for a,b in l)),4)
def respaldo(m,g,alto=False,limite=.65,radio=.66,min_h=.055,radio_vale=.62,conteo=1,retira=.22):
    # 2 cm para decidir el contorno de la prueba. No equivale a resolución de campo.
    d=np.arange(-1.30,1.301,.02)
    h=m.desnivel(g.s,g.e)
    w=g.z-m.fondo(g.s,g.e)
    s,e=m.ubicacion(d)
    res=[]
    for k in range(m.k):
        b=h[:,k]
        sustento=[];control=[]
        for j,lado in enumerate(d):
            sep=np.abs(g.d-lado)
            pre=(b>=-limite)&(b<=-.06)&(sep<=radio)
            post=(b<=limite)&(b>=.06)&(sep<=radio)
            ch=[]
            if (pre.sum()>=conteo)and(post.sum()>=conteo):
                dif=np.median(w[post])-np.median(w[pre])
                minimo_a=np.min(np.hypot(sep[pre],b[pre]))
                minimo_b=np.min(np.hypot(sep[post],b[post]))
                cercana=max(minimo_a,minimo_b)
                if dif<min_h:ch.append('desnivel')
                if abs(dif-m.altura[k])>.085:ch.append('dispersión')
                if cercana>radio_vale:ch.append('distancia')
                control.append([round(float(dif),4),round(float(cercana),4),int(pre.sum()),int(post.sum())])
            else:
                ch=['faltan parejas'];control.append(None)
            if e[j,k]<.16 or e[j,k]>2.13:ch.append('fuera de la malla')
            sustento.append(ch)
        ok=np.array([not c for c in sustento])
        zonas=intervalos(d,ok);acepta=[u for u in zonas if u[1]-u[0]>=retira-1.e-8]
        sel=[q for q,b in zip(control,ok)if b]
        r=dict(n=k+1,estacion=round(m.centros[k],5),altura=round(float(m.altura[k]),6),intervalos_d=zonas,ensayo=acepta,
            longitud_ensayo=metros(acepta),muestras_favorables=int(ok.sum()),
            cambios_locales=cuant(np.array([s[0]for s in sel]))if sel else [],
            distancia_pareja_max_m=round(float(max(s[1]for s in sel)),5)if sel else None,
            apoyos_c2=[int(((b<-.06)&(b>=-limite)).sum()),int(((b>.06)&(b<=limite)).sum())])
        if alto:r.update(muestreo_d=red(d,2),motivos=sustento,controles=control)
        res.append(r)
    return res
def contraste_franja(z,m,lo,hi,dif=.82):
    v=consulta(z,ancho=(lo,hi),l=77.45,r=87.68)
    if len(v.s)<12:return dict(n=len(v.s))
    h=m.desnivel(v.s,v.e)
    j=np.argmin(abs(h),axis=1);x=h[np.arange(len(h)),j]
    sel=abs(x)<=dif
    if sum(sel)<12:return dict(n=int(sum(sel)))
    # Cada zona recibe su propia cota cero y una pendiente longitudinal común.
    # El residuo lateral se estima en la franja, con alturas sin restricciones de signo.
    B=np.column_stack([np.eye(m.k)[j],x,v.d])[sel]
    z0=v.z[sel]
    B=B[:,np.linalg.norm(B,axis=0)>1.e-7]
    def resid(v):return v-B@np.linalg.lstsq(B,v,rcond=None)[0]
    r=resid(z0)
    d=np.linspace(-.28,.28,29)
    C=resid(ndtr((x[sel,None]-d)/m.sigma))
    d2=np.sum(C*C,axis=0)
    if np.min(d2)<.02:return dict(n=len(z0),alerta='insuficiente variación')
    amp=(r@C)/d2
    rms=np.mean((r[:,None]-amp*C)**2,axis=0)**.5
    i=int(np.argmin(rms));k=len(d)//2
    lectura=[]
    for omit in range(m.k):
        u=j[sel]!=omit
        if np.sum(u)<10:continue
        G=B[u]
        def proyectar(v):return v-G@np.linalg.lstsq(G,v,rcond=None)[0]
        a,b=proyectar(z0[u]),proyectar(C[u,k])
        if b@b>.015:lectura.append((a@b)/(b@b))
    return dict(n=len(z0),rms_plano=round(np.mean(r*r)**.5,5),altura_fija=round(amp[k],5),
        rms_fija=round(rms[k],5),centro_libre=round(d[i],4),altura_libre=round(amp[i],5),rms_libre=round(rms[i],5),
        retiro_posicion=red(lectura,5))
def remuestrear(g,opt,repetir=240):
    rng=np.random.default_rng(292662915)
    series=[]
    for _ in range(repetir):
        j=rng.choice(len(g.s),size=round(len(g.s)*.8),replace=False)
        m=g.fit(Estimacion(**opt),j)
        z=np.r_[m.centros,m.altura,m.salto(np.array([-.8,.8])).ravel()]
        series.append(z)
    a=np.array(series)
    return dict(n=len(a),fraccion=.8,semilla=292662915,por_cambio=[dict(centros=cuant(a[:,k]),
        alturas=cuant(a[:,k+5]),centros_d_derecha=cuant(a[:,k+10]),centros_d_izquierda=cuant(a[:,k+15]),
        repeticiones_positivas=int(sum(a[:,k+5]>0.)))for k in range(5)])
def calcular():
    v=nuevo()
    t=consulta(v);g=consulta(v,1.18)
    opts=json.loads(os.getenv('CONFIG','{}'))
    m=t.fit(Estimacion(**opts));assert m.curva
    print(m.ficha())
    grupos={}
    casos={'base':{},'estricto':dict(limite=.55,radio=.52,radio_vale=.58),'amplio':dict(limite=.75,radio=.73,radio_vale=.77),
           'dos_por_lado':dict(conteo=2),'cambio_minimo_7cm':dict(min_h=.07)}
    for nombre,op in casos.items():
        r=respaldo(m,g,alto=nombre=='base',**op)
        grupos[nombre]=dict(opciones=op,casos=r,longitud_total=metros([u for c in r for u in c['ensayo']]))
        print(nombre,'ensayos',[(c['n'],c['ensayo'])for c in r])
    grupos['mismos_112']=dict(casos=respaldo(m,t))
    print('mismos',[(c['n'],c['ensayo'])for c in grupos['mismos_112']['casos']])
    franjas=[]
    for x in np.arange(-2.,2.001,.25):
        w=contraste_franja(v,m,x-.34,x+.34)
        franjas.append(dict(d=round(float(x),3),ancho=.68,**w))
        print('d %+.2f'%x,w)
    st=remuestrear(t,opts)
    print('alturas por cambio',[(a['centros'],a['alturas'])for a in st['por_cambio']])
    r=dict(estimacion=m.ficha(),indice_estimacion=t.i,indice_control=g.i,
        criterio='Soporte numérico de la prueba. Estación y variación de altura de 112 retornos simples de clase 2. Control en |d| ≤ 1,18 m. Se exige una observación entre 0,06 y 0,65 m por debajo y otra por encima, a menos de 0,66 m en transversal, ambas en un radio de 0,62 m, altura local por medianas de al menos 55 mm y a menos de 85 mm de la ajustada. Los fragmentos menores de 22 cm se excluyen. Se limita E entre 0,16 y 2,13 m para no alterar el eje guiado ni los empalmes.',
        marco='S es progresiva sobre el último segmento OSM. T es la estación de la normal al perfil de la canaleta, d la distancia a su mínimo. A partir del final de la canaleta se emplea su tangente como referencia de coordenadas, sin prolongación visual.',
        final_canal_m=round(float(FINAL),6),variantes=grupos,franjas=franjas,remuestreo=st)
    salvar('Respaldo.json',r)
if __name__=='__main__':calcular()
