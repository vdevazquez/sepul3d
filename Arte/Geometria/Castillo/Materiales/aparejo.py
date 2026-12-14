"""Dirección y continuidad de las variaciones locales en muros y torreones.

Se conservan cifras agregadas sobre las dos fotos y las proyecciones de
Blender. No se crea ni se exporta una imagen a partir de las fotografías.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gauss, label
import json,sys,hashlib,os
sys.dont_write_bytecode=True
from observacion import D,leer,sha,n,guardar

def continuo(m):
    # Longitud máxima y porcentajes del área oscura en componentes conexas.
    lab,num=label(m,structure=np.ones((3,3),dtype=int))
    cuentas=np.bincount(lab.ravel())[1:]
    return np.max(cuentas,initial=0)/max(1,np.sum(cuentas))

def claro_cerrado(m):
    # Las áreas claras conectadas con el borde quedan sin clasificar.
    lab,num=label(m)
    borde=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1],0])
    encerrados=~np.isin(lab,borde)
    return np.sum(encerrados)/max(1,np.count_nonzero(m))

def tramos(m):
    q=np.pad(m,((0,0),(1,1)),mode='constant',constant_values=False)
    dx=np.diff(q.ravel().astype(int))
    anchuras=np.where(dx==-1)[0]-np.where(dx==1)[0]
    return np.percentile(anchuras,[50,90])if len(anchuras)else np.zeros(2)

def estructura(rgb,escala):
    p=float(np.mean(escala))
    y=rgb[:,:,:3]@np.array([.2126,.7152,.0722])
    senal=gauss(y,p*.007)
    fondo=gauss(senal,p*.129)
    z=(senal-fondo)/np.maximum(fondo,32.)
    # Tensor de estructura de las variaciones a escala de 16 mm.
    gy,gx=np.gradient(gauss(z,p*.016))
    d=.05*p
    tx=gauss(gx*gx,d);ty=gauss(gy*gy,d);xy=gauss(gx*gy,d)
    a=np.rad2deg(np.arctan2(-2*xy,ty-tx))*.5
    peso=np.hypot(2*xy,ty-tx)
    horizontal=np.sum(peso[np.abs(a)<22.5])/np.sum(peso)
    vertical=np.sum(peso[np.abs(a)>67.5])/np.sum(peso)
    sombra=z<-.4
    return dict(muestras=int(sombra.size),luma=n(np.median(senal)),
        fraccion_bajo_60=n(sombra.mean()),fraccion_bajo_38=n((z<-.62).mean()),
        fraccion_sobre_141=n((z>.41).mean()),fraccion_horizontal=n(horizontal),
        fraccion_vertical=n(vertical),energia_y_x=n(np.sum(ty)/np.sum(tx)),
        longitudes_oscuras_x_m=n(tramos(sombra)/p),longitudes_oscuras_y_m=n(tramos(sombra.T)/p),
        por_umbral={str(k):dict(oscuro=n((z<k/100.-1).mean()),claro_encerrado=n(claro_cerrado(z>=k/100.-1)),
            oscuro_conexo=n(continuo(z<k/100.-1)))for k in (60,70,80)})

def resumen(muestras):
    t={}
    for campo in muestras[0]:
        valores=[v[campo]for v in muestras]
        t[campo]=resumen(valores)if isinstance(valores[0],dict)else n(np.median(valores,axis=0))
    return t

def leer_foto(original,reg):
    assert sha(original)==reg['sha256']
    with Image.open(original)as im:array=np.asarray(im)
    partes={}
    for k in ('torreon_central','torreon_derecho'):
        recortes=[]
        for caja in reg['paños'][k]['muestras']:
            x,y,X,Y=caja['rectangulo_px']
            recortes.append(estructura(array[y:Y,x:X],caja['px_por_m']))
        partes[k]=recortes
    return partes

def leer_ciclo(carpeta,grupo,caja,reg):
    archivo=carpeta/(grupo+'.png')
    with Image.open(archivo)as im:array=np.asarray(im)
    izq,arr,der,aba=caja
    assert array.shape[:2]==(aba-arr,der-izq)
    muestras=[]
    for item in reg:
        x,y,X,Y=item['rectangulo_px']
        muestras.append(estructura(array[y-arr:Y-arr,x-izq:X-izq],item['px_por_m']))
    return muestras

def medir(rutas):
    obs=leer(D/'Observacion.json')['fotos']
    tomas=leer(D/'Perspectiva/Optica.json')['tomas']
    salida={'sha256':{k:sha(D/k)for k in ['aparejo.py','observacion.py','Observacion.json','Perspectiva/Optica.json']},
        'lectura':'En cada una de las seis ventanas se alisa la luma a 7 mm y se compara con el fondo local a 129 mm. Los porcentajes de sombra se refieren a una fracción de ese fondo. Se lee el tensor de estructura de los gradientes a 16 mm, agregado a 50 mm. Se atribuye a la dirección del borde y se pondera por diferencia de autovalores. Horizontal y vertical admiten ±22,5°. Las longitudes son P50 y P90 de rachas por fila y columna bajo el 60 % del fondo local.',
        'continuidad':'Se repite el cálculo con umbrales de 60, 70 y 80 %. El oscuro conexo es la mayor componente de ocho vecinos respecto del total oscuro. El claro encerrado es la fracción de área clara que no comunica con el borde por ningún camino claro entre cuatro vecinos.',
        'limites':'Se miden variaciones tonales que pueden deberse a juntas, relieve, sombras, procesado de la foto o luz. Se desconoce la posición de cada piedra. Las proporciones de conexión dependen del umbral y tamaño de recorte. Para la comparación directa se reservan las tres ventanas del Castillo. Los tres recortes frontales sirven para observar el cambio con el punto de vista. La escala es aparente sobre una superficie cilíndrica.',
        'series':{},'medianas':{}}
    for clave,ruta in zip(('regidor','castillo'),map(Path,rutas),strict=True):
        salida['series'][clave]=leer_foto(ruta,obs[clave])
    for etapa in ('Octubre','Febrero'):
        for modo in ('A','B'):
            nombre=etapa+'_'+modo
            tmp=salida['series'][nombre]={}
            for grupo in ('torreon_central','torreon_derecho'):
                archivo=grupo+'_'+nombre
                t=tomas[archivo]
                assert t['sha256']==sha(D/'Perspectiva'/(archivo+'.png'))
                tmp[grupo]=leer_ciclo(D/'Perspectiva',archivo,t['caja_px'],obs['castillo']['paños'][grupo]['muestras'])
    for k,t in salida['series'].items():
        m=resumen(t['torreon_central']+t['torreon_derecho'])
        salida['medianas'][k]=m
        print(k,m['luma'],m['fraccion_bajo_60'],m['fraccion_horizontal'],m['fraccion_vertical'],
            m['energia_y_x'],m['por_umbral']['70']['claro_encerrado'],m['por_umbral']['70']['oscuro_conexo'])
    guardar(D/'Perspectiva/Aparejo.json',salida)
if __name__=='__main__':medir(sys.argv[1:])
