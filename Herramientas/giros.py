"""Reúne la comparación de teclado y las medidas de cada imagen en un HTML local."""
from pathlib import Path
import base64
import hashlib
import json
import sys
import zipfile

raiz = Path(__file__).resolve().parents[1]
antes, despues, pelicula, salida = map(Path, sys.argv[1:5])
def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))

def firma(b):
    return hashlib.sha256(b).hexdigest()

negativo = pelicula.read_bytes()
acta = leer(pelicula.with_suffix(".json"))
assert acta["sha256"] == firma(negativo)
assert acta["video"]["avg_frame_rate"] == "30/1" and int(acta["video"]["nb_frames"]) == 412
series = []
for k, ruta in enumerate([antes, despues]):
    a = leer(ruta)
    sello = acta["tomas"][k]
    assert sello["inicio"] == a["inicio"] and not a["errores"]
    assert a["firmasConcatenadas"] == sello["jpegConcatenados"]
    guion = a["inicio"]["guion"]
    assert guion == acta["tomas"][0]["inicio"]["guion"]
    teclas = [s for n, s in guion["pasos"] for _ in range(n)]
    assert len(a["fotogramas"]) == 412 == len(teclas) // 2
    pasos = []
    for i, f in enumerate(a["fotogramas"]):
        assert f["teclas"] == teclas[i*2+1] and f["i"] == (i+1)*2 and abs(f["t"]-(i+1)/30) < 1.e-6
        pasos.append([*f["p"], f["a"], f["v"], f["arm"]])
    series.append(pasos)

# Se usa la geometría incluida en la base de trabajo. Evitar recortar un hueco interior.
centro = [10.8, -46.4]
lado = 14
def visible(poligono):
    return all(min(v[j] for v in poligono) < centro[j]+lado/2 and
               max(v[j] for v in poligono) > centro[j]-lado/2 for j in [0,1])

partes = leer(raiz/"BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json")
plano = [pol for n, pol in partes if visible(pol[0]) and n > 0]
assert 0 < len(plano) < 60
datos = dict(muestras=series, centro=centro, lado=lado, plano=plano, entradas=teclas[1::2])
doc = Path(__file__).with_name("giros.html").read_text(encoding="utf-8")
doc = doc.replace("/*DATOS*/", json.dumps(datos,separators=(",",":"),allow_nan=False))
doc = doc.replace("/*PELICULA*/", base64.b64encode(negativo).decode("ascii")).encode()
salida.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(salida,"w") as z:
    for nombre,contenido in [
        ("El_giro_de_Elvira.html",doc), ("Grabacion.json",pelicula.with_suffix(".json").read_bytes()),
        ("Teclado_A.json",antes.read_bytes()), ("Teclado_B.json",despues.read_bytes())]:
        z.writestr(zipfile.ZipInfo(nombre,(2026,12,14,0,0,0)),contenido,
                   compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
assert salida.stat().st_size <= 10 * 1024**2
print(len(plano), "partes del Catastro en el recorte de 14 m")
print(salida, salida.stat().st_size, firma(salida.read_bytes()))

