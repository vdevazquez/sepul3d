"""Primer ensayo UE 5.5 en Windows. El modo predeterminado solo imprime las órdenes."""
import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
import cotejar_vistas as vistas
import itinerarios as marcha

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
MOTOR = Path(r'C:\Program Files\Epic Games\UE_5.5')
ESPERADAS = {'Sepulveda.' + clave for clave in (
    'Mision.TresMananas', 'Territorio.Coordenadas', 'Territorio.EnsamblarEnsayo',
    'Mision.RecuperarConCarga', 'Mision.ReconstruirPuntos', 'Historia.LectorLocal',
    'Movimiento.Apoyos', 'Mision.EntregaYRegreso')}
INICIO, FIN, HORA = 104, 108, 540


def plan(motor, completo, serie):
    editor = motor/'Engine/Binaries/Win64/UnrealEditor.exe'
    ps = [shutil.which('pwsh.exe') or 'powershell.exe', '-NoProfile', '-NonInteractive',
          '-File', str(AQUI/'Preparar.ps1')]
    rutas = marcha.RUTAS if completo else ('ida', 'vuelta')
    camara = [str(editor), str(RAIZ/'Sepulveda.uproject'), '/Game/Mapas/L_Subida',
              '-game', '-Laboratorio', '-SinGuardar', '-unattended', '-nop4', '-nosplash',
              '-windowed', '-ResX=1920', '-ResY=1080', '-Vistas', '-Capturas',
              f'-SerieVistas={serie}', f'-MinutoSolar={HORA}']
    if not completo:
        camara += [f'-VistaInicial={INICIO}', f'-VistaFinal={FIN}']
    ordenes = {'datos': ps + ['-VerificarDatos'],
               'preparacion': ps + ['-Motor', str(motor), '-Pruebas', '-SeriePruebas', str(serie)],
               'vistas': camara}
    return ordenes, marcha.plan(editor, rutas, serie)


def destinos(saved, serie):
    carpetas = [saved/'InformesUE', saved/'Ensayos/Vistas', saved/'Ensayos/Marcha',
                saved/'Ensayos/PrimerEnsayo']
    salidas = [f/str(serie) for f in carpetas]
    for salida in salidas:
        if salida.exists():
            raise ValueError(f'Ya existe la serie {salida}')
    return salidas


def automatizacion(indice):
    informe = json.loads(indice.read_text(encoding='utf-8-sig'))
    if informe.get('failed') != 0:
        raise ValueError('Informe incompleto o con fallos')
    superadas = set()
    for resultado in informe.get('tests', []):
        nombre = resultado.get('fullTestPath', '')
        if resultado.get('state') == 'Success' and not resultado.get('errors'):
            superadas.add(nombre)
    if ESPERADAS - superadas:
        raise ValueError('Sin superar en el editor · ' + ', '.join(sorted(ESPERADAS - superadas)))
    return dict(superadas=sorted(superadas), con_avisos=informe.get('succeededWithWarnings', 0),
                informe=indice.relative_to(indice.parents[2]).as_posix(), sha256=marcha.huella(indice))


def objetivo(completo):
    filas = vistas.tabla(AQUI/'Visibilidad.csv')
    limites = (None, None) if completo else (INICIO, FIN)
    return list(vistas.referencia(filas, *limites, HORA))


def revisar_capturas(carpeta, esperadas):
    fichas = vistas.tabla(carpeta/'Camaras.csv')
    vistas.revisar(fichas, esperadas, carpeta)
    if any((int(f['ancho']), int(f['alto'])) != (1920, 1080) for f in fichas):
        raise ValueError('El visor debe medir 1920 por 1080 durante toda la serie')
    return {f['archivo']: marcha.huella(carpeta/f['archivo']) for f in fichas}


