"""Lectura del contraste de Barbacana dentro del corredor cartográfico.

La clasificación delimita pigmento, sin modelar un bordillo ni alterar la
planta o la rasante del viario. Los huecos de 2025 no acreditan materiales.
"""
from lectura import *
from PIL import Image
from scipy.ndimage import map_coordinates,median_filter
from shapely import Polygon,LineString,contains_xy,points,distance
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
import csv

ortos=[base/'Referencias/IGN/PNOA_2023_07_25cm.jpg',base/'Subida/PNOA_expedita_2025.jpg']
huellas=base.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
previos=base/'Geometria/firmes.json'
umbral=5950
secciones=np.arange(11,93,1.)
offsets=np.arange(-40,41)*.10
# Semilla en la banda continua de retorno débil de los perfiles transversales.
semillas=[[11,1.9],[16,1.4],[23,0],[42,0],[53,-1.6],[72,-1.45],[86,0],[92,0]]
nucleos=np.interp(secciones,*np.array(semillas).T)
def limites():
 cat=unary_union([Polygon(a[0],a[1:]).buffer(0)for nd,a in leer(huellas)if np.min(np.linalg.norm(np.asarray(a[0]),axis=1))<130])
 firm=unary_union([Polygon(p['puntos'])for p in leer(previos)])
 return cat,firm
def orto(path,x,y):
 a=np.array(Image.open(path).convert("L"))
 assert a.shape==(1800,1800)
 return map_coordinates(a,[899.5-4*y,899.5+4*x],order=1,mode='nearest')
def derivar(q,lim=umbral):
 s,v=q[:,3],q[:,4]
 lecturas=[]
 for ss,centro in zip(secciones,nucleos):
  mask=(abs(s-ss)<4.5)&(q[:,8]==2)
  ds=s[mask][None,:]-ss
  dv=v[mask][None,:]-offsets[:,None]
  w=np.exp(-.5*((ds/1.3)**2+(dv/.39)**2))
  z=w.sum(1)
  prob=w@(q[mask,6]<lim)/(z+1.e-16)
  ok=(prob>=.60)&(z>=2.65)
  i=np.argmin(abs(offsets-centro))
  if not ok[i]:
   lecturas.append([np.nan,np.nan]);continue
  lo=hi=i
  while lo>0 and ok[lo-1]:lo-=1
  while hi<len(ok)-1 and ok[hi+1]:hi+=1
  lecturas.append([offsets[lo],offsets[hi]])
 brutos=np.array(lecturas)
 a=brutos.copy()
 for i in [0,1]:
  m=np.isfinite(a[:,i])
  a[:,i]=np.interp(secciones,secciones[m],a[m,i])
  a[:,i]=median_filter(a[:,i],size=5,mode='nearest')
 # No convertir en asfalto las dos lagunas de visibilidad junto al murete.
 # El extremo del polígono se limita mediante las dos secciones externas.
 for x0,x1 in [(54.,64.),(64.,73.)]:
  i,j=np.searchsorted(secciones,[x0,x1])
  a[i:j+1,1]=np.minimum(a[i:j+1,1],np.linspace(a[i,1],a[j,1],j-i+1))
 return a,brutos
def mascara(perfil,cat,firm):
 r,l=[xy(secciones,v)for v in perfil.T]
 p=Polygon(np.vstack([r,l[::-1]])).buffer(0)
 g=p.simplify(.072,preserve_topology=True).difference(cat.buffer(.125,join_style='mitre')).difference(firm.buffer(.018,join_style='mitre'))
 if g.geom_type=='MultiPolygon':g=max(g.geoms,key=lambda m:m.area)
 assert g.is_valid and not g.interiors
 return orient(g,1)
def red(a,i=4):return float(round(a,i))
def percentiles(a):
 if not len(a):return {}
 return dict(n=int(len(a)),p10=red(np.percentile(a,10)),p50=red(np.median(a)),p90=red(np.percentile(a,90)))
def estadistica(q,mask,grises):
 return dict(intensidad=percentiles(q[mask,6]),gris23=percentiles(grises[0][mask]),gris25=percentiles(grises[1][mask]),bajo_umbral=int(np.sum(q[mask,6]<umbral)),clase2=int(np.sum(q[mask,8]==2)))
def escribir(nombre,d):
 (carpeta/nombre).write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf8')
