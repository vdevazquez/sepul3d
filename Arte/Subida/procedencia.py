"""Conserva únicamente los atributos de interés de la historia del eje y la procedencia de la ortofoto.
Uso: /usr/bin/python3 procedencia.py DIRECTORIO. Los ficheros de entrada son respuestas JSON de los enlaces indicados.
No solicita red ni conserva usuarios, direcciones o imágenes de fachadas.
"""
from pathlib import Path
import json, hashlib, sys
d=Path(sys.argv[1])
a=Path(__file__).resolve().parent
def get(name):return json.loads((d/name).read_text('utf8'))
def save(name,data):(a/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
hist=get('history.json')['elements']
h=[e for e in get('osm.json')['elements'] if e['type']=='node']
chain=hist[-1]['nodes'][::-1]
nodes=[next({k:e[k] for k in ('id','timestamp','version','lon','lat')} for e in h if e['id']==i) for i in chain]
assert len(chain)==6 and hist[-1]['version']==6
osm='https://api.openstreetmap.org/api/0.6/'
src=dict(autor='© OpenStreetMap contributors',licencia='ODbL 1.0',derechos='https://www.openstreetmap.org/copyright',consulta='2026-12-13',eje=292662915,historia=osm+'way/292662915/history.json',nodos=osm+'way/292662915/full.json',orden='Sentido de subida. La geometría de OSM recorre estos nodos en sentido inverso.',nodos_en_subida=nodes,versiones=[])
last={}
for e in hist:
 c=e['changeset']
 tags={k:v for k,v in e['tags'].items() if last.get(k)!=v}
 ver=dict(version=e['version'],fecha=e['timestamp'],misma_geometria=e['nodes'][::-1]==chain,atributos_nuevos=tags,conjunto=c,enlace=osm+f'changeset/{c}.json')
 if e['version']>=3:
  q=get('change.json' if c==110029160 else f'{c}.json')['changeset']
  assert q['id']==c
  ver.update({k:q['tags'][k] for k in ('source','created_by','StreetComplete:quest_type')})
 last=e['tags']
 src['versiones'].append(ver)
save('Evolucion_OSM.json',src)
wms='https://www.ign.es/wms/pnoa-historico?SERVICE=WMS&VERSION=1.3.0&REQUEST='
extent='&STYLES=&CRS=EPSG:25830&BBOX=437025,4571825,437475,4572275&WIDTH=1800&HEIGHT=1800&FORMAT=image/jpeg'
save('PNOA_expedita_2025.json',dict(consulta='2026-12-13',autor='Instituto Geográfico Nacional y Sistema Cartográfico Nacional de España',credito='Obra derivada de PNOA LiDAR, ortoimágenes expeditas, tercera cobertura 2025, CC BY 4.0 scne.es',licencia='https://creativecommons.org/licenses/by/4.0/',condiciones=wms+'GetCapabilities',url=wms+'GetMap&LAYERS=OrtoExpeditaLIDAR2025'+extent,consulta_codo=wms+'GetFeatureInfo&LAYERS=infoExpeditasLIDAR&QUERY_LAYERS=infoExpeditasLIDAR'+extent+'&I=824&J=780&INFO_FORMAT=text/html',resultado_codo={'vuelo':'PNOA LiDAR - 3ª COBERTURA','año':2025,'resolución_m':.25},georreferenciacion='ETRS89 / UTM 30N. Orientación directa de vuelo. Posibles desplazamientos en muros, fachadas y copas. Contraste visual, sin atribuir precisión de restitución.',sha256=hashlib.sha256((a/'PNOA_expedita_2025.jpg').read_bytes()).hexdigest()))
