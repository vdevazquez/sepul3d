"""Empaquetado local. No requiere instalar el juego ni importar el GLB."""
from pathlib import Path
from hashlib import sha256
import json, zipfile
base=Path(__file__).resolve().parent
raiz=base.parents[1]
arte=raiz/'Arte/Montura'
web=raiz/'PrototipoWeb'
origen=raiz/'BaseOriginal/Base_Sepulveda'
datos={p:(arte/p).read_bytes() for p in ['Montar.html','MONTAR.txt','FUENTES.txt']}
for p in ['THREE-LICENSE.txt','FZSTD-LICENSE.txt']:datos[p]=(web/p).read_bytes()
for p in ['Calles_OSM.json','Hitos_OSM.json']:datos['Datos_OSM/'+p]=(origen/p).read_bytes()
datos['Datos_OSM/Atributos_OSM.json']=(raiz/'Arte/Calles/Atributos_OSM.json').read_bytes()
datos['Fuentes_web.json']=(base/'Fuentes_web.json').read_bytes()
assert json.loads(datos['Fuentes_web.json'])['sha256']==sha256(datos['Montar.html']).hexdigest()
destino=arte/'Montura.zip'
with zipfile.ZipFile(destino,'w')as z:
 for nombre,dato in datos.items():
  info=zipfile.ZipInfo(nombre,(2026,12,14,0,0,0))
  info.external_attr=0o100644<<16
  z.writestr(info,dato,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(destino)as z:
 assert z.testzip() is None
 assert z.namelist()==list(datos)
 for nombre,dato in datos.items():assert z.read(nombre)==dato
assert destino.stat().st_size<10*1024**2
salida={'archivo':destino.name,'bytes':destino.stat().st_size,
 'sha256':sha256(destino.read_bytes()).hexdigest(),
 'archivos':[{'nombre':k,'bytes':len(v),'sha256':sha256(v).hexdigest()}for k,v in datos.items()]}
(base/'Descarga.json').write_text(json.dumps(salida,indent=2,ensure_ascii=False)+'\n')
print(destino.name,salida['bytes'],salida['sha256'])