def datos(p,id,tono,fade,fuente):
 v=[[red(a,6),red(b,6)]for a,b in p.exterior.coords[:-1]]
 return dict(id=id,tipo=tono,puntos=v,borde_difuso=v+[v[0]],desvanecer=fade,azimut=0,superficie_m2=red(Polygon(v).area),fuente=fuente,estado='Tono estimado. No fija gálibos ni anchura de calzada. Sin juntas ni señalización deducida.')
def lateral(q,perfil,g,cat,firm,grises):
 s,v=q[:,3:5].T
 m=(secciones>=20)&(secciones<=44)
 a=secciones[m]
 alto=(q[:,8]==2)&(v>1.4)&(v<4.25)&(q[:,6]>=umbral)
 def estimar(usables):
  apoyo=[];n=[]
  for t in a:
   zz=v[alto&usables&(abs(s-t)<1.5)]
   apoyo.append(np.percentile(zz,90)+.08)
   n.append(len(zz))
  borde=median_filter(apoyo,size=3,mode='nearest')
  p=Polygon(np.vstack([xy(a,perfil[m,1]-.16),xy(a,borde)[::-1]])).buffer(0)
  pa=p.simplify(.064).difference(g.buffer(.012,join_style='mitre')).difference(cat.buffer(.125,join_style='mitre')).difference(firm.buffer(.018,join_style='mitre'))
  assert pa.geom_type=='Polygon' and not pa.interiors
  return orient(pa,1),min(n)
 pa,n=estimar(s==s)
 sb=datos(pa,'BA02','tono_intermedio',.28,'Barbacana, izquierda hacia el Azogue. Contraste de la intensidad LiDAR del 13/09/2025 con las dos ortofotos. No atribuir el material de las puertas a esta franja.')
 escribir('BA02.json',sb)
 pa=Polygon(sb['puntos'])
 assert pa.distance(cat)>.1249 and pa.distance(firm)>.0179 and pa.distance(g)>.0119
 dentro=contains_xy(pa,*q[:,:2].T)
 nucleo=contains_xy(pa.buffer(-sb['desvanecer']),*q[:,:2].T)
 val=np.zeros(len(q),bool)
 for i in range(5):
  corte=(np.floor(s).astype(int)%5)==i
  excluido,_=estimar(~corte)
  val|=corte&contains_xy(excluido,*q[:,:2].T)
 return dict(area_m2=red(pa.area),vertices=len(sb['puntos']),ecos_minimos=n,distancia_a_BA01_m=red(pa.distance(g)),solapes_m2=red(pa.intersection(g.union(cat).union(firm)).area,8),
  total=estadistica(q,dentro,grises),nucleo=estadistica(q,nucleo,grises),reservas_borde_exterior=estadistica(q,val,grises))
