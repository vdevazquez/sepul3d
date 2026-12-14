"""Contraste numérico de los cambios en el firme. No genera escalones ni edita el juego.
Usa NumPy y SciPy. Para los diagnósticos de malla existentes, también Shapely.
"""
from datos_subida import *
from scipy.special import ndtr
from scipy.interpolate import CubicSpline
from collections import Counter
import os

def tendencia(s,e):
    x=s-83.
    y=e-1.15
    return np.column_stack([np.ones_like(s),x,y,x*y,x*x,y*y])

def matriz(s,e,pos,ancho=.110,giro=0.):
    d=s[:,None]-np.asarray(pos)[None,:]-giro*(e[:,None]-1.15)
    return np.column_stack([tendencia(s,e),ndtr(d/ancho)])

def buscar(s,e,z,ancho=.110,dist=.42,limite=9,giros=(0.,),paso=.05):
    """Prueba incrementos sucesivos sin imponer periodicidad, pendiente o número de cambios.
    Penaliza la posición y altura de cada uno y el ángulo cuando se permite variarlo.
    Es una búsqueda incremental. El criterio es comparativo, sin valor de probabilidad.
    """
    lo,hi=np.quantile(s,[.065,.935])
    candidatos=np.arange(np.ceil(lo/paso)*paso,hi,paso)
    tt,gg=np.meshgrid(candidatos,giros)
    t,g=tt.ravel(),gg.ravel()
    X=matriz(s,e,t,ancho,g)
    ix=[]
    out=[]
    n=len(z)
    for k in range(limite+1):
        a=X[:,list(range(6))+[6+i for i in ix]]
        b=np.linalg.lstsq(a,z,rcond=None)[0]
        r=z-a@b
        bic=n*np.log((r@r)/n)+(6+(2+int(len(giros)>1))*k)*np.log(n)
        if k and np.min(b[6:])<=0:
            bic=np.inf
        out.append((bic,t[ix],b,np.sqrt(np.mean(r**2)),g[ix]))
        if k==limite:
            break
        q=np.linalg.qr(a)[0]
        basis=X[:,6:]-q@(q.T@X[:,6:])
        gain=(r@basis)/np.maximum(np.linalg.norm(basis,axis=0),.0001)
        for t0 in ix:
            gain[abs(t-t[t0])<dist]=0.
        j=np.argmax(gain)
        if gain[j]<=1.e-6:
            break
        ix.append(j)
        ix.sort(key=lambda i:t[i])
    return out

def mejor(resultados):
    return min(resultados,key=lambda r:r[0])

def medir_error(v):
    u=np.asarray(v)
    return dict(n=len(u),rmse_m=round(np.sqrt(np.mean(u**2)),6),
        mediana_abs_m=round(np.median(abs(u)),6),p95_abs_m=round(np.quantile(abs(u),.95),6),
        max_abs_m=round(np.max(abs(u)),6))

def elegir(v,sa=77.50,sb=88.25,ea=.10,eb=2.2,simple=True):
    s,e=recta(v[:,:2]).T
    k=(s>=sa)&(s<=sb)&(e>=ea)&(e<=eb)
    if simple is not None:
        k &= (v[:,5]==1) if simple else (v[:,5]>1)
    return s[k],e[k],v[k,2],v[k,3],np.flatnonzero(k)

def spline(s,e):
    m=CubicSpline(np.linspace(77.5,88.25,13),np.eye(13),axis=0,bc_type='natural')(s)
    return np.column_stack([m,e-1.15,(s-83)*(e-1.15),(e-1.15)**2])

