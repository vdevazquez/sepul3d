"""Empaquetar las herramientas de lectura con licencias en un solo ZIP portátil."""
from pathlib import Path
import zipfile,hashlib
base=Path(__file__).resolve().parents[1]
src={'Nube2025.html':'Arte/Nube/Nube2025.html','Barbacana.html':'Arte/Precision/Barbacana/Visor.html',
 'Subida.html':'Arte/Subida/Campo.html','Subida.pdf':'Arte/Subida/Campo.pdf','Tomas.csv':'Arte/Subida/Tomas.csv',
 'Estaciones.json':'Arte/Subida/Estaciones.json','Fuentes.md':'Docs/Fuentes.md','Fotografias.csv':'Arte/Referencias/Fotografias.csv',
 'THREE-LICENSE.txt':'PrototipoWeb/THREE-LICENSE.txt','Credito_ortofoto_2025.json':'Arte/Subida/PNOA_expedita_2025.json',
 'Datos_OSM/Calles_OSM.json':'BaseOriginal/Base_Sepulveda/Calles_OSM.json','Datos_OSM/Hitos_OSM.json':'BaseOriginal/Base_Sepulveda/Hitos_OSM.json',
 'Datos_OSM/Atributos_OSM.json':'Arte/Calles/Atributos_OSM.json','Datos_OSM/Evolucion_OSM.json':'Arte/Subida/Evolucion_OSM.json',
 'Teselas.json':'Arte/Precision/Teselas_2025.json','Procedencia.md':'Arte/Precision/LEEME.md'}
dest=base/'Datos/Inspeccion.zip'
dest.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as f:
 hashes=''
 for name,p in src.items():
  data=(base/p).read_bytes()
  f.writestr(name,data)
  hashes+=f'{hashlib.sha256(data).hexdigest()}  {name}\n'
 f.writestr('CONTENIDO.sha256',hashes)
 f.writestr('ABRIR.txt','''SEPÚLVEDA · El peso del agua
Sepúlveda de hoy. Una historia de 1300.

Extrae la carpeta completa. Cada visor se abre por separado, sin conexión.

Nube2025.html permite orbitar los puntos del vuelo de septiembre de 2025 del centro.
Barbacana.html permite inspeccionar los niveles de esta calle y contrastar el borde.
Subida.html es un cuaderno para el móvil. Los datos se quedan en el dispositivo.
Los originales que añadas pueden conservar metadatos personales. Selecciona solo
lo que desees compartir. Subida.pdf contiene las fichas para imprimir.

La información de campo está pendiente. Las rutas y fondos son referencias.
Conserva las atribuciones del IGN, Junta de Castilla y León, ITACyL, DGC y OSM.
Los enlaces relativos de Fuentes.md remiten al repositorio de desarrollo.
''')
with zipfile.ZipFile(dest) as f:assert f.testzip() is None
print(dest,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