def medir(q,meta):
 cat,firm=limites()
 grises=[orto(o,*q[:,:2].T)for o in ortos]
 s,v=q[:,3:5].T
 perfil,bruto=derivar(q)
 g=mascara(perfil,cat,firm)
 sg=datos(g,'BA01','calzada',.58,'OSM 32451172, surface=asphalt. Núcleo de baja intensidad en el LiDAR del 13/09/2025. Estimación independiente de las bandas de portal B01, B03, B04 y B08.')
 escribir('BA01.json',sg)
 g=Polygon(sg['puntos'])
 assert g.distance(cat)>.1249 and g.distance(firm)>.0179
 claro=lateral(q,perfil,g,cat,firm,grises)
 # El borde hasta la fachada y la sombra de las cornisas no se usan como
 # referencia. El contraste longitudinal se mide en dos ventanillas fijas.
 zona=(s>=20)&(s<44)&(q[:,8]==2)
 a=zona&(v>=-.2)&(v<.9)
 b=zona&(v>=1.9)&(v<3.0)
 contraste=dict(centro=estadistica(q,a,grises),franja_izquierda=estadistica(q,b,grises))
 deltas=[]
 for inicio in range(20,44,2):
  m=(s>=inicio)&(s<inicio+2)
  ds=[red(np.median(z[m&b])-np.median(z[m&a]),2)if np.any(m&b)and np.any(m&a) else None for z in [q[:,6],*grises]]
  deltas.append([inicio,*ds])
 contraste['diferencias_por_2m_S_I_gris23_gris25']=deltas
 contraste['mayor_en_izquierda_de_12']=[int(np.sum(np.array(deltas)[:,j]>0))for j in [1,2,3]]
 dentro=contains_xy(g,*q[:,:2].T)
 nucleo=contains_xy(g.buffer(-sg['desvanecer']),*q[:,:2].T)
 secciones_utiles=np.sum(np.isfinite(bruto[:,0]))
 controles=[]
 for um in [5400,umbral,6500]:
  pa,_=derivar(q,um)
  m=mascara(pa,cat,firm)
  controles.append(dict(corte=um,superficie_m2=red(m.area),jaccard=red(g.intersection(m).area/g.union(m).area)))
 # Muestras de la misma pasada. Se omiten secciones completas de 1 m
 # alternadas cada cinco. El criterio y las semillas usan la escena entera.
 fases=np.floor(s).astype(int)%5
 val=np.zeros(len(q),bool)
 zonas=[]
 desplazamientos=[]
 for i in range(5):
  corte=fases==i
  cur,br=derivar(q[~corte])
  m=mascara(cur,cat,firm)
  mask=corte&contains_xy(m.buffer(-sg['desvanecer']),*q[:,:2].T)
  val|=mask
  desviacion=np.abs(cur[i==secciones%5]-perfil[i==secciones%5]).ravel()
  desplazamientos.extend(desviacion)
  zonas.append(dict(fase=i,area_m2=red(m.area),controles=int(mask.sum()),debil=int(np.sum(q[mask,6]<umbral)),sin_nucleo=int(np.sum(~np.isfinite(br[:,0])))))
 informe=dict(datos=meta,eje={k:v for k,v in way.items() if k!='xy'},longitud_eje_m=red(S[-1]),semillas=semillas,
  proyeccion='s en m sobre spline cúbica solo de análisis. v positivo a la izquierda al ir hacia el Azogue. Los dos PNOA tienen 25 cm por píxel. La muestra gris es bilineal en el centro de píxel. Una cubierta desplazada en la foto puede tapar el suelo.',
  firmas={p.name:sha(p)for p in ortos+[huellas,previos,base/'Nube/suelo2025.json',carpeta/'BA01.json',carpeta/'BA02.json']},
  referencias='© OpenStreetMap contributors · ODbL 1.0. DGC 40227. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. PNOA MA 2023 y OrtoExpeditaLIDAR 2025 © IGN.',
  filtro=dict(altura_absoluta_m=.09,retornos=int(len(q)),clase2=int(np.sum(q[:,8]==2)),pasadas=np.unique(q[:,7]).astype(int).tolist(),umbral=umbral,peso_minimo=2.65,fraccion_minima=.60,sigma_s_v_m=[1.30,.39]),
  secciones=int(len(perfil)),secciones_con_nucleo=int(secciones_utiles),
  BA01=dict(area_m2=red(g.area),vertices=len(sg['puntos']),minimo_a_huella_m=red(g.distance(cat)),minimo_a_otros_panos_m=red(g.distance(firm)),solapes_m2=red(g.intersection(cat.union(firm)).area,8),total=estadistica(q,dentro,grises),nucleo=estadistica(q,nucleo,grises)),
  BA02=claro,contraste=contraste,sensibilidad=controles,
  validacion_interna=dict(reservas=zonas,omitidos=estadistica(q,val,grises),cambio_bordes_m=percentiles(desplazamientos)))
 escribir('Contraste.json',informe)
 with open(carpeta/'Secciones.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,delimiter=';')
  w.writerow(['s_m','v_semilla_m','v_der_bruto_m','v_izq_bruto_m','v_der_filtrado_m','v_izq_filtrado_m','E_eje','N_eje'])
  for ss,cc,bb,pp,xy0 in zip(secciones,nucleos,bruto,perfil,xy(secciones,0)):
   w.writerow([red(z)if np.isfinite(z)else ''for z in [ss,cc,*bb,*pp,*(xy0+np.array([437250,4572050]))]])
 print(g.geom_type,sg['superficie_m2'],len(sg['puntos']),secciones_utiles,controles)
 print(contraste['mayor_en_izquierda_de_12'],informe['validacion_interna']['omitidos'])
if __name__=='__main__':medir(*abrir(sys.argv[1]))