def ejecutar(motor, serie, completo, ordenes, rutas):
    editor = Path(ordenes['vistas'][0])
    if os.name != 'nt' or not editor.is_file():
        raise ValueError(f'Se necesita Unreal Editor para Windows en {editor}')
    informe, fotos, trayectos, salida = destinos(RAIZ/'Saved', serie)
    salida.mkdir(parents=True, exist_ok=False)
    print('Serie del primer ensayo', salida, flush=True)
    ficha = dict(serie=serie, motor=str(motor), ordenes=ordenes, recorridos=rutas,
                 completa=False, etapa='datos', alcance='Revisar las imágenes en pantalla y en campo.')
    try:
        for clave in ('datos', 'preparacion'):
            ficha['etapa'] = clave
            marcha.escribir(salida, 'Ensayo.json', ficha)
            # La primera compilación de shaders y del módulo puede tardar varios minutos.
            subprocess.run(ordenes[clave], check=True, cwd=RAIZ)
        ficha['etapa'] = 'automatizacion'
        ficha['pruebas'] = automatizacion(informe/'index.json')
        ficha['etapa'] = 'vistas'
        marcha.escribir(salida, 'Ensayo.json', ficha)
        esperadas = objetivo(completo)
        subprocess.run(ordenes['vistas'], check=True, cwd=RAIZ, timeout=600+20*len(esperadas))
        ficha['png_sha256'] = revisar_capturas(fotos, esperadas)
        ficha['etapa'] = 'recorridos'
        marcha.escribir(salida, 'Ensayo.json', ficha)
        marcha.ejecutar(editor, rutas, serie)
        ficha['resumen_sha256'] = marcha.huella(trayectos/'Resumen.csv')
        ficha.update(etapa='terminada', completa=True)
        print(f'{len(esperadas)} capturas comprobadas en {fotos}. Revisión visual pendiente.')
    except (OSError, ValueError, subprocess.SubprocessError, SystemExit) as exc:
        ficha['error'] = str(exc)
        raise
    finally:
        marcha.escribir(salida, 'Ensayo.json', ficha)


def probar():
    tabla = objetivo(False)
    assert len(tabla) == 10 and len(objetivo(True)) > len(tabla)
    ordenes, rutas = plan(Path('Motor de prueba'), False, 1300)
    assert '-SerieVistas=1300' in ordenes['vistas'] and '-SeriePruebas' in ordenes['preparacion']
    assert '-VerificarDatos' in ordenes['datos'] and set(rutas) == {'ida', 'vuelta'}
    todo, marchas = plan(MOTOR, True, 1301)
    assert set(marchas) == set(marcha.RUTAS)
    assert not any(x.startswith('-VistaInicial') for x in todo['vistas'])
    assert all('-SinGuardar' in cmd and '-game' in cmd for cmd in (todo['vistas'], *marchas.values()))
    fuente = (RAIZ/'Source/Sepulveda/Vistas.cpp').read_text(encoding='utf-8')
    assert all(x in fuente for x in ('SerieVistas=', 'FinVistas(true)', 'RequestExit(false)'))
    tests = '\n'.join(x.read_text(encoding='utf-8') for x in (RAIZ/'Source/Sepulveda/Tests').glob('*.cpp'))
    assert all(f'"{t}"' in tests for t in ESPERADAS)
    with tempfile.TemporaryDirectory(prefix='Sepúlveda con espacios ') as temporal:
        saved = Path(temporal)/'Saved'
        informe = destinos(saved, 1300)[0]
        informe.mkdir(parents=True)
        try:
            destinos(saved, 1300)
        except ValueError:
            pass
        else:
            raise AssertionError('Se reutilizó un informe anterior')
        muestra = [dict(fullTestPath=n, state='Success', errors=0) for n in ESPERADAS]
        indice = informe/'index.json'
        marcha.escribir(informe, indice.name, dict(tests=muestra, failed=0))
        assert set(automatizacion(indice)['superadas']) == ESPERADAS
        for falta in (muestra[:-1], muestra[:-1]+muestra[:1], [dict(x, state='NotRun') for x in muestra],
                      [dict(x, errors=1) for x in muestra]):
            marcha.escribir(informe, indice.name, dict(tests=falta, failed=0))
            try:
                automatizacion(indice)
            except ValueError:
                continue
            raise AssertionError('Se dio por válido un informe con resultados incompletos')
    print('143 OK  Plan de primer ensayo · 8 nombres de prueba, 10 fichas y 2 marchas.'
          ' Informes sintéticos. Sin ejecutar Unreal.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--motor', type=Path, default=MOTOR, help='Directorio de UE 5.5 que contiene Engine')
    grupo = p.add_mutually_exclusive_group()
    grupo.add_argument('--ejecutar', action='store_true', help='Compilar y abrir Unreal en Windows')
    grupo.add_argument('--prueba', action='store_true', help='Control local del plan sin Unreal')
    p.add_argument('--completo', action='store_true', help='Todas las estaciones y las seis rutas')
    args = p.parse_args()
    if args.prueba:
        probar()
        return
    serie = secrets.randbelow(2**30)+1
    motor = args.motor.resolve() if args.ejecutar else args.motor
    ordenes, rutas = plan(motor, args.completo, serie)
    if not args.ejecutar:
        print('Plan sin ejecutar. Para abrir el motor en Windows, añade --ejecutar.')
        for cmd in (*ordenes.values(), *rutas.values()):
            print(subprocess.list2cmdline(cmd))
        return
    try:
        ejecutar(motor, serie, args.completo, ordenes, rutas)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        p.exit(1, f'Primer ensayo interrumpido en la serie {serie}. {exc}\n')


if __name__ == '__main__':
    main()
