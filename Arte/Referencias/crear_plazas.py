"""Compone Plazas.html para abrir desde disco. Uso: python crear_plazas.py ../../BaseOriginal"""
from pathlib import Path
import math,csv,json,sys
from shapely import Polygon,box,get_parts
raiz=Path(__file__).parent.resolve()
leer=lambda p:json.loads(p.read_text(encoding='utf-8'))
def csv_de(nombre):
 with (raiz/nombre).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f,delimiter=';'))
def anexos():
 perfiles=csv_de('Perfil_plazas.csv')
 eje=[[float(v)for v in list(p.values())[:9]]+[p['firme_eje']]for p in perfiles]
 assert len(eje)==261
 area=box(5,-52,91,0)
 formas=[]
 for _,partes in leer(Path(sys.argv[1])/'Base_Sepulveda'/'Volumenes_Catastro.json'):
  g=Polygon(partes[0],partes[1:])
  if area.intersects(g):
   formas += [[[round(x,3),round(y,3)]for x,y in a.exterior.coords[:-1]]for a in get_parts(g.intersection(area))if a.geom_type=='Polygon']
 firmes=[dict(id=q['id'],tipo=q['tipo'],p=q['puntos'])for q in leer(raiz.parent/'Geometria'/'firmes.json')if q['id'][0]in'PT']
 q=leer(raiz/'mobiliario_moviles.json')
 fotos={}
 for f in csv_de('Fotografias.csv'):
  clave=Path(f['archivo']).stem
  if clave in ['norte','castillo','carcel']:
   fotos[clave]=dict(url=f['origen'],autor=f['autor'],derechos=f['condiciones'],licencia=f['licencia'],fecha='/'.join(f['fecha_ficha'].split('-')[::-1]))
 assert len(fotos)==3
 return dict(eje=eje,plantas=formas,firmes=firmes,muebles=[g['puntos']for g in q],fotos=fotos)
html=(raiz/'plazas_plantilla.txt').read_text(encoding='utf-8').replace('/*DATOS*/{}',json.dumps(anexos(),ensure_ascii=False,separators=(',',':')))
(raiz/'Plazas.html').write_text(html,encoding='utf-8')
