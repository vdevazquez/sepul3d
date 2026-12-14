"""Validar identidad de itinerario, temporización, canal de mando y huellas.
Trabaja sobre DIAGNOSTICO y DESTINO de panel.sh y los dos árboles web.
"""
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def verificar(carpeta, orden, trayecto):
    pelicula = carpeta / "Comparacion.mp4"
    datos = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
        "stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration", "-of", "json", str(pelicula)
    ]))["streams"][0]
    assert datos["avg_frame_rate"] == "60/1" and int(datos["nb_read_frames"]) == 824
    assert (datos["width"], datos["height"]) == (1216, 672)
    assert abs(float(datos["duration"]) - 824/60) < .000001
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-threads", "1", "-i", str(pelicula),
                    "-f", "null", "-"], check=True)
    a, b = json.loads(trayecto.read_text())
    assert len(a) == 825 and a == b
    entradas = json.loads(orden.read_text())
    firmas = {id: {f: sha(Path(path)/f) for f in ("locomocion.js", "vestuario.js", "ramal.js",
                  "motor.js", "viraje.js", "distancia.js", "escena.js")}
              for id, path in entradas.items()}
    for k in ("motor.js", "viraje.js", "distancia.js", "escena.js"):
        assert firmas["A"][k] == firmas["B"][k]
    archivo = carpeta / "Apoyos.csv"
    with archivo.open(encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    assert len(filas) == 3300
    partes = {}
    for lado in ("A", "B"):
        medidas = []
        rodillas = []
        for pie in ("I", "D"):
            serie = [r for r in filas if r["muestra"] == lado and r["pie"] == pie]
            assert len(serie) == 825
            for i, r in enumerate(serie):
                assert int(r["cuadro"]) == i and abs(float(r["tiempo_s"]) - i/60) < 1.e-6
                assert abs(float(r["velocidad_ms"]) - a[i]["v"]) < 1.e-6
                assert r["teclas"] == (a[i]["teclas"].upper() or "-")
                rodillas.append(float(r["rodilla_deg"]))
                if i and max(float(t["altura_mm"]) for t in (r, serie[i-1])) <= 1:
                    medidas.append(float(r["d_eje_mm"]))
        partes[lado] = dict(pares_al_ras=len(medidas), max_mm=max(medidas),
                            mas_de_dos_mm=sum(t > 2 for t in medidas),
                            rodilla_min=min(rodillas), rodilla_max=max(rodillas))
    return dict(pelicula=sha(pelicula), bytes=pelicula.stat().st_size, datos=datos, iguales=len(a),
                archivo=sha(archivo), trayecto=sha(trayecto), mediciones=partes, firmas=firmas)


if __name__ == "__main__":
    print(json.dumps(verificar(*map(Path, sys.argv[1:])), indent=2, ensure_ascii=False))
