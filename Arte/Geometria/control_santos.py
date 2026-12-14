"""Comprobación de apoyos del mobiliario y muro a ambos lados de la puerta. Nube ya recortada."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from shapely import contains_xy,Polygon,LineString,union_all
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
data=np.load(sys.argv[1])
x,y,z,c=[data[k]for k in 'xyzc']
idx=(y>69)&(y<105)&(x>-18)&(x<8)
x,y,z,c=[v[idx]for v in [x,y,z,c]]
base=root.parents[1]/'BaseOriginal/Base_Sepulveda'
P=read(base/'Volumenes_Catastro.json')
osm=LineString(next(u[2]for u in read(base/'Calles_OSM.json')if u[-1]=='31729919'))
obs=read(root/'mobiliario_santos.json')
polys=[Polygon(q['puntos'])for q in obs]
assert all(p.is_valid and p.area>0 and p.convex_hull.area-p.area<1e-6 for p in polys)
def stat(p,n):
    mask=contains_xy(p,x,y)
    ground=mask&(c==2)
    roof=mask&(c==6)
    return dict(tipo=n,area_m2=round(p.area,4),distancia_eje_OSM_m=round(p.distance(osm),4),
       ecos=int(mask.sum()),suelo=int(ground.sum()),edificio=int(roof.sum()),
       z_local_edificio_p05_p50_p95_m=np.round(np.percentile(z[roof],[5,50,95]),3).tolist() if roof.any()else None)
out=[stat(p,q['elemento'])for p,q in zip(polys,obs)]
wall=union_all(polys[5:])
others=[Polygon(ps[0],ps[1:]) for i,(floors,ps) in enumerate(P) if i!=591]
overlap=sum(p.area for p in polys)-union_all(polys).area
assert abs(overlap)<1e-6
report={'nube_sha256':hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),'unidad':'metros locales Blender',
    'poligonos':out,'solape_entre_poligonos_m2':round(overlap,7),
    'muro':stat(wall,'tramo de arranque y zócalo de ensayo'),
    'solape_muro_en_otros_edificios_m2':round(sum(wall.intersection(p).area for p in others if wall.intersects(p)),6),
    'nota':'La ausencia de suelo en la proyección no demuestra por sí sola el trazado de un muro. El perímetro visible se aproxima mediante los ecos en altura, la ortofoto y las fotografías. La clasificación de los retornos puede ser imperfecta.'}
print(json.dumps(report,ensure_ascii=False,indent=2))
(root/'control_santos_mobiliario.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
