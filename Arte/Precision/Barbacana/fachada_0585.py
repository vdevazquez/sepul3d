"""Contraste de la punta de terreno al pie de Parte_0585. No escribe la malla."""
from contraste import D,dem,leer,sha,guardar,terreno
from pathlib import Path
import numpy as np
from shapely import Point,Polygon

def analizar():
    v=np.asarray(leer(D.parents[2]/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json')[585][1][0])
    a,b=v[-1],v[0]
    h=Polygon(v)
    i,j=198,324
    x,y=j/2-152.5,152.5-i/2
    assert (x,y)==(9.5,53.5) and h.contains(Point(x,y))
    t=(b-a)/np.linalg.norm(b-a)
    n=np.array([-t[1],t[0]])
    longitud=np.linalg.norm(b-a)
    s=np.r_[np.arange(0,longitud,.01),longitud]
    line=a+t*s[:,None]
    original=dem[i,j]
    de_referencia=83.41
    base_hash='b2fa9439aa0b335e33f2f327ffdae5ead740c66ecbbd3e997494810a67a1183b'
    estimada=round(float((dem[i-1,j]+dem[i,j+1])/2),2)
    informe=dict(sha256_suelo_actual=sha,sha256_suelo_referencia=base_hash,
        parte='Parte_0585',arista=[a.tolist(),b.tolist()],vertice=[i,j],xy_local=[x,y],
        profundidad_en_huella_m=round(h.boundary.distance(Point(x,y)),3),
        z_original_local=de_referencia,z_propuesta_local=estimada,z_actual_local=original,
        vecinos=[[x,y+.5,dem[i-1,j]],[x+.5,y,dem[i,j+1]]],perfiles=[])
    # Los tres perfiles solo difieren en un vértice, dentro de la copia en memoria.
    for dw in [0,.025,.05,.1,.2,.3,.5]:
        p=line+dw*n
        out=dict(separacion_hacia_calle_m=dw,n=len(s))
        resultados=[]
        for nombre,valor in [('referencia',de_referencia),('propuesta',estimada),('actual',original)]:
            dem[i,j]=valor
            alturas=terreno(p)
            k=np.argmax(alturas)
            resultados.append(alturas)
            out[nombre]=dict(z_max_local=round(float(alturas[k]),4),z_min_local=round(float(alturas.min()),4),
                d_max_m=round(float(s[k]),4),xy_max_local=np.round(p[k],4).tolist(),
                salto_maximo_por_cm_m=round(float(np.max(abs(np.diff(alturas)))),4))
        out['cambio_maximo_propuesto_m']=round(float(np.max(abs(resultados[0]-resultados[1]))),4)
        informe['perfiles'].append(out)
    assert dem[i,j]==original
    assert all(v['cambio_maximo_propuesto_m']==0 for v in informe['perfiles'] if v['separacion_hacia_calle_m']>=.1)
    guardar('Control_0585.json',informe)
    print(informe['perfiles'][0])
if __name__=='__main__':analizar()
