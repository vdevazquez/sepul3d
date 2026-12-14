"""Plan y cotejo de las seis marchas de laboratorio. Solo --ejecutar abre el editor."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import secrets
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from cotejar_ruta import RUTAS, CAB_ACTUAL, referencias, cotejar

RAIZ = Path(__file__).resolve().parents[2]
EDITOR = Path(r'C:\Program Files\Epic Games\UE_5.5\Engine\Binaries\Win64\UnrealEditor.exe')
DATOS = {
    'trigo': ('EnsayoRuta', 125, 'Trigo al Museo'),
    'subida': ('EnsayoRuta', 170, 'Subida El Salvador'),
    'porte': ('EnsayoPorte', 110, 'Segundo saco al Trigo'),
    'retorno': ('EnsayoRetorno', 130, 'Retorno desde el Museo'),
    'ida': ('EnsayoIda', 25, 'Paso con S2 hacia el Museo'),
    'vuelta': ('EnsayoVuelta', 25, 'Paso con S2 hacia la plaza'),
}
assert tuple(DATOS) == RUTAS


def plan(editor, rutas, serie):
    assert 0 < serie < 2**31
    ordenes = {}
    for ruta in rutas:
        modo, duracion, _ = DATOS[ruta]
        mapa = 'L_Subida' if ruta == 'subida' else 'L_PasoLab'
        ordenes[ruta] = [str(editor), str(RAIZ/'Sepulveda.uproject'), '/Game/Mapas/'+mapa,
            '-game', '-Laboratorio', '-SinGuardar', '-unattended', '-nop4', '-nosplash',
            '-windowed', '-ResX=1920', '-ResY=1080', '-NoVSync', '-'+modo,
            f'-SerieMarcha={serie}', f'-Medir={duracion}']
    return ordenes


def leer(ruta, lugar, control):
    base = lugar/ruta
    serie = base.with_suffix('.csv').read_text(encoding='utf-8-sig')
    ficha = base.with_suffix('.txt').read_text(encoding='utf-8-sig')
    puntos = cotejar(ruta, serie, ficha, control)
    if (puntos['ancho'], puntos['alto']) != (1920,1080):
        raise ValueError('Se esperaba un visor de 1920 por 1080')
    memoria = re.search(r'proceso al terminar ([0-9.]+) MiB', ficha)
    if not memoria or puntos['muestra_completa']['duracion_s'] < DATOS[ruta][1]-.02:
        raise ValueError('Faltan datos de memoria o segundos de movimiento')
    termino = lugar/(ruta+'_fin.txt')
    aviso = 'No terminó la guía antes del cierre'
    if termino.is_file():
        fin = termino.read_text(encoding='utf-8-sig')
        sufijo = f". Ensayo de {DATOS[ruta][2]}. Capa de laboratorio 1."
        linea = fin.splitlines()[0] if fin.strip() else ''
        if not linea.endswith(sufijo):
            raise ValueError('El cierre de la guía no identifica la misma ruta y capa')
        aviso = linea.removesuffix(sufijo)
    puntos['memoria_proceso_MiB'] = float(memoria[1])
    puntos['fin_guia'] = aviso
    puntos['completa'] = aviso == 'Meta alcanzada' and puntos['llegada_s'] is not None
    return puntos


def escribir(carpeta, nombre, objeto):
    (carpeta/nombre).write_text(json.dumps(objeto, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def huella(path):
    suma = hashlib.sha256()
    with path.open('rb') as f:
        for bloque in iter(lambda: f.read(1024*1024), b''):
            suma.update(bloque)
    return suma.hexdigest()


def ejecutar(editor, ordenes, serie):
    if os.name != 'nt' or not editor.is_file():
        raise SystemExit('Se necesita UnrealEditor.exe y el proyecto preparado en Windows.')
    for cmd in ordenes.values():
        ruta = RAIZ/'Content/Mapas'/(cmd[2].split('/')[-1]+'.umap')
        if not ruta.is_file():
            raise SystemExit(f'Falta {ruta.name}. Ejecuta Preparar.ps1 antes de la marcha.')
    series = referencias()
    salida = RAIZ/'Saved/Ensayos/Marcha'/str(serie)
    salida.mkdir(parents=True, exist_ok=False)
    escribir(salida, 'Plan.json', dict(serie=serie, plataforma=platform.platform(), ordenes=ordenes,
        control_sha256=huella(Path(__file__).with_name('Control.csv')),
        datos_sha256={f.name:huella(f) for f in sorted((RAIZ/'Content/Datos').iterdir())
                      if f.is_file() and f.suffix in ('.spl','.json')},
        alcance='Intervalos de juego con audio, sin capturas. No separa CPU y GPU. '
                'Revisar el visor, la calidad de imagen y el registro en campo por separado.'))
    print('Directorio de la serie', salida, flush=True)
    fallos = []
    with (salida/'Resumen.csv').open('x', encoding='utf-8-sig', newline='') as f:
        csvout = csv.writer(f, delimiter=';')
        csvout.writerow(('ruta','completa','fin_guia','llegada_s','mediana_ms','p95_ms','p99_ms',
                         'memoria_proceso_MiB','maximo_salto_camara_m','minimo_brazo_m'))
        for i,(ruta,cmd) in enumerate(ordenes.items(), 1):
            print(f'{i}/{len(ordenes)} · {DATOS[ruta][2]}', flush=True)
            try:
                subprocess.run(cmd, check=True, cwd=RAIZ, timeout=DATOS[ruta][1]+300)
                dato = leer(ruta, salida, series[ruta])
                escribir(salida, ruta+'.json', dato)
                m = dato['muestra_completa']
                csvout.writerow((ruta, int(dato['completa']), dato['fin_guia'], dato['llegada_s'],
                    m['mediana_ms'], m['p95_ms'], m['p99_ms'], dato['memoria_proceso_MiB'],
                    dato['maximo_salto_camara_m'], dato['minimo_brazo_m']))
                if not dato['completa']:
                    fallos.append(ruta)
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                fallos.append(ruta)
                csvout.writerow((ruta,0,str(error),'','','','','','',''))
            f.flush()
    if fallos:
        raise SystemExit('Revisar en Resumen.csv las rutas '+', '.join(fallos))


def prueba():
    planes = plan(Path('Motor de prueba')/'UnrealEditor.exe', RUTAS, 1300)
    assert len(planes)==6
    codigo = (RAIZ/'Source/Sepulveda/Elvira.cpp').read_text(encoding='utf-8')
    assert 'SerieMarcha=' in codigo and 'PrefijoMarcha+TEXT("_fin.txt")' in codigo
    with tempfile.TemporaryDirectory(prefix='Sepúlveda con espacios ') as temporal:
        p = Path(temporal)
        for ruta, control in referencias().items():
            cmd = planes[ruta]
            modo, duracion, nombre = DATOS[ruta]
            assert nombre in codigo and f'TEXT("{ruta}")' in codigo
            assert ('-'+modo) in cmd and ('-Medir='+str(duracion)) in cmd
            assert all(x in cmd for x in ('-SerieMarcha=1300','-SinGuardar','-Laboratorio','-game'))
            assert '-Capturas' not in cmd and ('/Game/Mapas/L_Subida' in cmd) == (ruta=='subida')
            serie, anterior = [CAB_ACTUAL], 0.
            for j,(t,*pos) in enumerate(control):
                serie.append(','.join(map(str,(j,round((t-anterior)*1000,5),*pos[:-1],365,86.8,2.1,1.3,1.97))))
                anterior = t
            assert anterior < duracion
            serie.append(','.join(map(str,(len(control),round((duracion-anterior)*1000,5),
                                           *control[-1][1:-1],365,86.8,2.1,1.3,1.97))))
            (p/(ruta+'.csv')).write_text('\n'.join(serie), encoding='utf-8')
            (p/(ruta+'.txt')).write_text(
                f'laboratorio 1, banco 0, subida {int(ruta=="subida")}, visor 1920 × 1080\n'
                f'Muestras {len(serie)-1}, duración {duracion:.3f} s, proceso al terminar 1300.0 MiB',
                encoding='utf-8')
            cierre = p/(ruta+'_fin.txt')
            fin = f'Meta alcanzada. Ensayo de {nombre}. Capa de laboratorio 1.\n'
            assert not leer(ruta,p,control)['completa']
            cierre.write_text(fin.replace('Meta alcanzada','Interrumpido'), encoding='utf-8')
            assert not leer(ruta,p,control)['completa']
            cierre.write_text(fin, encoding='utf-8')
            assert leer(ruta,p,control)['completa']
            cierre.write_text(fin.replace('laboratorio 1','laboratorio 0'), encoding='utf-8')
            try:
                leer(ruta,p,control)
            except ValueError:
                continue
            raise AssertionError('Se admitió un recorrido en la capa incorrecta')
    print('62 OK  Seis órdenes para el cliente, seis cierres con meta y dieciocho cierres '
          'ausentes, interrumpidos o de otra capa. Datos sintéticos. Sin procesos de Unreal.')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--editor', type=Path, default=EDITOR)
    args.add_argument('--rutas', choices=RUTAS, nargs='+', default=RUTAS)
    modo = args.add_mutually_exclusive_group()
    modo.add_argument('--prueba', action='store_true')
    modo.add_argument('--ejecutar', action='store_true')
    a = args.parse_args()
    if a.prueba:
        prueba()
    else:
        serie = secrets.randbelow(900000000)+100000000
        ordenes = plan(a.editor, a.rutas, serie)
        if a.ejecutar:
            ejecutar(a.editor, ordenes, serie)
        else:
            print('Vista previa. Solo --ejecutar inicia las pasadas.')
            for cmd in ordenes.values():
                print(subprocess.list2cmdline(cmd))
