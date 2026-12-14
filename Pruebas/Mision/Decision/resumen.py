"""Reunir los controles de una película, su copia y su partida en una ficha compacta."""
import argparse,json,sys
from pathlib import Path
from statistics import median
sys.dont_write_bytecode=True
from control import guardar,limitar,sha

def lectura(ruta,firma=None):
    if firma:assert sha(ruta)==firma,ruta
    return json.loads(ruta.read_text(encoding='utf8'))

def calidad(hitos):
    def estadistica(k):
        serie=[(q[k]['ssim8'],q['hito']) for q in hitos if k in q]
        if not serie:return None
        minimo,nombre=min(serie)
        return dict(n=len(serie),minimo=round(minimo,6),minimo_en=nombre,
            mediana=round(median(x for x,_ in serie),6))
    datos=dict(imagen=estadistica('imagen'),panel=estadistica('panel'))
    if any('jpeg' in h for h in hitos):
        assert all('jpeg' in h for h in hitos)
        datos.update(imagen_sobre_jpeg=estadistica('imagen_sobre_jpeg'),
            panel_sobre_jpeg=estadistica('panel_sobre_jpeg'))
    return datos

def resumir(plan,video,copia):
    d=lectura(video.with_suffix('.json'))
    c=lectura(copia.with_suffix('.json'))
    p=lectura(plan,d['plan'])
    raiz=video.parent
    r=lectura(raiz/'Recorrido.json',d['registro'])
    assert p['apta'] and r['apta']
    assert d['html']==c['juego_sha256']==p['html']==r['html']
    assert d['sha256']==sha(video)==c['original_sha256']
    assert c['sha256']==sha(copia) and c['fuente_jpeg']==d['sha256_jpeg_concatenados']
    assert d['cuadros']==c['cuadros']==d['fin_exclusivo']-d['primero']
    assert d['fps_salida']==c['fps_salida']==p['fps_salida']==r['fps_salida']
    assert d['bytes']==video.stat().st_size and copia.stat().st_size==c['bytes']<=c['tope_bytes']
    for k in ('cuadros','cambios','entradas','tramos','fin','contadores'):
        assert p[k]==r[k],k
    flujo=r['contadores']
    assert sum(flujo['tiempos'].values())==flujo['n']==r['cuadros']*(r['Hz_simulacion']//r['fps_salida'])
    assert 0<=flujo['c']<=flujo['m'] and flujo['s']<=.09 and flujo['b']<=.12
    assert len(p['recargas'])>=2 and len(r['recargas'])>=1
    for q in p['recargas']+r['recargas']:assert q['auto_identico'] and q['estado_mision_identico']
    for k in ('atribucion','indice'):
        if c[k]:assert sha(copia.parent/c[k]['archivo'])==c[k]['sha256']
    ficha=raiz/'Continuidad.json'
    cont=lectura(ficha)
    assert cont['registro']==d['registro'] and cont['video']==d['sha256']
    original=lectura(raiz/'Hitos.json')
    comprimida=lectura(raiz/'HitosCopia.json')
    assert d['plan']==original['plan']==comprimida['plan']
    assert original['video']==d['sha256'] and comprimida['video']==c['sha256']
    for a,b in zip(original['hitos'],comprimida['hitos'],strict=True):
        assert all(a[k]==b[k] for k in ('hito','cuadro','uso','referencia'))
        assert a.get('jpeg')==b.get('jpeg')
    sincronizacion=lectura(raiz/(video.stem+'_Sincronia.json'))
    assert d['sha256']==sincronizacion['mp4']
    pruebas=sincronizacion['comprobaciones']
    audio=c['comprobacion']['sonido']
    assert audio['muestras']==sincronizacion['muestras']==d['audio']['muestras']
    assert audio['rms_estereo']==d['analisis']['sonido']['rms_estereo']
    assert not audio['silencios_68dB_30ms'] and not d['analisis']['sonido']['silencios_68dB_30ms']
    assert max(abs(p['desfase_muestras']) for p in pruebas)<=4
    assert min(p['correlacion'] for p in pruebas)>.90
    grupos=[]
    for q in d['reanudaciones']:
        assert all(q['coinciden'][-5:])
        if 'continuidad' in q:assert q['continuidad']['cuadro']==q['previos']+d['primero']
        grupos.append(dict(cuadro=q['previos'],solape=q['solape'],iguales=sum(q['coinciden']),
            huella=q.get('continuidad',{}).get('estado')))
    return dict(html=d['html'],ruta=d['ruta'],tramo=d.get('tramo'),navegador=d['navegador'],
        control=dict(plan=d['plan'],registro=d['registro'],partida=d['partida'],sha_partida=d['sha_partida'],
            ajustes=d['ajustes'],fuentes=d['controles'],captura=d['captura'],estado_final_completo=r['fin'],
            partida_completa=dict(metros_elvira=round(flujo['m'],6),metros_mula=round(flujo['a'],6),
                metros_elvira_con_carga=round(flujo['c'],6),pasos=flujo['n'],pasos_por_fase=flujo['tiempos'],
                maximo_avance_por_paso_mm=dict(elvira=round(1000*flujo['s'],6),mula=round(1000*flujo['b'],6))),
            entradas_partida=len(r['entradas']),acciones_partida=[z['evento']['accion'] for z in r['cambios']],
            recargas_control=len(p['recargas']),recargas_toma=len(r['recargas'])),
        video=dict(cuadros=d['cuadros'],fps_salida=d['fps_salida'],duracion_s=d['duracion_s'],
            pasos=d['pasos'],hz=d['Hz_simulacion'],jpeg_distintos=d['cuadros_distintos'],
            sha256_jpeg=d['sha256_jpeg_concatenados'],mp4_original=d['sha256'],bytes_original=d['bytes'],
            solapes=grupos,procedencia=d.get('extraccion')),
        entrega={k:c[k] for k in ('archivo','sha256','bytes','ancho','alto','tope_bytes','atribucion',
            'aac_identico_sha256','maximo_desvio_del_reloj_s','procedimiento','ffmpeg')},
        imagen=dict(ssim8_original=calidad(original['hitos']),ssim8_copia=calidad(comprimida['hitos']),
            comparaciones_movimiento=cont['comparaciones_en_movimiento'],
            quietas_en_movimiento=cont['quietas_en_movimiento'],
            pausas_desde_100ms=[dict(accion=x['accion'],cuadros=x['pausas_desde_100ms']) for x in cont['movimientos'] if x['pausas_desde_100ms']],
            negro=cont['negro_99pct_hasta_nivel_16'],cambios_grandes_sin_orden=cont['cambios_grandes_sin_orden'],
            centro_traslados=c['comprobacion']['imagen']['dos_segundos_centrales']),
        sonido=dict(**audio,frecuencia=sincronizacion['frecuencia'],eventos=d['audio']['eventos'],
            comprobaciones=len(pruebas),desfase_maximo_muestras=max(abs(p['desfase_muestras']) for p in pruebas),
            correlacion_minima=min(p['correlacion'] for p in pruebas),
            apoyos_y_pasos=len(sincronizacion['apoyos']),ventanas_revisadas=len(sincronizacion['intervalos_revision_4'])),
        indice=c.get('indice'),resumen_py=sha(__file__))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path)
    p.add_argument('video',type=Path)
    p.add_argument('copia',type=Path)
    p.add_argument('salida',type=Path)
    op=p.parse_args()
    limitar()
    guardar(op.salida,resumir(op.plan,op.video,op.copia))