def validar(s,e,z,grupos):
    errores={k:np.full_like(z,np.nan) for k in ['plano_cuadratico','cambios','spline_natural_16']}
    recuento=[]
    for grupo in np.unique(grupos):
        k=grupos!=grupo
        os=buscar(s[k],e[k],z[k])
        u=mejor(os)
        recuento.append(len(u[1]))
        for nombre,sol in [('plano_cuadratico',os[0]),('cambios',u)]:
            _,t,b,_,g=sol
            errores[nombre][~k]=z[~k]-matriz(s[~k],e[~k],t,giro=g)@b
        X=spline(s,e)
        c=np.linalg.lstsq(X[k],z[k],rcond=None)[0]
        errores['spline_natural_16'][~k]=z[~k]-X[~k]@c
    assert all(np.isfinite(a).all() for a in errores.values())
    return dict(particiones=len(recuento),cambios_elegidos=sorted(Counter(recuento).items()),
                errores={k:medir_error(v)for k,v in errores.items()})

def estabilidad(s,e,z,t,n=300,frac=.80):
    rng=np.random.default_rng(42)
    modo=[]
    hallazgo=[[] for i in t]
    for i in range(n):
        ix=rng.choice(len(s),int(len(s)*frac),replace=False)
        _,p,b,_,_=mejor(buscar(s[ix],e[ix],z[ix]))
        modo.append(len(p))
        if not len(p):continue
        for j,t0 in enumerate(t):
            r=np.argmin(abs(p-t0))
            if abs(p[r]-t0)<.50:
                hallazgo[j].append([p[r],b[6+r]])
    return dict(n=n,semilla=42,retenidos_por_iteracion=int(len(s)*frac),
                numero_cambios=sorted(Counter(modo).items()),resultados=[
                dict(pk_m=round(pk,2),n=len(h),
                pk_p05_p50_p95_m=np.quantile(h,[.05,.50,.95],axis=0)[:,0].round(5),
                incremento_p05_p50_p95_m=np.quantile(h,[.05,.50,.95],axis=0)[:,1].round(6))
                for pk,h in zip(t,hallazgo)])

def diferencia(s,e,val,t):
    """Se calcula a posición fija y sin mover ni registrar de nuevo los píxeles."""
    j=np.argmin(abs(s[:,None]-t),axis=1)
    d=s-t[j]
    X=tendencia(s,e)
    residuo=val-X@np.linalg.lstsq(X,val,rcond=None)[0]
    out=[]
    for k in range(len(t)):
        m=(j==k)&(abs(d)<.16)
        lados=(j==k)&(abs(d)>.34)&(abs(d)<.68)
        out.append(dict(pk_m=round(t[k],2),en_cambio=int(m.sum()),en_flancos=int(lados.sum()),
            diferencia=round(residuo[m].mean()-residuo[lados].mean(),4) if m.any() and lados.any() else None))
    v=[i['diferencia'] for i in out if i['diferencia'] is not None]
    return dict(n=len(s),media=round(np.mean(v),4),positivos=int((np.array(v)>0).sum()),filas=out)

def optica(t):
    out=[]
    for año,xy,val in claridad():
        s,e=recta(xy).T
        k=(s>=77.5)&(s<=88.25)&(e>=.10)&(e<=2.20)
        out.append(dict(año=año,**diferencia(s[k],e[k],val[k],t)))
    return out

def sensibilidad(v):
    out=[]
    for sa,sb,ea,eb in [(77.5,88.25,.1,2.2),(77.5,88.25,.1,1.15),
            (77.5,88.25,1.15,2.2),(77.5,88.25,-.2,2.55),(76,88.3,0.,2.2),(75,88.3,0.,2.2)]:
        s,e,z,_,_=elegir(v,sa,sb,ea,eb)
        for ancho in [.045,.075,.11,.15,.20]:
            for radio in ([.3,.42,.6] if ancho==.11 else [.42]):
                score,t,b,rmse,g=mejor(buscar(s,e,z,ancho=ancho,dist=radio))
                out.append(dict(ventana_m=[sa,sb,ea,eb],n=len(s),sigma_m=ancho,separacion_m=radio,
                     centros_m=t.round(2),incrementos_m=b[6:].round(4),rmse_m=round(rmse,6)))
    return out

