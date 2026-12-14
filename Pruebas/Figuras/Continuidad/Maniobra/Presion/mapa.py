"""Mapa autocontenido de presión y duración. Mantiene todos los ejes OSM."""
import json,sys,hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
destino=Path(sys.argv[1])if len(sys.argv)>1 else d
calles=d.parents[4]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json'
ejes=[]
for nombre,tipo,puntos,*resto in json.loads(calles.read_text()):
    if any(-125<=p[0]<=70 and -130<=p[1]<=130 for p in puntos):
        ejes.append([nombre,tipo,puntos])
js=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
q=json.loads((destino/'Mapa.json').read_text())
contenido=(d/'vista.in').read_text().replace('/*EJES*/',js(ejes)).replace('/*PRUEBAS*/',js(q['frecuencias']))
(destino/'Mapa.html').write_text(contenido)
