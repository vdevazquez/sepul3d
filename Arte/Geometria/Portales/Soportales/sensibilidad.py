"""Prueba de sensibilidad del vano de 0829 frente a las alturas de calle de 2025.
No escribe en la malla de terreno ni en los datos de navegación.
"""
from luces import *

def estudio():
    obj=D/'Soportales_sin_suelo_observado.json'
    obs=next(q for q in leer(obj) if q['parte']==829)
    alturas=obs['suelo_exterior_a_5m_p05_med_p95_m']
    cargar()
    geo=np.concatenate(list(trias.values()))
    info=leer(P/'Luces.json')
    radio=info['radio_m'];altura=info['alto_m'];paso=info['muestreo_m']
    k=round(radio/paso)
    xy=np.arange(-k,k+1)*paso
    disco=(xy[:,None]**2+xy[None,:]**2<=radio**2+1e-10)
    tabla=[]
    for num,i,j in huecos():
        if num!=7:continue
        l,r=pilares[i],pilares[j]
        a,t,n,L,p=traza(l,r,None)
        b=next(g for g in info['bocas'] if g['izq']==l['clave'] and g['der']==r['clave'])
        assert b['cruza_dgc']=='829'
        s=L*.5+np.arange(-np.floor(L*.5/paso),np.floor(L*.5/paso)+1)*paso
        d=np.arange(-84,91)*paso
        puntos=a+n*d[:,None,None]+t*s[None,:,None]
        referencia=suelo(puntos)
        paso_x=(d>=-.75-1e-9)&(d<=.8+1e-9)
        izq=np.max((np.array(l['pie_xy'])-a)@t)+radio
        der=np.min((np.array(r['pie_xy'])-a)@t)-radio
        for origen,cota in zip(['malla','P05','P50','P95'],[None]+alturas):
            z=referencia if cota is None else np.full_like(referencia,cota)
            techo=dinteles(a,t,n,L,s,d,z,geo)
            h=(minimum_filter(techo,footprint=disco,mode='constant',cval=-np.inf)-z)[paso_x].min(axis=0)
            libre=bandas(s,(s>=izq)&(s<=der)&(h>altura))
            ancho=max([v-u for u,v in libre]+[0.])
            centro=round(float(h[len(s)//2]),4)
            if cota is None:assert abs(centro-b['galibo_cuerpo_centro_m'])<1e-4
            assert sh.contains_xy(edificios[829],*p(.5*L,.70))
            tabla.append(dict(boca=b['boca'],hipotesis=origen,cota_centro_m=cota if cota is not None else b['cota_rejilla_centro_m'],
                       galibo_m=centro,margen_vertical_m=round(centro-altura,4),ancho_de_centros_m=round(ancho,4),cruza_parte=829,acceso=False))
    csvd('Sensibilidad.csv',tabla)
    guardar('Sensibilidad.json',dict(sha256={**programas,obj.name:sha(obj),'Luces.json':sha(P/'Luces.json')},rasante_observada=obs,
        metodo='Se mide la envolvente de un cilindro vertical de 0,275 m de radio y 1,84 m de altura entre −0,75 m y +0,80 m del eje de cada par de basas. Paso de 12,5 mm. Las cotas horizontales ensayadas son percentiles de 47 retornos de clase 2 junto al exterior. Mantienen la proyección de las dos basas aunque el suelo ensayado las cubriera. El ancho de centros es la mayor banda de centros del cilindro que cabe entre basas y bajo el vuelo.',
        conclusion='La alineación de la parte 0829 cierra ambos centros en planta. En su interior no hay retornos de suelo de clase 2. El ejercicio cuantifica el margen del techo de la maqueta ante supuestos de cota. Ni la continuidad del suelo, ni el estado actual de sus peldaños, ni el paso público se pueden deducir de esta prueba. Se conserva el contorno completo.',
        resultados=tabla))
    for fila in tabla:print(*(fila[k]for k in ['boca','hipotesis','galibo_m','ancho_de_centros_m']))
if __name__=='__main__':estudio()
