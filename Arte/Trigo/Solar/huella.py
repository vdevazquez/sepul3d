"""Parte cubierta y vaciado de la referencia 0543 según el modelo de 2025.
Requiere Shapely 2.1. Polígonos en metros, ETRS89 UTM 30 N.
"""
from pathlib import Path
import json
from shapely import Polygon,union_all,set_precision
ruta=Path(__file__).resolve().parent
town=ruta.parents[2]
datos=json.loads((town/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json').read_text())
tejados=json.loads((ruta.parent/'cubiertas.json').read_text())
pol=Polygon(*datos[543][1])
def proyeccion(id):
 d=tejados[id]
 return union_all([Polygon([d['puntos'][i][:2] for i in t]) for t in d['tri']],grid_size=1e-5)
def recorte():
 cub=union_all([proyeccion(k) for k in ['Medianera45','Fondo5']],grid_size=1e-5)
 corte=set_precision(pol,1e-5).difference(cub)
 partes=[corte] if corte.geom_type=='Polygon' else sorted(corte.geoms,key=lambda t:t.area,reverse=True)
 assert sum(q.area for q in partes[1:])<.0001
 limpio=partes[0].simplify(.0001)
 assert limpio.is_valid and not limpio.interiors
 return limpio
abierto=recorte()
if __name__=='__main__':
 d={'parte':543,'origen':[437250,4572050,900],'epsg':25830,'local_xy':list(abierto.exterior.coords)[:-1],
    'huella_m2':round(pol.area,6),'sin_cubierta_m2':round(abierto.area,6),
    'cambio':'Solo oclusión ambiental del ensayo. Conserva todas las colisiones, la referencia y el perímetro del Catastro. Sin atribuir causa ni uso al cambio.',
    'fuente':'Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es · Dirección General del Catastro 40227'}
 (ruta/'abierto.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
 print(d['local_xy'],d['sin_cubierta_m2'],d['huella_m2'])
