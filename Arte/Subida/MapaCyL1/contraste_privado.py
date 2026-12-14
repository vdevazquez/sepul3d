"""Contraste local opcional de cartografía aportada por quien dispone de licencia.
Ejecutar con Python 3 y GDAL/OGR con GEOS. No descarga, escribe ni modifica datos.
"""
from pathlib import Path
import argparse,collections,hashlib,json,math,sys,zipfile
from osgeo import ogr,gdal
gdal.UseExceptions()
ogr.UseExceptions()

BASE=Path(__file__).resolve().parents[3]
VIAS={292662915:('Subida El Salvador',True),292662910:('Plaza del Trigo y Conde',True),292739246:('Lateral de El Salvador',False)}
CREDITO='©Junta de Castilla y León. Cartografía e información geográfica disponible gratuitamente en www.jcyl.es. Informe para consulta privada. Respetar las condiciones de la copia licenciada.'
def leer(p):return json.loads(Path(p).read_text('utf8'))
def firma(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def eje(pts):
 g=ogr.Geometry(ogr.wkbLineString)
 for x,y in pts:g.AddPoint_2D(x,y)
 return g
def elementos(g):
 if not g or g.IsEmpty():return
 if g.GetGeometryCount():
  for j in range(g.GetGeometryCount()):yield from elementos(g.GetGeometryRef(j))
 else:yield g
def proyeccion(g,q):
 """Recuperar la cota solo del elemento consultado. El Z de GEOS en un cruce mezcla fuentes."""
 x,y=q;pos=None;rec=0
 for h in elementos(g):
  for a,b in zip(h.GetPoints(),h.GetPoints()[1:]):
   dx=b[0]-a[0];dy=b[1]-a[1]
   if dx==dy==0:continue
   largo=math.hypot(dx,dy)
   t=max(0.,min(1.,((x-a[0])*dx+(y-a[1])*dy)/(largo*largo)))
   d=math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
   has_z=len(a)>2 and len(b)>2 and all(math.isfinite(z) and z!=0 for z in [a[2],b[2]])
   z=a[2]+t*(b[2]-a[2]) if has_z else None
   cand=(d,rec+t*largo,z,(dx/largo,dy/largo))
   if pos is None or cand[0]<pos[0]:pos=cand
   rec+=largo
 return pos
def altura(grid,x,y):
 """Interpolar la malla regular original de 2025, sin los ajustes posteriores de jugabilidad."""
 t=(x-437250+152.5)*2;s=(152.5-y+4572050)*2
 if not (0<=t<610 and 0<=s<610):return None
 i,j=int(s),int(t);u,v=t-j,s-i
 a,b=grid[i],grid[i+1]
 if u+v<=1:return 900+(1-u-v)*a[j]+u*a[j+1]+v*b[j]
 return 900+(u+v-1)*b[j+1]+(1-u)*b[j]+(1-v)*a[j+1]
def resumen(v):
 if not v:return {'n':0}
 v=sorted(v)
 def perc(p):
  x=(len(v)-1)*p;i=int(x);t=x-i
  return round((1-t)*v[i]+t*v[min(i+1,len(v)-1)],4)
 return dict(n=len(v),p05=perc(.05),mediana=perc(.5),p95=perc(.95))
def comparar(guia,features,grid):
 tot=collections.Counter();zv=[];cruces=[];bandas=[.0,.25,.5,1.0,1.9]
 for g in features:
  d=guia.Distance(g)
  if d<0:raise ValueError('GEOS no pudo medir la distancia entre líneas.')
  if d>bandas[-1]:continue
  for lim in bandas:
   if d<=lim:tot[lim]+=1
  if d>0:continue
  u=g.Intersection(guia)
  componentes=list(elementos(u))
  pts=[q.GetPoint_2D(0) for q in componentes if q.GetGeometryName()=='POINT']
  if any(k.GetGeometryName()=='LINESTRING' for k in componentes):tot['solapes']+=1
  if g.Crosses(guia):tot['cruces']+=1
  else:tot['otros_contactos']+=1
  if len(pts)>1:tot['multiples']+=1
  if g.GetGeometryCount()>1:tot['varias_partes']+=1
  for punto in pts:
   a=proyeccion(guia,punto);b=proyeccion(g,punto)
   if not a or not b:continue
   distancia=abs(a[3][0]*b[3][0]+a[3][1]*b[3][1])
   ang=math.degrees(math.acos(min(1.,distancia)))
   if ang>=60:tot['transversales']+=1
   cruces.append(a[1]);z=b[2];h=altura(grid,*punto)
   if z is None:tot['sin_z']+=1
   elif h is None:tot['sin_grid']+=1
   else:zv.append(z-h)
 cruces.sort();tramos=guia.GetPoints();s=0;por_tramo=[]
 for i,(a,b) in enumerate(zip(tramos,tramos[1:])):
  fin=s+math.dist(a[:2],b[:2]);ultimo=i==len(tramos)-2
  por_tramo.append(sum(x>=s and (x<fin or ultimo) for x in cruces));s=fin
 return dict(entidades_a_distancia_maxima_m={f'{v:.2f}':tot[v] for v in bandas},
  entidades_cruzan=tot['cruces'],otros_contactos=tot['otros_contactos'],solapes_lineales=tot['solapes'],
  entidades_con_varios_cruces=tot['multiples'],entidades_multiparte_en_eje=tot['varias_partes'],
  intersecciones_puntuales=len(cruces),intersecciones_ang_min_60=tot['transversales'],
  intersecciones_por_segmento_del_eje=por_tramo,
  pares_consecutivos_a_menos_de_25cm=sum(b-a<.25 for a,b in zip(cruces,cruces[1:])),
  intersecciones_con_z_nula_o_cero=tot['sin_z'],intersecciones_sin_malla=tot['sin_grid'],
  diferencia_z_de_linea_menos_malla_2025_m=resumen(zv))
def datos(archivo):
 # GDAL abre desde el ZIP local en lectura. Esta herramienta no extrae el archivo ni crea copias.
 if not archivo.is_file():raise ValueError('Falta el fichero ZIP local.')
 with zipfile.ZipFile(archivo) as z:
  candidatos=[r for r in z.namelist() if r.lower().endswith('edifcons_l.shp')]
  if len(candidatos)!=1:raise ValueError('Se requiere un ZIP municipal con una sola capa edifcons_l.')
  name=candidatos[0]
  if '..' in Path(name).parts or name.startswith(('/','\\')):raise ValueError('Nombre de capa inesperado.')
 src=ogr.Open('/vsizip/'+archivo.as_posix()+'/'+name,0)
 if not src or src.GetLayerCount()!=1:raise ValueError('No se puede abrir la capa de construcciones.')
 lyr=src.GetLayer(0);crs=lyr.GetSpatialRef()
 if not crs or crs.GetAuthorityCode('PROJCS')!='25830':raise ValueError('Se esperaba ETRS89 / UTM 30N identificado como EPSG 25830.')
 if lyr.GetLayerDefn().GetFieldIndex('TTGGSS')<0:raise ValueError('Falta el campo de objeto topográfico.')
 lyr.SetSpatialFilterRect(437100,4571900,437400,4572200)
 geoms=[]
 for f in lyr:
  if str(f.GetField('TTGGSS')).strip().zfill(6)!='052202':continue
  g=f.GetGeometryRef()
  if not g or g.IsEmpty():continue
  if g.GetGeometryName() not in ('LINESTRING','MULTILINESTRING'):raise ValueError('La categoría contiene elementos de otra dimensión.')
  geoms.append(g.Clone())
 if not geoms:raise ValueError('El ZIP no tiene líneas de escalera reconocibles alrededor de la zona de estudio.')
 return geoms,crs.GetName()
def informe(archivo):
 dat,crs=datos(archivo)
 base=BASE/'BaseOriginal/Base_Sepulveda/Calles_OSM.json'
 atributos=BASE/'Arte/Calles/Atributos_OSM.json';malla=BASE/'Arte/Nube/suelo2025.json'
 vias=leer(base);tags=leer(atributos)['vias'];grid=leer(malla)
 out=dict(credito=CREDITO,otros_creditos=['Ejes © colaboradores de OpenStreetMap · ODbL 1.0 · www.openstreetmap.org/copyright','Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.'],
  limites='Las intersecciones entre líneas cartográficas y ejes de otra fecha no acreditan el número de peldaños. La comparación de cotas es un control de coherencia. No aplicar el residuo como corrección ni trasladar el trazado al juego.',
  versiones={'gdal':gdal.VersionInfo('RELEASE_NAME'),'python':sys.version.split()[0]},crs_capa=crs,
  sha256={'entrada_privada':firma(archivo),'ejes':firma(base),'etiquetas':firma(atributos),'malla':firma(malla)},vias={})
 for id,(titulo,invertir) in VIAS.items():
  pts=next(q[2] for q in vias if int(q[-1])==id)
  t=next(q for q in tags if int(q['id'])==id)
  if invertir:pts=pts[::-1]
  route=eje([(x+437250,y+4572050)for x,y in pts])
  out['vias'][str(id)]=dict(titulo=titulo,sentido='inverso al archivo OSM' if invertir else 'igual al archivo OSM',fecha_OSM=t['fecha_edicion'],recuento_OSM=t['etiquetas'].get('step_count'),contraste=comparar(route,dat,grid))
 return out
if __name__=='__main__':
 cli=argparse.ArgumentParser(description='Contrasta en memoria una copia local con licencia. Los resultados son privados. No se descarga ni incorpora cartografía al proyecto.')
 cli.add_argument('archivo',type=Path,help='ZIP municipal local de la serie MapaCyL1')
 args=cli.parse_args()
 try:print(json.dumps(informe(args.archivo.resolve()),ensure_ascii=False,indent=2))
 except (ValueError,RuntimeError,zipfile.BadZipFile,OSError) as exc:raise SystemExit(str(exc))
