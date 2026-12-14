"""Cruza el nodo 13980303220 con el mobiliario de ensayo, sin convertirlo en colisión."""
import hashlib,json
from pathlib import Path
from shapely import Point,Polygon
D=Path(__file__).resolve().parent;A=D.parents[2]
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
q=leer(D/'Medidas.json')['papelera'];pt=Point(q['posicion'])
datos=leer(A/'Calles/Atributos_OSM.json')
otros=[]
for item in datos['nodos']:
    if item['id']==q['id']or item['etiquetas'].get('amenity')!='waste_basket':continue
    otros.append((pt.distance(Point(item['xy'][0])),item['id']))
otros.sort()
archivos={}
dist=[]
for path in sorted(A.glob('*/mobiliario*.json')):
    local=path.relative_to(A).as_posix()
    archivos[local]=sha(path)
    for i,f in enumerate(leer(path)):
        anillo=f['puntos']if isinstance(f,dict)else f
        h=Polygon(anillo);d=pt.distance(h)
        nombre=f.get('elemento','') if isinstance(f,dict)else''
        dist.append((round(float(d),4),local,i,nombre))
dist.sort()
altas=[r for r in dist if 'merlones' in r[1]]
calle=[r for r in dist if r not in altas]
res=dict(nodo=q['id'],fecha_edicion=q['alta'],XY=q['posicion'],z_provision_m=q['z_sobre_perfil_m'],fuente='© OpenStreetMap contributors · ODbL 1.0. Ver Medidas.json.',
        ficheros_de_colision=archivos,total_contornos=len(dist),otros_nodos_de_papelera=otros[:4],
        campos=['Distancia XY en m','Archivo desde Arte','Índice en la lista desde cero','Descripción si procede'],
        primeros_cinco_sin_coronacion=calle[:5],coronacion_mas_proxima=altas[:1],
        contornos_sin_coronacion_a_dos_m=sum(r[0]<=2 for r in calle),
        limite='Se descartan duplicidades inmediatas con los contornos a ras de calle. La posición cartográfica queda sobre la pendiente y la forma y altura del objeto no están confirmadas. Pendiente de visita.')
(D/'Papelera.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(len(dist),calle[0],altas[:1],otros[:2])
