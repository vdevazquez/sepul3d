"""Genera exclusivamente los ejes hidrográficos del plano y servicios de uso público.
python Arte/Calles/cauces.py /tmp/casco.osm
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

base=json.loads((root/'Atributos_OSM.json').read_text(encoding='utf-8'))
assert hashlib.sha256(raw).hexdigest()==base['sha256_base']
out={k:v for k,v in base.items() if k not in ('nodos','vias')}
out['cauces']=[];out['servicios']=[]
identidad={'highway':{'bus_stop'},'amenity':{'drinking_water','parking','bus_station','charging_station','clinic','theatre','post_office','taxi','townhall'},'tourism':{'viewpoint','information','museum'}}
for o in osm:
 if o.tag not in ('node','way'):continue
 tags={t.get('k'):t.get('v') for t in o.findall('tag')}
 if tags.get('access') in ('private','no','customers'):continue
 id=int(o.get('id'))
 a=[nodes[n.get('ref')] for n in o.findall('nd')] if o.tag=='way' else [nodes[o.get('id')]]
 m=dict(osm=o.tag,clave=id,fecha=o.get('timestamp')[:10],nombre=tags.get('name',''))
 if tags.get('waterway')in ('stream','river') and o.tag=='way':
  out['cauces'].append(dict(**m,tipo=tags['waterway'],nodos=a));continue
 for k,sub in identidad.items():
  if tags.get(k) not in sub:continue
  if len(a)>1 and a[0]==a[-1]:a.pop()
  c=[round(sum(t)/len(a),3) for t in zip(*a)]
  if max(map(abs,c))<=745:out['servicios'].append(dict(**m,tipo=tags[k],p=c))
  break
out['metodo']='Ejes de ríos y arroyos. Puntos de servicio en nodos o medias de vértices sin cierre del contorno OSM, sin inferir accesos ni horarios.'
(root/'Cauces_OSM.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
print(len(out['cauces']),len(out['servicios']))

