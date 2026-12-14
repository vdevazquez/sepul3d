"""Genera el cuaderno móvil sin conexión y los puntos de reconocimiento.
Se necesita Python con pyproj y GDAL en la ruta. Los datos de origen se leen en local.
Las cifras son referencias de mapa redondeadas, ajenas a medidas de obra.
"""
from pathlib import Path
from math import hypot, atan2, degrees
from pyproj import Transformer, Geod
import csv, json, base64, subprocess, tempfile
p=Path(__file__).resolve().parent
base=p.parents[1]
def leer(f):return json.loads(Path(f).read_text('utf8'))
def guardar(f,t):(p/f).write_text(t,'utf8')
def escribir(f,d):guardar(f,json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def jpg(f):
 # Ventana de la orto georreferenciada. El origen UTM local se proyecta en el píxel (304,228).
 with tempfile.TemporaryDirectory() as td:
  q=Path(td)/'ventana.jpg'
  subprocess.run(['gdal_translate','-q','-of','JPEG','-co','QUALITY=97','-srcwin','596','672','440','272',str(f),str(q)],check=True)
  return 'data:image/jpeg;base64,'+base64.b64encode(q.read_bytes()).decode('ascii')
os=leer(p/'Evolucion_OSM.json')
vias=leer(base/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
eje=next(v[2][::-1] for v in vias if int(v[-1])==os['eje'])
geo=Geod(ellps='GRS80')
wgs=Transformer.from_crs(25830,4326,always_xy=True).transform
utm=Transformer.from_crs(4326,25830,always_xy=True).transform
def gps(x,y):return wgs(437250+x,4572050+y)
def xy(lon,lat):
 X,Y=utm(lon,lat);return X-437250,Y-4572050
def diff(a,b):return [i-j for i,j in zip(a,b)]
def dist(a,b):return hypot(*diff(a,b))
def lerp(a,b,u):return a+(b-a)*u
def inter(a,b,u):return [lerp(i,j,u) for i,j in zip(a,b)]
def escala(g):
 a=xy(g[0]+1e-5,g[1]); b=xy(g[0]-1e-5,g[1])
 c=xy(g[0],g[1]+1e-5); d=xy(g[0],g[1]-1e-5)
 return [[(a[i]-b[i])/2e-5,(c[i]-d[i])/2e-5] for i in [0,1]]
ori=[-20,21]
g=gps(*ori);mat=escala(g)
def aprox(ll):return [ori[i]+sum(j*k for j,k in zip(diff(ll,g),a)) for i,a in enumerate(mat)]
err=max(dist([x,y],aprox(gps(x,y))) for x in range(-76,35) for y in range(-11,58))
nodo_err=max(dist(a,xy(o['lon'],o['lat'])) for a,o in zip(eje,os['nodos_en_subida']))
assert err<.003 and nodo_err<.008
pk=[0]
for a,b in zip(eje,eje[1:]):pk.append(pk[-1]+dist(a,b))
def proyectar(pt):
 candidatos=[]
 for s,a,b in zip(pk,eje,eje[1:]):
  l=dist(a,b); d=max(0,min(sum(x*y for x,y in zip(diff(pt,a),diff(b,a)))/l,l))
  candidatos.append((dist(pt,inter(a,b,d/l)),s+d))
 return min(candidatos)
muestras=[]
with (p.parent/'Nube/Subida.csv').open() as f:
 for r in csv.DictReader(f,delimiter=';'):
  d,s=proyectar([float(r['E'])-437250,float(r['N'])-4572050])
  assert d<.001
  muestras.append([round(s,4),float(r['ensayo2025']),float(r['distancia_clase2_m'])])
def perfil(s):
 for a,b in zip(muestras,muestras[1:]):
  if s<=b[0]+.0001:return lerp(a[1],b[1],(s-a[0])/(b[0]-a[0]))
 raise ValueError(s)
def punto(i,s):
 P=inter(eje[i],eje[i+1],(s-pk[i])/(pk[i+1]-pk[i]))
 lon,lat=gps(*P)
 return dict(s=round(s,3),x=round(P[0],3),y=round(P[1],3),z=round(perfil(s),3),lat=round(lat,7),lon=round(lon,7))
def az(a,b):
 up,down,len_m=geo.inv(*gps(*a),*gps(*b))
 return [round(up%360,2),round(down%360,2)]
hitos=[
 ('Teatro Bretón','Cruce con la calle del Conde de Sepúlveda. Sitúa el inicio por el frente del teatro. Observa el hueco lateral desde la vía pública.'),
 ('Primer giro','El eje gira hacia el noroeste. Fotografía una junta o esquina que permita repetir el corte en la vuelta.'),
 ('Plaza Eulogio Horcajo','Encuentro de la plaza con la Subida. Localiza la casa con dos balcones. Documenta el encuentro del pavimento y el muro.'),
 ('Codo hacia el oeste','Se abre el giro a la izquierda según se asciende. Comprueba el pretil, el árbol y el cuerpo de cubierta a cuatro aguas.'),
 ('Segundo giro','El eje deja la alineación oeste y vuelve al noroeste. Fija el cambio mediante un borde reconocible.'),
 ('Encuentro superior','Cruce con el recorrido peatonal superior. Documenta la transición y la bifurcación. La guía termina en el cruce.')]
objetivos=[
 'Fotografía el arranque desde Conde y de frente al teatro. Registra el primer y el último borde reconocible, los huecos, el firme y el drenaje. Evita entrar en el vano lateral.',
 'Toma el cambio de dirección desde ambos extremos. Comprueba si hay grifo, rampas, peldaños o una franja lisa. Mide los cambios de sección junto a la fachada.',
 'Sigue el pretil con tomas solapadas. Mide su ancho y altura por el interior. Registra si existe pasamanos, la franja central, el canal lateral, el poste, los cables y el farol.',
 'Encuadra el giro completo y el pie del árbol. Documenta los dos bordes de la calle, el primer y el último resalto, las juntas y las posibles mesetas.',
 'Recoge el remate de la subida desde abajo y desde el cruce. Fotografía de perfil los últimos metros y ambos lados. Comprueba si hay dos niveles y dónde se separan.']
extras=[[4,12,19],[27,31],[38,43,47],[54,61,67],[75,82,87.75,90]]
nom='ABCDEF'
estaciones=[];tramos=[];orden=[]
for i,(lugar,detalle) in enumerate(hitos):
 P=punto(min(i,4),pk[i]); P.update(letra=nom[i],titulo=lugar,detalle=detalle,nodo=os['nodos_en_subida'][i]['id'])
 if i<5:P.update(subida=az(eje[i],eje[i+1])[0])
 if i>0:P.update(bajada=az(eje[i-1],eje[i])[1])
 estaciones.append(P);orden.append(P)
 if i==5:break
 up,dn=az(eje[i],eje[i+1])
 tramos.append(dict(id=nom[i:i+2],inicio=nom[i],fin=nom[i+1],longitud=round(pk[i+1]-pk[i],3),subida=up,bajada=dn,objetivo=objetivos[i],desnivel=round(perfil(pk[i+1])-perfil(pk[i]),3)))
 for n,s in enumerate(extras[i]):
  Q=punto(i,s)
  Q.update(letra=nom[i:i+2]+str(n+1),subida=up,bajada=dn,titulo='Vista intermedia',detalle=objetivos[i]);orden.append(Q)
credit='Obras derivadas de PNOA MA 2023, ortoimágenes expeditas PNOA LiDAR 2025 y LiDAR-PNOA-cob3 2022–2025. IGN · CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Eje y nodos © colaboradores de OpenStreetMap · ODbL 1.0 · www.openstreetmap.org/copyright.'
datos=dict(identificador='Sepulveda-292662915-v6-campo1',credito=credit,estaciones=estaciones,tramos=tramos,tomas=orden,perfil=muestras,gps=dict(origen=ori,lonlat=g,matriz=mat,error_local_max_m=round(err,7)),eje_error_redondeo_max_m=round(nodo_err,6),licencia='https://opendatacommons.org/licenses/odbl/1-0/',sistema='ETRS89 / UTM 30N. X + 437250, Y + 4572050 m. Cota de malla estimada en metros. Latitud y longitud WGS84. Rumbos al norte verdadero en grados. Distancias en planta.',procedencia_historica='https://www.openstreetmap.org/way/292662915/history/3')
escribir('Estaciones.json',datos)
with (p/'Tomas.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';')
 w.writerow(['toma','nodo_OSM','distancia_planta_m','E_EPSG25830','N_EPSG25830','latitud','longitud','cota_malla_m','rumbo_verdadero_subida_grados','rumbo_verdadero_bajada_grados','hito','objetivo','autoria'])
 for u in orden:
  w.writerow([u['letra'],u.get('nodo',''),u['s'],round(437250+u['x'],3),round(4572050+u['y'],3),u['lat'],u['lon'],u['z'],u.get('subida',''),u.get('bajada',''),u['titulo'],u['detalle'],credit])
print(f'{len(orden)} referencias. Error de redondeo de los nodos {nodo_err:.5f} m. Transformación GPS local {err:.6f} m. {pk[-1]:.5f} m en planta.')
if (p/'campo.plantilla').exists():
 html=(p/'campo.plantilla').read_text('utf8')
 html=html.replace('@@DATOS@@',json.dumps(datos,ensure_ascii=False,separators=(',',':'))).replace('@@2023@@',jpg(p.parent/'Referencias/IGN/PNOA_2023_07_25cm.jpg')).replace('@@2025@@',jpg(p/'PNOA_expedita_2025.jpg'))
 assert '@@' not in html
 guardar('Campo.html',html)
