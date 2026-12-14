"""Resume las series de mandos, la visibilidad de Elvira y los cruces de borde con el motor web."""
from pathlib import Path
import json
def leer(n):return json.loads(Path(n).read_text(encoding="utf-8"))
def guardar(n,d):Path(n).write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
def informe(nombre,clave):
    d=leer(nombre+'.json')
    r={k:v for k,v in d.items()if k not in ('registros','puntos')}
    m=leer('Mapa.json')['modos'][nombre]
    rec=leer('Recorte.json')['modos'][nombre]
    lineas=leer('Lineas.json')[nombre]
    assert not r['errores'] and not lineas['obstrucciones']
    assert m['lecturas']==rec['lecturas']==lineas['lecturas']==r['lecturas']
    assert not rec['trayectoria']['con_corte']and all(not v['instantes']for v in rec['formatos'].values())
    r.update(mapa=m,recorte=rec,brazo=lineas)
    if clave=='Marcha':
        f=leer(nombre+'_optica.json')
        assert not f['todo']['visibles']['con_vertices_a_menos_de_52mm']
        r.update(encuadre=f['todo'])
        resumen=leer(nombre+'_estad.json')['resumen']
        r['cambios']={}
        for k,v in resumen.items():
            r['cambios'][k]={i:v[i]for i in ('n','primer_plano','avance40','avance100','radio40','radio100','giro5','inclinacion5','d','metro','r','giro','cabeza')}
    else:
        t=leer(nombre+'_cambios.json')
        r['con_cruce']=t['pasadas_con_cruce']
        assert r['con_cruce']==r['pasadas']
        for k in ('cruce','entorno_mas_menos_dos','todos'):
            r[k]={a:b for a,b in t[k].items()if a!='ejemplos'}
    return r
def reunir(modos):
    d=dict(metodo="Recorridos en el motor de Three.js con mandos temporizados. Sin navegador ni pantalla. Se registra la cámara al dibujar, con un paso fijo de 1/60 s. La entrada de teclado se genera a partir de las secuencias de mandos.mjs.",
      estadisticas="En cambios, t son los percentiles 5, 50, 95, 99 y el máximo. En el cruce se dan los percentiles 50, 90, 95, 99 y el máximo. En encuadre se dan mínimo, percentiles 5, 50, 95 y máximo.",
      campos="d y radio corresponden al brazo en metros. metro y distancia son el desplazamiento del centro óptico. giro y cabeza restan la consigna del jugador al cambio del ángulo. En movimiento, primer_plano indica que la visibilidad de Elvira baja de 0,5.",
      limites="El mapa se comprueba por coordenadas y llamadas de Canvas. Se omite la descarga de la ortofoto. Los ángulos y las cotas se comparan directamente en el motor. La prueba de encuadre mide la caja animada de la cabeza y del tocado y verifica sus vértices si se aproxima al plano cercano de 52 mm.",
      mapa=leer('Mapa.json')['programas'],testigos=leer('Mapa.json')['testigos'],
      escena=leer('Recorte.json')['sha256_escena_js'],mallas=leer('Recorte.json')['sha256_glb'])
    for k,n in modos.items():d[k]=informe(n,k)
    return d
if __name__=='__main__':
    d=reunir({n:n for n in ('Marcha','Cruce','Extremo')})
    guardar('Control.json',d)
    print([(n,d[n]['lecturas'],d[n]['errores'])for n in ('Marcha','Cruce','Extremo')])
