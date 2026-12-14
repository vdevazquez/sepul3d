"""Control independiente de la barra en la galería oriental. Ninguna clase de muro se usa como nivel."""
from registro import *
import registro
def control(q,n):
    v=fechas(q)['2018-09-13']
    a,b=np.array(P[396][1][0][4:6])
    centro=(a+b)/2.
    anterior=registro.A
    try:
        registro.A=centro
        c,_=suelo_robusto(v,n)
    finally:
        registro.A=anterior
    j=leer(carpeta/'Contraste.json')
    out=dict(credito=j['credito'],control=j['control'],origen_xy=red(centro),pasada='2018-09-13',
        criterio='Mismo método de ajuste local y remuestreo que en Registro.json con origen en el centro del frente oriental. Valor Z 2025 menos Z 2018 en metros.',
        directos={k:c[k]for k in ('directos_25m','directos_45m','calzada_25m','calzada_45m')},
        clases=j['reja_oriental_0396'][:5],
        cautela='En los primeros 1,60 m no hay ecos de suelo que permitan fijar el arranque de la reja. Los cinco impactos de clase 6 son de objeto sin identificar. No se ha modificado el acceso.')
    return out
if __name__=='__main__':
    r=control(leerq(sys.argv[1:]),n25())
    (carpeta/'Registro0396.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
