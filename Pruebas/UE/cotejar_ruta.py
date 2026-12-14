"""Coteja un CSV y su ficha de -Medir con el trazado calculado sin motor.
Solo lee los dos registros de la partida. No abre Unreal ni crea datos de juego.
"""
import argparse
import bisect
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
sys.dont_write_bytecode = True
from banco import analizar

RUTAS = ('trigo', 'subida', 'porte', 'retorno', 'ida', 'vuelta')
CONTROL = Path(__file__).with_name('Control.csv')
COMUN = 'este_m,norte_m,cota_pies_m,camara_este_m,camara_norte_m,camara_cota_m,brazo_cm'
CAB_UE = 'i,ms,' + COMUN + ',objetivo_cm,fov_horizontal_grados'
CAB_ACTUAL = CAB_UE + ',altura_ojo_m,ojo_mula_xy_m,ojo_mula_z_m'
CAB_CTL = 'ruta,s,' + COMUN + ',pk_m'


def leer(texto, encabezado):
    filas = csv.reader(io.StringIO(texto))
    if next(filas, []) != encabezado.split(','):
        raise ValueError('Columnas diferentes de las esperadas')
    for num, fila in enumerate(filas, 2):
        valores = tuple(map(float, fila))
        if len(valores) != encabezado.count(',') + 1 or not all(map(math.isfinite, valores)):
            raise ValueError(f'Fila {num} incompleta o con valores no finitos')
        yield valores


def referencias():
    datos = CONTROL.read_bytes()
    huella = hashlib.sha256(datos.replace(b'\r\n', b'\n')).hexdigest()
    if huella + '  Pruebas/UE/Control.csv' not in CONTROL.with_name('Vision.txt').read_text(encoding='utf-8'):
        raise ValueError('La referencia y Vision.txt pertenecen a distintas pruebas. Repite medir.sh')
    series = {ruta: [] for ruta in RUTAS}
    for i, *fila in leer(datos.decode('utf-8-sig'), CAB_CTL):
        if i not in range(len(RUTAS)):
            raise ValueError('Ruta desconocida en la referencia')
        camino = series[RUTAS[int(i)]]
        previo = camino[-1][0] if camino else 0
        if not 0 < fila[0] - previo <= .1001:
            raise ValueError('Faltan muestras en el recorrido de control')
        camino.append(fila)
    if any(not serie or serie[-1][0] < (15 if ruta in ('ida','vuelta') else 90) for ruta,serie in series.items()):
        raise ValueError('Falta parte de alguna de las seis referencias')
    return series


def proyectar(control, tiempos, punto, t, dt):
    """Solo mira hacia delante, cerca del último PK recorrido.
    Al bajar se comparten coordenadas con el ascenso. Una búsqueda global
    confundiría ambas pasadas y adelantaría el cierre de la prueba.
    """
    principio = max(0, min(len(control)-2, bisect.bisect_right(tiempos, t)-1))
    fin = min(len(control)-1, bisect.bisect_right(tiempos, t + max(1., dt*2.5)))
    mejor = None
    for j in range(principio, fin):
        a, b = control[j], control[j+1]
        duracion, dx, dy = b[0]-a[0], b[1]-a[1], b[2]-a[2]
        x, y = punto[0]-a[1], punto[1]-a[2]
        d2 = dx*dx + dy*dy
        f = (dx*x+dy*y)/d2 if d2 > 1e-10 else (t+dt-a[0])/duracion
        f = min(1., max(0., f, (t-a[0])/duracion))
        # La distancia decide. El tiempo desempata en las pausas de giro.
        peso = (dx*f-x)**2 + (dy*f-y)**2 + .0001 * (a[0]+duracion*f-t-dt)**2
        if mejor is None or peso < mejor[0]:
            mejor = (peso, j, f)
    _, j, f = mejor
    return tuple(a+f*(b-a) for a, b in zip(control[j], control[j+1]))


def estadistica(serie):
    def p(q):
        orden = q*(len(s)-1)
        a = s[int(orden)]
        return round(a + (orden-int(orden)) * (s[math.ceil(orden)]-a), 5)
    s = sorted(serie)
    return dict(mediana=p(.5), p95=p(.95), maximo=p(1.))


