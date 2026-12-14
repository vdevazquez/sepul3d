"""Ajuste auxiliar del suelo exterior, independiente de la franja de la verja."""
from pathlib import Path
import json
from optica import ROOT,np,least_squares
from portales import M,Nube,base,local,minimo
def plano(cara):
    return base(*((1,0,.281)if cara=='O'else (5,4,.515)))
def fachada(w):
    o,t,n=plano('O')
    s,e=local(w.xy,o,t,n)
    mask=(s> -5.)&(s<11.7)&(e>-.23)&(e<.6)&((s<-.05)|(s>1.93))&(w.c==2)
    x=s[mask];a=e[mask];z=w.z[mask]
    X=np.column_stack([np.ones(len(x)),x,x*x,a])
    p=minimo(X,z,.034)
    print('muros',len(x),p,np.quantile(abs(z-X@p),[.5,.95]))
    perfil=[]
    for h in np.linspace(-5,11.5,34):
        m=abs(x-h)<1.25
        if m.sum()<2: continue
        pendiente=p[1]+2*p[2]*h
        perfil.append([h,float(np.median(z[m]-pendiente*(x[m]-h)))])
    return dict(perfil=perfil,coeficientes=p.tolist(),n=len(x),error_abs=np.quantile(abs(z-X@p),[.5,.95]).tolist())
def analizar(w):
    datos={'O':fachada(w)}
    return datos
if __name__=='__main__':
    import sys
    datos=analizar(Nube(sys.argv[1]))
    if '--guardar' in sys.argv:(ROOT/'Superficies.json').write_text(json.dumps(datos,indent=2)+'\n')
