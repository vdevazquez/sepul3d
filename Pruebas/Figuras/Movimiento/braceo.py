"""Excursión y desfase de las articulaciones en recta con la misma
convención de referencias.py. Los archivos de origen no se redistribuyen.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from referencias import flexion, toma

CMU = ("07_01", "07_02", "07_07", "07_09", "16_21", "16_22",
       "09_01", "09_03", "09_07", "09_11")
NOMBRES = {"tobillos": "tibia", "munecas": "radius", "codos": "humerus",
           "hombros": "clavicle", "caderas": "hipjoint"}


def analizar(d):
    hz = int(d["hz"])
    base = toma(d)
    f = d["root"][-1] - d["root"][0]
    f[1] = 0
    f /= np.linalg.norm(f)
    eje = np.cross([0, 1, 0], f)
    n = len(d["t"])
    margen = int(.175 * hz)
    rango = int(.15 * hz)
    assert margen > rango and n > 2 * margen + 5
    instantes = np.arange(-rango, rango + 1)
    x = {k: (d["l"+v] - d["r"+v]) @ f for k, v in NOMBRES.items()}

    def desfase(k):
        a = x["tobillos"][margen:n-margen]
        # El hombro y el brazo se contraponen. La pelvis puede rotar en
        # el mismo sentido que los pies al andar y cambiar en carrera.
        valores = np.asarray([np.corrcoef(a, x[k][margen-i:n-margen-i])[0, 1]
                              for i in instantes])
        assert np.isfinite(valores).all()
        indice = int(np.argmin(valores))
        return dict(correlacion=round(float(np.corrcoef(x["tobillos"], x[k])[0, 1]), 4),
                    adelanto_ms=round(float(instantes[indice]) * 1000 / hz, 3),
                    limite=abs(instantes[indice].item()) == rango)

    def distribucion(x):
        return [round(float(y), 2) for y in np.percentile(np.concatenate(x), [5, 50, 95])]

    codo, brazo, abduccion = [], [], []
    for lado in ("l", "r"):
        h, c, m = [d[lado+k] for k in ("clavicle", "humerus", "radius")]
        codo.append(flexion(h, c, m))
        b = c - h
        brazo.append(np.degrees(np.arctan2(b @ f, -b[:, 1])))
        abduccion.append(np.degrees(np.arctan2((b @ eje) * (1 if lado == "l" else -1), -b[:, 1])))
    medidas = dict(
        hz=hz, n=n, velocidad=base["velocidad"],
        amplitud_mm={k: round(float(np.ptp(np.percentile(v, [1, 99]))) * 1000, 2)
                      for k, v in x.items()},
        fases={k: desfase(k) for k in ("munecas", "codos", "hombros")},
        correlacionPelvis=round(float(np.corrcoef(x["tobillos"], x["caderas"])[0, 1]), 4),
        codo=distribucion(codo), brazo=distribucion(brazo), abduccion=distribucion(abduccion),
        rodilla=base["flexionRodilla"][1:-1],
        cambioDeFlexionPorPaso_p95_max=base["segundaDiferencia"][3:])
    assert medidas["fases"]["munecas"]["correlacion"] == base["correlacionTobillosMunecas"]
    return medidas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cmu", type=Path)
    parser.add_argument("--marcha", type=Path)
    args = parser.parse_args()
    informe = dict(metodo="Separación izquierda menos derecha proyectada sobre el avance. "
                   "Amplitud entre P1 y P99. Ángulos P5, P50 y P95 en grados. "
                   "El adelanto positivo indica que el brazo anticipa el movimiento del tobillo opuesto. "
                   "Variación de la flexión en segunda diferencia a 60 Hz.",
                   tomas={})
    if args.cmu:
        informe["fuente"] = "CMU Graphics Lab Motion Capture Database, NSF EIA-0196217"
        for k in CMU:
            with np.load(args.cmu / (k + ".npz"), allow_pickle=False) as d:
                informe["tomas"][k] = analizar(d)
    else:
        marcha = args.marcha or Path(__file__).resolve().parents[3] / "PrototipoWeb/locomocion.js"
        informe["fuente"] = "SEPÚLVEDA · Marcha recta sin gestos de conversación"
        informe["sha256_locomocion"] = hashlib.sha256(marcha.read_bytes()).hexdigest()
        for k, val in json.load(sys.stdin).items():
            if k.startswith("despues_"):
                informe["tomas"][k[8:]] = analizar({n: np.asarray(x, dtype=float) for n, x in val.items()})
        assert set(informe["tomas"]) == {"1.4", "1.65", "2.5", "3.5", "4.2"}
    print(json.dumps(informe, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
