"""Conserva únicamente los trazados, atributos urbanísticos y la procedencia. Requiere libproj.
python Arte/Calles/leer_osm.py /tmp/casco.osm
"""
from pathlib import Path
import xml.etree.ElementTree as ET
import ctypes as C,sys,json,hashlib
from ctypes.util import find_library
root=Path(__file__).resolve().parent
raw=Path(sys.argv[1]).read_bytes()
source='https://api.openstreetmap.org/api/0.6/map?bbox=-3.758,41.291,-3.741,41.304'
osm=ET.fromstring(raw)
assert list(map(float,[osm.find('bounds').get(k) for k in ['minlon','minlat','maxlon','maxlat']]))==[-3.758,41.291,-3.741,41.304]
lib=C.CDLL(find_library('proj'))
class XY(C.Structure):
 _fields_=[(i,C.c_double) for i in 'xyzt']
def func(n,ret,*args):
 f=getattr(lib,'proj_'+n);f.restype=ret;f.argtypes=args;return f
ptr=C.c_void_p
create=func('create_crs_to_crs',ptr,ptr,C.c_char_p,C.c_char_p,ptr)
vis=func('normalize_for_visualization',ptr,ptr,ptr)
tran=func('trans',XY,ptr,C.c_int,XY)
p=vis(None,create(None,b'EPSG:4326',b'EPSG:25830',None))
assert p
def xy(e):
 q=tran(p,1,XY(float(e.get('lon')),float(e.get('lat')),0,0))
 return [round(q.x-437250,3),round(q.y-4572050,3)]
nodes={n.get('id'):xy(n) for n in osm.findall('node')}
keep='highway surface width lit step_count ramp ramp:wheelchair incline lane_markings crossing sidewalk tourism amenity barrier natural man_made historic foot colour material traffic_sign height access direction bridge tunnel source:surface'.split()
def attrs(o,out):
 tags={t.get('k'):t.get('v') for t in o.findall('tag') if t.get('k') in keep}
 if o.tag=='way':
  if not (tags.get('highway') or tags.get('barrier') or tags.get('natural')=='cliff'):return
  pts=[nodes[v.get('ref')] for v in o.findall('nd')]
 else:
  if not(tags.get('highway') or tags.get('tourism') in ['viewpoint','information'] or tags.get('man_made') in ['water_tap'] or tags.get('amenity') in ['waste_basket','drinking_water','bench','telephone','recycling','charging_station']):return
  pts=[nodes[o.get('id')]]
 out.append({'id':int(o.get('id')),'version':int(o.get('version')),'fecha_edicion':o.get('timestamp')[:10],'xy':pts,'etiquetas':tags})
out={'autor':'© OpenStreetMap contributors','licencia':'ODbL 1.0','url':source,'derechos':'https://www.openstreetmap.org/copyright','dia_consulta':'2026-12-13','sha256_base':hashlib.sha256(raw).hexdigest(),'transformacion':'EPSG:4326 a EPSG:25830. E − 437250, N − 4572050 m. Filtrado de atributos. Fecha de versión del objeto, sin inferir antigüedad de cada etiqueta.','nodos':[],'vias':[]}
for n in osm.findall('node'):attrs(n,out['nodos'])
for w in osm.findall('way'):attrs(w,out['vias'])
file=root/'Atributos_OSM.json'
file.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
print(file,len(out['nodos']),len(out['vias']))
