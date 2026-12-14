"""Extrae las capas actuales. No propone un trazado para el fuero."""
import sys,hashlib,subprocess,json
from pathlib import Path
import xml.etree.ElementTree as ET
import shapely as sh
from shapely.geometry import shape
D=Path(__file__).resolve().parent
M=D.parents[1]/'BaseOriginal/Base_Sepulveda/Hoces_MDT25.tif'
L=[435800,4571200,438150,4572900]
ventana=sh.box(*L)
def save(t,v):(D/t).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def proyectar(puntos):
 txt=''.join(f'{x} {y}\n' for x,y in puntos)
 raw=subprocess.run(['gdaltransform','-s_srs','EPSG:4326','-t_srs','EPSG:25830'],input=txt,text=True,capture_output=True,check=True)
 return [[round(float(v),3) for v in row.split()[:2]]for row in raw.stdout.splitlines()]
def extraer(r):
 assert sha(r)=='cc15782c88add36ee73e74211e59e4269bfffb3108ecb0493759daf2ca75dd9c'
 doc=ET.parse(r)
 n={int(v.get('id')):v for v in doc.iter('node')};w={int(v.get('id')):v for v in doc.iter('way')}
 claves=[951720325,951720327]
 seq={k:[int(p.get('ref')) for p in w[k].findall('nd')] for k in claves}
 juntos,=set(seq[claves[0]])&set(seq[claves[1]])
 assert juntos==255618882 and seq[951720325][-1]==juntos
 ids=sorted({255616412,1242664444,juntos}|set(seq[claves[0]])|set(seq[claves[1]]))
 geo={k:[float(n[k].get(t)) for t in ['lon','lat']] for k in ids}
 utm=dict(zip(ids,proyectar([geo[k]for k in ids]),strict=True))
 def props(o):
  tags={t.get('k'):t.get('v') for t in o.findall('tag')}
  return {**{k:o.get(k) for k in ['id','timestamp','version']},'nombre':tags.get('name')}
 capas={}
 for clave,i in [('picota',1242664444),('union',juntos),('villa',255616412)]:
  assert ventana.covers(sh.Point(utm[i]))
  capas[clave]=dict(**props(n[i]),tipo='node',en=utm[i],lonlat=geo[i])
 for clave,i in zip(['caslilla','duraton'],claves):
  line=sh.LineString([utm[k] for k in seq[i]])
  crop=line.intersection(ventana)
  partes=[[[round(x,3),round(y,3)] for x,y in g.coords]for g in sh.get_parts(crop) if g.geom_type=='LineString']
  assert any(utm[juntos]in q for q in partes)
  capas[clave]=dict(**props(w[i]),tipo='way',nodos_originales=len(seq[i]),indice_del_nodo_comun=seq[i].index(juntos),segmentos=partes)
 save('Agua_OSM.json',dict(fuente='https://api.openstreetmap.org/api/0.6/map?bbox=-3.758,41.291,-3.741,41.304',fecha_recuperacion='2026-12-13',sha256_xml=sha(r),credito='© OpenStreetMap contributors',licencia='ODbL 1.0',derechos='https://www.openstreetmap.org/copyright',condiciones='https://opendatacommons.org/licenses/odbl/1-0/',epsg=25830,bbox=L,modificacion='Selección de entidades, supresión de datos de editores, transformación EPSG:4326 → 25830 y recorte de las vías completas devueltas por la API. El nodo compartido está fuera de la caja solicitada. No se convierte una etiqueta en un polígono.',capas=capas))
 print('Actuales',[(k,v.get('en'),v.get('nombre'),[len(q)for q in v.get('segmentos',[])])for k,v in capas.items()])
def relieve():
 vrt=subprocess.check_output(['gdal_translate','-q','-projwin','435725','4572975','438225','4571125','-of','VRT',str(M),'/vsistdout/'])
 b=subprocess.check_output(['gdal_contour','-q','-p','-amin','min','-amax','max','-i','20','-f','GeoJSON','/vsistdin/','/vsistdout/'],input=vrt)
 areas=[];total=0
 for a in json.loads(b)['features']:
  pol=sh.make_valid(shape(a['geometry'])).intersection(ventana)
  bloques=[]
  for geom in sh.get_parts(pol):
   if geom.geom_type!='Polygon':continue
   total+=geom.area
   if geom.area<1:continue
   bloques.append([[[round(x,2),round(y,2)] for x,y in ring.coords] for ring in [geom.exterior,*geom.interiors]])
  if bloques:areas.append(dict(min=a['properties']['min'],max=a['properties']['max'],poligonos=bloques))
 assert abs(ventana.area-total)<.1
 save('Relieve_MDT25.json',dict(credito='Obra derivada de MDT25 © Instituto Geográfico Nacional, CC BY 4.0 scne.es',derechos='https://creativecommons.org/licenses/by/4.0/',fuente='../../BaseOriginal/Base_Sepulveda/Hoces_MDT25.tif',sha256=sha(M),epsg=25830,bbox=L,metodo='Recorte con margen de tres celdas, bandas de 20 m de elevación según gdal_contour, recorte en planta y descarte de islas inferiores a un metro cuadrado. Posición de las líneas interpolada sobre MDT25.',bandas=areas))
 print('Relieve',[(a['min'],a['max'],len(a['poligonos'])) for a in areas])
if __name__=='__main__':
 if len(sys.argv)>1:extraer(Path(sys.argv[1]))
 relieve()