def cotejar(ruta, serie, ficha, control):
    visor = re.search(r'laboratorio 1, banco 0, subida (\d), visor (\d+) × (\d+)', ficha)
    if not visor or int(visor[1]) != int(ruta == 'subida') or min(int(visor[2]), int(visor[3])) <= 0:
        raise ValueError('La ficha no corresponde a la ruta de laboratorio o falta resolución')
    ampliada = serie.startswith(CAB_ACTUAL)
    filas = list(leer(serie, CAB_ACTUAL if ampliada else CAB_UE))
    if not filas or f'Muestras {len(filas)},' not in ficha:
        raise ValueError('CSV y ficha con distinto número de muestras')
    medida = analizar(io.StringIO(serie))
    duracion = re.search(r'duración ([0-9.]+) s,', ficha)
    if not duracion or abs(float(duracion[1])-medida['duracion_s']) > .003 + len(filas)*5e-9:
        raise ValueError('Diferente duración en el CSV y su ficha')
    tiempos = [q[0] for q in control]
    total = tiempos[-1]
    if math.dist(filas[0][2:4], control[0][1:3]) > 1.5:
        raise ValueError('El origen no corresponde con la ruta indicada')
    t = transcurrido = 0.
    xy, z, ojo, brazo, saltos, arco = [], [], [], [], [], []
    tomas = []
    altura_paso, separacion_paso = [], []
    anterior = None
    llegada = None
    for indice, ms, *p in filas:
        if p[6] < 0 or p[7] <= 0 or not 1 <= p[8] < 180:
            raise ValueError('Se espera una cámara en tercera persona con campo visual válido')
        dt = ms / 1000
        transcurrido += dt
        q = proyectar(control, tiempos, p, t, dt)
        t = q[0]
        xy.append(math.dist(p[:2], q[1:3]))
        z.append(abs(p[2]-q[3]))
        ojo.append(math.dist(p[3:6], q[4:7]))
        brazo.append(p[6]/100)
        if anterior is not None:
            salto = math.dist(p[3:6], anterior)
            saltos.append(salto)
            if ruta in ('trigo','retorno','ida','vuelta') and 161 <= q[-1] <= 177:
                arco.append(salto)
                if ampliada:
                    altura_paso.append(p[9])
                    if p[10] >= 0:
                        separacion_paso.append(p[10])
        anterior = p[3:6]
        if len(tomas)<6 and transcurrido >= 15*len(tomas):
            tomas.append(dict(segundo=15*len(tomas), i=int(indice), tiempo_s=round(transcurrido,4),
                              referencia_s=round(t,4), pie_en_planta_m=round(xy[-1],4),
                              camara_m=round(ojo[-1],4), brazo_m=round(brazo[-1],4)))
        if total-t <= .1 and math.dist(p[:2],control[-1][1:3]) <= .3:
            llegada = round(transcurrido,4)
            break
    return dict(ruta=ruta, ancho=int(visor[2]), alto=int(visor[3]), muestra_completa=medida,
                duracion_referencia_s=total, ultimo_tiempo_referencia_s=round(t,4),
                llegada_s=llegada, muestras_hasta_meta=len(xy),
                diferencia_pie_en_planta_m=estadistica(xy), diferencia_cota_capsula_m=estadistica(z),
                diferencia_camara_m=estadistica(ojo), minimo_brazo_m=round(min(brazo),5),
                maximo_salto_camara_m=round(max(saltos),5) if saltos else None,
                maximo_salto_camara_azogue_m=round(max(arco),5) if arco else None,
                minimo_altura_ojo_azogue_m=min(altura_paso, default=None),
                maximo_altura_ojo_azogue_m=max(altura_paso, default=None),
                minimo_distancia_ojo_mula_xy_azogue_m=min(separacion_paso, default=None), tomas=tomas)


def prueba(series):
    # Las series positivas son conversiones sintéticas de la referencia.
    for ruta, control in series.items():
        anterior = 0
        filas = [CAB_UE]
        for j, (t,*x) in enumerate(control):
            filas.append(','.join(map(str, (j, round((t-anterior)*1000,5), *x[:-1], 365, 86.8))))
            anterior = t
        ficha = (f'laboratorio 1, banco 0, subida {int(ruta=="subida")}, visor 1920 × 1080\n'
                 f'Muestras {len(control)}, duración {anterior:.3f} s,')
        datos = '\n'.join(filas)
        resultado = cotejar(ruta, datos, ficha, control)
        assert resultado['llegada_s'] and abs(resultado['llegada_s']-anterior) <= .101
        assert resultado['diferencia_pie_en_planta_m']['maximo']<.01 and len(resultado['tomas'])==(2 if ruta in ('ida','vuelta') else 6)
        if ruta in ('trigo','retorno','ida','vuelta'):
            assert resultado['maximo_salto_camara_azogue_m'] is not None
            ampliada = '\n'.join([CAB_ACTUAL]+[s+',2.10,1.30,1.97' for s in filas[1:]])
            metrica = cotejar(ruta, ampliada, ficha, control)
            assert metrica['minimo_altura_ojo_azogue_m']==2.10
            assert metrica['minimo_distancia_ojo_mula_xy_azogue_m']==1.30
    primero = filas[1].split(',')
    erroneos = [(datos, ficha.replace('banco 0','banco 1')),
                (datos, ficha.replace('duración ', 'duración 0.000 s, ')),
                (datos.replace(CAB_UE,'i,ms'), ficha), ('\n'.join(filas[:-1]),ficha)]
    for i, valor in [(0,'2'), (1,'0'), (2,'0'), (5,'NaN'), (8,'-1'), (9,'0'), (10,'180')]:
        copia = primero.copy()
        copia[i] = valor
        erroneos.append((datos.replace(filas[1],','.join(copia),1), ficha))
    for muestra, meta in erroneos:
        try:
            cotejar(ruta, muestra, meta, control)
        except ValueError:
            continue
        raise AssertionError('Se ha aceptado una traza inválida')
    corta = '\n'.join(filas[:31])
    fin = f'laboratorio 1, banco 0, subida 0, visor 1920 × 1080\nMuestras 30, duración {control[29][0]:.3f} s,'
    assert cotejar(ruta, corta, fin, control)['llegada_s'] is None
    print(f'45 OK  Cotejo de marcha · 6 series sintéticas, una incompleta y rechazo de {len(erroneos)} entradas inválidas. Sin motor.')


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('ruta', choices=RUTAS, nargs='?')
    args.add_argument('archivo', type=Path, nargs='?')
    args.add_argument('--prueba', action='store_true')
    a = args.parse_args()
    if not a.prueba and (not a.ruta or not a.archivo):
        args.error('Indica la ruta y el CSV producido con -Medir')
    try:
        series = referencias()
        if a.prueba:
            prueba(series)
        else:
            texto = a.archivo.read_text(encoding='utf-8-sig')
            ficha = a.archivo.with_suffix('.txt').read_text(encoding='utf-8-sig')
            print(json.dumps(cotejar(a.ruta,texto,ficha,series[a.ruta]),indent=2,ensure_ascii=False))
    except (OSError,ValueError) as error:
        args.error(str(error))
