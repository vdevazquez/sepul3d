"""Compara la apertura de la mano sin alterar la trayectoria de cámara."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent
WEB = BASE.parents[4] / 'PrototipoWeb'
REFERENCIA = BASE.parent / 'Presion' / 'ramalD.js.txt'
FUENTES = {'ActualRef': REFERENCIA, 'ActualEntrega': WEB / 'ramal.js'}


def firma(datos):
    return hashlib.sha256(datos).hexdigest()


def generar(carpeta):
    for prueba, archivo in FUENTES.items():
        for suave in (False, True):
            entorno = os.environ.copy()
            entorno.pop('CERO', None)
            entorno.pop('SUAVE', None)
            if suave:
                entorno['SUAVE'] = '1'
            entorno.update(RAMAL=str(archivo), SERIE=str(carpeta/prueba))
            subprocess.run(['node', 'medir.mjs'], cwd=BASE, env=entorno, check=True)


def visible(m):
    return m['final'][0] >= 10 and m['final'][2] >= 5


def resumen(lista):
    def porcentaje(final, solo):
        return round(100*sum(q[final] for q in lista)/sum(q[solo] for q in lista), 3)

    return {
        'cuadros': len(lista), 'lecturaConjunta': sum(map(visible, lista)),
        'conAlgoDeMano': sum(q['final'][0] > 0 for q in lista),
        'conAlgoDeSegundoTramo': sum(q['final'][2] > 0 for q in lista),
        'pixelesMano': sum(q['final'][0] for q in lista),
        'pixelesSegundoTramo': sum(q['final'][2] for q in lista),
        'porcentajeRostro': porcentaje('cara', 'rostroAntes'),
        'porcentajeCuerpo': porcentaje('cuerpo', 'figura'),
        'cuadro1230': next(q['final'] for q in lista if q['n'] == 1230)
    }


def analizar(carpeta):
    informe = {'frecuencia_Hz': 30, 'cuadros': [1120, 1330], 'intervaloCentral': [1200, 1259],
               'umbralPixeles': {'mano': 10, 'segundoTramo': 5},
               'orden': ['mano', 'primerTramo', 'segundoTramo']}
    comunes = None
    for modo in ('Normal', 'Suave'):
        registro = informe[modo] = {}
        camara = None
        series = []
        for etiqueta, (prueba, archivo) in zip(('sinApertura', 'apertura'), FUENTES.items()):
            lectura = json.loads((carpeta/prueba/(modo+'.json')).read_text())
            assert lectura['suave'] == (modo == 'Suave') and not lectura['ajusteDesactivado']
            firmas = lectura['firmas']
            assert firmas.pop('ramal.js') == firma(archivo.read_bytes())
            if comunes is None:
                comunes = firmas
            assert comunes == firmas, 'Cambió otra fuente entre las dos pruebas'
            if camara is None:
                camara = lectura['cam']
            assert camara == lectura['cam'] and len(camara) == 3260
            lista = lectura['metrica']
            assert [v['n'] for v in lista] == list(range(1120, 1331))
            series.append(lista)
            registro[etiqueta] = {
                'ramal': firma(archivo.read_bytes()), 'serie': resumen(lista),
                'cruce': resumen([v for v in lista if 1200 <= v['n'] < 1260])
            }
        registro['camara'] = firma(json.dumps(camara, separators=(',', ':')).encode())
        registro['ticsCamara'] = len(camara)
        registro['ganados'] = [q['n'] for p, q in zip(*series) if not visible(p) and visible(q)]
        registro['perdidos'] = [q['n'] for p, q in zip(*series) if visible(p) and not visible(q)]
        registro['cuadrosCentrales'] = [[p['n'], *p['final'], *q['final']] for p, q in zip(*series)
                                        if 1200 <= p['n'] < 1260]
        print(modo, *(registro[k]['cruce']['lecturaConjunta'] for k in ('sinApertura', 'apertura')))
    informe['firmasComunes'] = comunes
    return informe


if __name__ == '__main__':
    argumentos = argparse.ArgumentParser()
    argumentos.add_argument('--leer', type=Path, help='Carpeta de mediciones ya ejecutadas')
    argumentos.add_argument('--guardar', action='store_true')
    opciones = argumentos.parse_args()
    with TemporaryDirectory() as carpeta:
        origen = opciones.leer or Path(carpeta)
        if not opciones.leer:
            generar(origen)
        informe = analizar(origen)
    if opciones.guardar:
        (BASE/'Lectura.json').write_text(json.dumps(informe, ensure_ascii=False, indent=1)+'\n')
