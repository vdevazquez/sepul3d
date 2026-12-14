"""Sensibilidad al ancho de regularización sobre la malla de 25 cm."""
from validar_perfil import *

def ms(v,sig):
    s,e,z,_,_=elegir(v)
    score,t,b,rm,g=mejor(buscar(s,e,z,ancho=sig))
    m=dict(tendencia_m=b[:6],incrementos_m=b[6:],centros_m=t,sigma_m=sig)
    p,d,u=plantilla_ajustada(v,2,potencia=.8,modelo=m)
    return p,d,m,u

def validar(v):
    _,_,_,aux=ms(v,.11)
    s,e,z,_,idx=elegir(v)
    xy=v[idx,:2]
    pts,fac,borde=[aux[k]for k in ('nodos','caras','perimetro')]
    W,inside=interpolador(pts.astype('f4').astype(float),fac,xy)
    si,ei=recta(pts).T
    grupos={'E042':np.floor((e-.1)/.42).astype(int).clip(0,4),
            'S050':np.floor((s-77.5)/.5).astype(int),
            'S100':np.floor((s-77.5)).astype(int),
            'eco':np.arange(len(s))}
    sigmas=[.11,.15,.18,.20]
    resultados={sig:{} for sig in sigmas}
    for nombre,gr in grupos.items():
        pred=np.zeros_like(z)
        cambios={k:np.zeros_like(z)for k in sigmas}
        for j in np.unique(gr):
            test=gr==j
            train=~test
            observaciones=np.delete(v,idx[test],0)
            base=regular(observaciones,pts)
            pred[test]=regular(observaciones,xy[test])
            assert np.max(abs((W@base-pred)[test&inside]),initial=0)<2.e-5
            peso=pesos(pts,fac,xy[train],borde,.56)[0]
            for sig in cambios:
                sol=mejor(buscar(s[train],e[train],z[train],ancho=sig))
                ajuste=matriz(si,ei,sol[1],ancho=sig)@sol[2]
                valores=base+.8*peso*(ajuste-base)
                neq=test&inside
                cambios[sig][neq]=(W@valores.astype('f4').astype(float))[neq]
                cambios[sig][test&~inside]=pred[test&~inside]
        for sig,q in cambios.items():
            resultados[sig][nombre]=medir_error(q-z)
        print(nombre,[round(float(np.sqrt(np.mean((u-z)**2))),6)for u in cambios.values()],flush=True)
    variantes=[]
    for sig in sigmas:
        p,d,m,u=ms(v,sig)
        out=dict(sigma_m=sig,modelo=m,comparaciones=d,validacion=resultados[sig])
        if sig==.18:
            nombre='Perfil_2_suave.json'
            p['vertices']=p['vertices'].round(10)
            guardar(nombre,p)
            out.update(archivo=nombre,sha256=sha(R/nombre))
        variantes.append(out)
    guardar('Suavidad.json',dict(variantes=variantes,nota='Regularización 0,11 a 0,20 m. El sigma de la función de transición no mide el ancho físico.'))

if __name__=='__main__':validar(suelo())
