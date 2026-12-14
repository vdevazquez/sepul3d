"""Hoja seca de J01. Misma semilla y tabla de ruido que jardin.js.

Conservamos las filas de DataTexture en el mismo orden numérico que V y
enviamos la textura sin inversión vertical. El jardín carece de colisión.
"""
from pathlib import Path
from math import sin,cos,floor,pi
from array import array
import json
import sys
from adoquin import normales,comprobar
from png8 import guardar,sha,leer

base=Path(__file__).resolve().parent
origen=base.parents[1]/'Arte/Precision/Paso591'
def generar():
    n=256
    semilla=49359
    def azar():
        nonlocal semilla
        semilla=semilla*16807%2147483647
        return semilla/2147483647.
    def canal(v):
        return max(0,min(255,round(v)))
    tabla=[(w,array('f',(azar()-.5 for _ in range(w*w)))) for w in (3,8,18,63,128)]
    def ruido(u,v,j):
        w,x=tabla[j]
        a,b=floor(u*w),floor(v*w)
        aa,bb=(a+1)%w,(b+1)%w
        u,v=u*w-a,v*w-b
        u,v=u*u*(3.-2.*u),v*v*(3.-2.*v)
        return (1.-v)*(x[b*w+a]*(1.-u)+x[b*w+aa]*u)+v*(x[bb*w+a]*(1.-u)+x[bb*w+aa]*u)
    rgb=bytearray(3*n*n)
    h=bytearray(n*n)
    for j in range(n):
        for i in range(n):
            k=j*n+i
            x,y=i/n,j/n
            b=ruido(x,y,0)*.5+ruido(x,y,1)*.75+ruido(x,y,2)*.48
            g=ruido(x,y,3)*1.1+ruido(x,y,4)*.6+(azar()-.5)*.9
            t=63*g+24*b
            rgb[k*3]=canal(109+t+24*b)
            rgb[k*3+1]=canal(103+t-14*b)
            rgb[k*3+2]=canal(69+.86*t-8*b)
            h[k]=canal(115+120*g)
    for _ in range(520):
        u,v,a,l,f=azar()*n,azar()*n,azar()*pi,1.+azar()*5.,azar()-.12
        t=-l
        while t<l:
            k=(floor(v+sin(a)*t+.5)%n)*n+floor(u+cos(a)*t+.5)%n
            for i,peso in enumerate((72,47,18)):rgb[3*k+i]=canal(rgb[3*k+i]+peso*f)
            h[k]=212
            t+=.61
    normal,lo,hi=normales(h,n,n,1.86,1.86,.017,True)
    muestras,error=comprobar(normal,h,n,n,1.86,1.86,.017,True)
    registro={'origen':{f:sha((origen/f).read_bytes()) for f in ('J01.json','jardin.js')},
              'orden':'Filas consecutivas de DataTexture desde V igual a cero. Sin inversión al leer PNG en UE.',
              'periodo_m':1.86,'relieve_m':.017,'semilla':49359,'coeficiente_tinte':1.2,'rugosidad':.96,
              'color_rgb8':guardar('T_Jardin',rgb,n,3,'sRGB'),'altura_g8':sha(h),
              'normal_rgb8':guardar('T_Jardin_N',normal,n,3,'lineal'),
              'z_minima':lo,'z_maxima':hi,'muestras_xy':muestras,'error_angular_maximo_grados':error}
    carpeta=base.parents[1]/'Arte/Geometria/Jardin'
    meta=json.loads((carpeta/'Texturas.json').read_text(encoding='utf-8'))
    assert meta['fuentes']==registro['origen']
    assert (meta['altura_m'],meta['modulo_m'],meta['rugosidad_uniforme'])==(.017,1.86,.96)
    for nombre,canales,muestra in [('Color',3,rgb),('Altura',1,h)]:
        archivo=(carpeta/(nombre+'.png')).read_bytes()
        assert sha(archivo)==meta[nombre.lower()]
        pix=leer(archivo,n,canales)
        ancho=canales*n
        assert all(pix[j*ancho:(j+1)*ancho]==muestra[(n-j-1)*ancho:(n-j)*ancho] for j in range(n))
    registro['png_blender']=meta
    ruta=base/'Mantillo.json'
    if '--comprobar' in sys.argv:assert registro==json.loads(ruta.read_text(encoding='utf-8'))
    else:ruta.write_text(json.dumps(registro,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'93 OK  J01 · {n} × {n} muestras de textura sintética. {muestras} normales, error máximo {error:.4f}°. Sin colisión.')

if __name__=='__main__':generar()
