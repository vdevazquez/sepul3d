"""Compara el seguimiento de la mirada con y sin amortiguación en el interior del soportal."""
from pathlib import Path
import math,sys,gzip,json,hashlib
def leer(d,s):return json.loads((d/(s+'.json')).read_text(encoding='utf-8'))
def abrir(d,s):
    with gzip.open(d/(s+'.gz'))as f:return json.load(f)
def huella(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def muestra(a):
    t=a['cambios']
    z=a['encuadre']['al_menos_mitad']
    return dict(motor_sha256=a['huellas']['motor'],excesos_5_grados=t['total']['inclinacion5'],
        maxima_inclinacion_inducida_en_grados={k:t[k]['cabeza']['t'][-1]for k in ('total','normal30','normal60','normal120','suave','extremos')},
        recuento_tocado=z['cuadros'],centro_16x9=z['centro_pantalla_16x9'],centro_9x16=z['centro_pantalla_9x16'],
        caja_completa_16x9=z['caja_completa_16x9'],z_minima_visible_m=a['encuadre']['visibles']['z_minima_caja_m'][0])
def comparar(antes,despues):
    a=leer(antes,'Control');b=leer(despues,'Control')
    assert a['escena']==b['escena']and a['mallas']==b['mallas']
    sal={}
    for nombre in ('Marcha','Cruce','Extremo'):
        u=a[nombre];v=b[nombre]
        for k in ('techo','pies_rumbos_tiempo_sha256','mapa','teclas_sha256','pasadas','lecturas','errores'):assert u[k]==v[k],k
        for k in ('juego','viraje','distancia','geo','borde'):assert u['huellas'][k]==v['huellas'][k],k
        assert abrir(antes,nombre+'_lectura')==abrir(despues,nombre+'_lectura')
        pares=zip(abrir(antes,nombre),abrir(despues,nombre),strict=True)
        diferencias=[]
        for x,y in pares:
            assert x[:9]+x[10:]==y[:9]+y[10:]
            diferencias.append(abs(math.degrees(x[9]-y[9])))
        assert len(diferencias)==v['lecturas']
        diferencias.sort()
        sal[nombre]=dict(pasadas=u['pasadas'],lecturas=len(diferencias),diferencia_inclinacion_grados_p50_p95_p99_max=[round(diferencias[round(p*(len(diferencias)-1))],5)for p in (.5,.95,.99,1.)],
            mismos_pies=u['pies_rumbos_tiempo_sha256'],mismos_controles_y_brazo=huella(despues/(nombre+'_lectura.gz')))
    return dict(metodo='Se enfrentan dos ejecuciones con los mismos mandos y la misma geometría. Solo se admite que cambie el ángulo vertical de la cámara. Se exige igualdad de las trazas de posición de pie, lente, rumbo, visibilidad, longitud del brazo y tiempos, y de las mediciones del mapa. Las coordenadas de las trazas están redondeadas a siete decimales.',
        limites='La amortiguación puede retrasar la llegada al ángulo objetivo durante el cambio de sentido. Los incrementos inducidos restan del ángulo de la lente la consigna del usuario.',
        sin_amortiguacion_interior=muestra(a['Marcha']),con_amortiguacion_interior=muestra(b['Marcha']),coincidencias=sal)
if __name__=='__main__':
    d=comparar(*map(Path,sys.argv[1:3]))
    Path('Inclinacion.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print(d['con_amortiguacion_interior'])
