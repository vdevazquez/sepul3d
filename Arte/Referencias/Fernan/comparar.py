"""Ficha autónoma de geometría. Usa los resultados medidos, sin consultar al servidor."""
from pathlib import Path
import json,gzip
D=Path(__file__).resolve().parent
def leer(p):return json.loads((D/p).read_text())
def traza(k):
 return json.loads(gzip.decompress((D/'Trazas'/(k+'.json.gz')).read_bytes()))['perf']
origen=traza('Base')
nueva=traza('1_Recinto')
datos={'rutas':{k:nueva[k]['pts']for k in ['alta','guiada','baja']},'antes':origen['alta']['pts'],'muro':[m['puntos']for m in leer('Contorno.json')],'patio':leer('Puerta.json')[0]['puntos']}
tpl=(D/'comparacion.in').read_text()
(D/'Comparar.html').write_text(tpl.replace('@@LOCAL@@',json.dumps(datos,separators=(',',':'))))
