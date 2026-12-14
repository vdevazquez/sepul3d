"""Magnitudes agregadas de las tomas de marcha y carrera de CMU.

El directorio de entrada contiene los NPZ de cinemática directa en metros,
con +Y vertical. El cálculo usa los extremos de huesos, sin dedos ni ropa.
Ejemplo de uso en LEEME.md.
"""
import json
from pathlib import Path
import sys
import numpy as np


def magnitud(p):
    return np.linalg.norm(p, axis=1)


def flexion(c, r, a):
    muslo, pierna = r - c, a - r
    producto = (muslo * pierna).sum(1) / (magnitud(muslo) * magnitud(pierna))
    return np.degrees(np.arccos(producto.clip(-1, 1)))


def cuantiles(a):
    return [round(float(x), 3) for x in np.percentile(a, [0, 5, 50, 95, 100])]


def toma(datos):
    t = datos["t"]
    h = int(round(float(datos["hz"]) / 60))
    assert h > 0 and abs(np.median(np.diff(t)) * 60 * h - 1) < .001
    avance = datos["root"][-1] - datos["root"][0]
    avance[1] = 0
    velocidad = np.linalg.norm(avance) / (t[-1] - t[0])
    frente = avance / np.linalg.norm(avance)
    lado = np.cross([0, 1, 0], frente)

    def excursion(p):
        x = p @ lado
        trayecto = np.polyval(np.polyfit(t, x, 2), t)
        return round(float(1000 * np.ptp(np.percentile(x - trayecto, [1, 99]))), 3)

    def entre_cuadros(nombre):
        return cuantiles(np.concatenate([
            magnitud(datos[s+nombre][h:] - datos[s+nombre][:-h]) * 1000
            for s in ("l", "r")
        ]))

    def diferencia(nombre):
        return (datos["l"+nombre] - datos["r"+nombre]) @ frente

    angulos = [flexion(datos[s+"hipjoint"], datos[s+"femur"], datos[s+"tibia"])
               for s in ("l", "r")]
    variaciones = [a[h:] - a[:-h] for a in angulos]
    curva = [v[h:] - v[:-h] for v in variaciones]
    correlacion = np.corrcoef(diferencia("tibia"), diferencia("radius"))[0, 1]
    return dict(cuadros=len(t), hz=int(datos["hz"]), velocidad=round(float(velocidad), 4),
                correlacionTobillosMunecas=round(float(correlacion), 4),
                cabezaLateral=excursion(datos["head"]),
                pelvisLateral=excursion((datos["lhipjoint"]+datos["rhipjoint"])/2),
                flexionRodilla=cuantiles(np.concatenate(angulos)),
                cambioFlexion=cuantiles(abs(np.concatenate(variaciones))),
                segundaDiferencia=cuantiles(abs(np.concatenate(curva))),
                rodilla=entre_cuadros("femur"), tobillo=entre_cuadros("tibia"),
                muneca=entre_cuadros("radius"))


def analizar(carpeta):
    nombres = ("07_01", "07_02", "07_07", "07_09", "16_21", "16_22",
               "09_01", "09_03", "09_07", "09_11")
    salida = {}
    for nombre in nombres:
        with np.load(carpeta / (nombre + ".npz"), allow_pickle=False) as datos:
            salida[nombre] = toma(datos)
    return informe("CMU Graphics Lab Motion Capture Database, NSF EIA-0196217", salida)


def animacion():
    entrada = json.load(sys.stdin)
    salida = {}
    for nombre, datos in entrada.items():
        salida[nombre] = toma({k: np.asarray(x, dtype=float) for k, x in datos.items()})
    return informe("SEPÚLVEDA · El peso del agua, movimiento de Elvira", salida)


def informe(fuente, salida):
    return dict(fuente=fuente,
                unidades="m/s, grados, mm por 1/60 s, excursión lateral en mm del percentil 1 al 99",
                percentiles=[0, 5, 50, 95, 100], tomas=salida)


if __name__ == "__main__":
    resultado = animacion() if sys.argv[1] == "--modelos" else analizar(Path(sys.argv[1]))
    print(json.dumps(resultado, indent=2, ensure_ascii=False, allow_nan=False))
