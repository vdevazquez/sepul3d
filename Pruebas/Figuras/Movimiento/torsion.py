"""Rotación de la bota y transferencia de apoyo en los giros libres de CMU.

Se usa la recta entre los marcadores de talón y de punta en coordenadas
horizontales, junto al rumbo de la pelvis. Aproximación de contacto por
umbral de altura y velocidad de los marcadores. Las curvas no dan fuerzas.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from collections import defaultdict
import ezc3d


def q(x):
    return round(float(x), 3)


def resumen(a):
    if not len(a):
        return None
    return dict(n=len(a), p50=q(np.median(a)), p95=q(np.percentile(a, 95)),
                p99=q(np.percentile(a, 99)), max=q(max(a)))


def registrar(base, nombre):
    archivo = ezc3d.c3d(str(base / (nombre + '.c3d')))
    etiquetas = archivo['parameters']['POINT']['LABELS']['value']
    puntos = archivo['data']['points'][[1, 2, 0]].transpose(1, 2, 0) / 1000
    marcas = {k.split(':')[-1]: v for k, v in zip(etiquetas, puntos)}
    anim = dict(np.load(base / (nombre + '.npz')))
    hz = int(archivo['header']['points']['frame_rate'])
    assert hz == int(anim['hz']) and len(anim['t']) == puntos.shape[1]
    cuerpo = anim['R_root']
    yaw = np.unwrap(np.arctan2(cuerpo[:, 0, 2], cuerpo[:, 2, 2]))
    omega = np.gradient(gaussian_filter1d(yaw, .034 * hz)) * hz
    puestos = []
    for lado in ('L', 'R'):
        extremo = []
        planta = []
        validos = []
        for etiqueta in ('HEE', 'TOE'):
            m = marcas[lado + etiqueta]
            bien = np.isfinite(m).all(axis=1) & (np.linalg.norm(m, axis=1) > 0)
            validos.append(bien)
            for k in range(3):
                m[:, k] = np.interp(anim['t'], anim['t'][bien], m[bien, k])
            s = gaussian_filter1d(m, .014 * hz, axis=0)
            bajo = np.percentile(s[bien, 1], 3)
            v = np.linalg.norm(np.gradient(s, axis=0) * hz, axis=1)
            planta.append((s[:, 1] < bajo + .025) & (v < .38))
            extremo.append(m)
        delta = extremo[1] - extremo[0]
        pie = np.unwrap(np.arctan2(delta[:, 0], delta[:, 2]))
        estable = np.hypot(delta[:, 0], delta[:, 2]) > .12
        torsion = np.abs(np.degrees(np.angle(np.exp(1j * (pie - yaw)))))
        rapidez = np.abs(np.gradient(gaussian_filter1d(pie, .016 * hz)) * hz)
        bueno = validos[0] & validos[1] & estable
        puestos.append(dict(lado=lado, giro=torsion, rapidez=rapidez, valido=bueno,
                            talon=planta[0], punta=planta[1]))
    return dict(pies=puestos, t=anim['t'], omega=omega, hz=hz)


def medir(base, registro):
    ventanas = json.loads(registro.read_text())['tomas']
    salida, globales = [], defaultdict(lambda: defaultdict(list))
    for nombre in dict.fromkeys(d['toma'] for d in ventanas):
        registro = registrar(base, nombre)
        for d in [q for q in ventanas if q['toma'] == nombre]:
            t = registro['t']
            giro = ((t >= d['desde_s']) & (t <= d['hasta_s']) &
                    (abs(t - d['pico_s']) <= .7) & (abs(registro['omega']) >= 1))
            datos = defaultdict(list)
            maximo, detalle = -1, {}
            for pie in registro['pies']:
                talon, punta = pie['talon'], pie['punta']
                comprobado = giro & pie['valido']
                activo = comprobado & (talon | punta)
                zonas = dict(apoyo=talon | punta, planta=talon & punta,
                             punta=punta & ~talon, talon=talon & ~punta)
                for k, ok in zonas.items():
                    datos[k].extend(pie['giro'][comprobado & ok])
                datos['rad_s_vuelo'].extend(pie['rapidez'][comprobado & ~activo])
                datos['rad_s_apoyo'].extend(pie['rapidez'][activo])
                if activo.any():
                    j = np.argmax(np.where(activo, pie['giro'], -1))
                    if pie['giro'][j] > maximo:
                        maximo = pie['giro'][j]
                        detalle = dict(toma=nombre, t_s=q(t[j]), lado=pie['lado'],
                                       apoyo='planta' if talon[j] and punta[j] else
                                       'talon' if talon[j] else 'punta',
                                       torsion_grados=q(maximo), giro_rad_s=q(registro['omega'][j]))
            grupo = 'media_vuelta' if d['grupo'] == 'Media vuelta' else 'cuarto'
            for k, v in datos.items():
                globales[grupo][k].extend(v)
            if maximo >= 0:
                globales[grupo]['maximo_por_giro'].append(maximo)
            salida.append(dict(toma=nombre, pico_s=d['pico_s'], grupo=grupo, mayor=detalle,
                               medidas={k: resumen(v) for k, v in datos.items()}))
    return dict(fuente='CMU Graphics Lab Motion Capture Database, NSF EIA-0196217',
                metodo='Diferencia de rumbo absoluta bota-pelvis en grados. Marcadores HEE y TOE. '
                       'Se estima contacto si el marcador está a 25 mm del percentil 3 de altura '
                       'de cada registro y se mueve a menos de 0,38 m/s. Se admiten proyecciones '
                       'de pie de más de 12 cm. Ventana de ±0,7 s sobre el máximo de giro de pelvis '
                       'con velocidad angular absoluta de al menos 1 rad/s. Las cifras de rad/s '
                       'son las velocidades angulares del pie respecto al suelo.',
                grupos={k: {i: resumen(v) for i, v in g.items()} for k, g in globales.items()},
                ensayos=salida)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('directorio', type=Path)
    archivo = Path(__file__).resolve().parents[2] / 'Movimiento' / 'Giros_CMU.json'
    print(json.dumps(medir(a.parse_args().directorio, archivo), ensure_ascii=False, indent=2))