def comparar_nativo(xy,z):
    # Reutiliza el evaluador de triángulos de las pruebas anteriores, sin escribir en ellas.
    sys.path.insert(0,str(P))
    import pie0530
    base=pie0530.antigua(xy)
    ajuste=base.copy()
    parches=[]
    tocados=np.zeros(len(z),bool)
    for nombre in ['Pie0530B','Desembarco','PiePretil']:
        u=pie0530.nueva(xy,leer(P/(nombre+'.json')))
        k=abs(u-base)>1.e-8
        assert not np.any(k&tocados)
        tocados|=k
        ajuste[k]=u[k]
        parches.append([nombre,int(k.sum())])
    return dict(parches_que_afectan=parches,error_malla_2025=medir_error(ajuste-z))

def resolver():
    v=suelo()
    s,e,z,it,idx=elegir(v)
    os=buscar(s,e,z)
    _,t,b,rmse,g=mejor(os)
    resumen=dict(
        aviso='Estudio exploratorio. Los centros indican dónde comprobar resaltes. El ancho sigma regulariza la regresión y no mide la pieza.',
        eje='292662915 en ascenso desde el Teatro. E positivo a la izquierda hacia el SO en este tramo.',
        intervalo_se_m=[77.50,88.25,.10,2.20],n=len(z),indices_cero_en_Suelo=idx,pasadas=np.unique(v[idx,6]),
        score='n ln(SSE/n) + (6+2k) ln(n). Búsqueda secuencial con ganancia inicial positiva y separación mínima de 0,42 m.',
        comparacion=[dict(k=len(p),pk_m=p.round(3),rmse_m=round(std,7),BIC=round(bic,3) if np.isfinite(bic) else None)
                        for bic,p,_,std,_ in os],
        modelo=dict(centros_m=t.round(3),incrementos_m=b[6:].round(7),sigma_m=.11,
                    tendencia_m=b[:6].round(10),variables=['1','S−83','E−1,15','(S−83)(E−1,15)','(S−83)²','(E−1,15)²'],
                    referencias_locales_E115=mundo(t,1.15).round(5)),
        geometria_existente=comparar_nativo(v[idx,:2],z),
        validacion={
            'longitudinal_grupos_de_5':validar(s,e,z,np.floor((s-77.5)/.5).astype(int)%5),
            'laterales_042':validar(s,e,z,np.floor((e-.1)/.42).astype(int).clip(0,4)),
            'longitudinal_100':validar(s,e,z,np.floor((s-77.5)/1.0).astype(int)),
            'longitudinal_050':validar(s,e,z,np.floor((s-77.5)/.5).astype(int))},
        submuestreo=estabilidad(s,e,z,t),
        sensibilidad=sensibilidad(v),
        contraste_luminosidad=optica(t),contraste_intensidad_misma_pasada=diferencia(s,e,it,t))
    ss,ee,zz,_,ix=elegir(v,simple=False)
    if len(ix):
        resumen['multiples_fuera_del_ajuste']=dict(indices=ix,n=len(ix),
            cambios=medir_error(zz-matriz(ss,ee,t)@b),
            tendencia=medir_error(zz-tendencia(ss,ee)@os[0][2]))
    guardar('Tramo_alto.json',resumen)
    print('Estaciones',t.round(2),'incrementos aproximados',b[6:].round(3))
    print('N y RMSE',len(s),os[0][3],rmse)
    print('Estabilidad',resumen['submuestreo']['numero_cambios'])
    print('Contrastes de ortofoto',[(u['año'],u['positivos'],u['media'])for u in resumen['contraste_luminosidad']])
    print('Múltiples',resumen.get('multiples_fuera_del_ajuste'))
    for k,v in resumen['validacion'].items():
        print(k,{col:err['rmse_m']for col,err in v['errores'].items()})

if __name__=='__main__':
    resolver()
