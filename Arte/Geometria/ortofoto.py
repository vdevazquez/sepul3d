"""Registro manual de cobertura visible sobre PNOA MA julio de 2023, recorte de 25 cm.
La corona proyectada puede ocultar varias plantas. No se estiman alturas ni especie.
Las unidades se reducen deliberadamente a la resolución de la imagen o más gruesa.
"""
from pathlib import Path
import math,csv,sys,json
from shapely import Polygon, Point, LineString
from shapely.affinity import scale, rotate
root=Path(__file__).parent.resolve()
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root.parents[1]/'BaseOriginal'
def load(p):return json.loads(Path(p).read_text(encoding="utf-8"))
P=load(src/'Base_Sepulveda/Volumenes_Catastro.json')
V=[Polygon(t[0],t[1:]) for f,t in P]
S=load(root.parents[1]/'PrototipoWeb/lugares.json')
R={a[-1]:a[2] for a in load(src/'Base_Sepulveda/Calles_OSM.json')}
tracks=[LineString(R['292739224']+R['32451203'][1:]+R['32451172'][1:]+R['31729919'][1:6]),LineString(R['292662915'])]
# Centro observado en vistas en pantalla de 1450 × 1030 con ejes UTM locales.
views={'coches':(79,-36,53),'trigo':(26,-42,15),'barbacana':(34,31,15),'jardin':(-15,84,38),'subida':(-21,22,14)}
# sector, píxeles de centro, azimut del eje largo (mod 180), largo y ancho aparentes en píxeles y tono indicativo.
data=[
('coches',608,455,19,213,94,'#e1e3dc','techo claro, franja oscura y alineación de tres turismos'),
('coches',718,528,18,170,89,'#a9b0ba','turismo entre dos vehículos, parcialmente en sombra'),
('coches',847,620,20,236,96,'#ecebed','techo claro y sección oscura transversal'),
('barbacana',343,315,127,114,94,'#557045','copa diferenciada junto al borde claro'),
('jardin',522,203,131,238,183,'#526545','copa en el extremo norte del jardín'),
('jardin',542,468,6,237,157,'#3f5b39','masa verde delimitada por sombras laterales'),
('jardin',767,712,66,317,239,'#41583c','corona meridional de vegetación contigua'),
('trigo',551,251,43,118,107,'#536047','copa en patio visible desde el aire'),
('trigo',1101,674,32,63,59,'#425c43','copa circular pequeña'),
('trigo',1094,772,78,129,99,'#41543d','copa al sur del módulo circular'),
('subida',830,649,20,141,100,'#395444','copa de borde verde junto a la curva'),
('subida',796,167,10,71,55,'#566c44','mancha verde singular al norte del eje'),
('subida',307,801,171,91,85,'#415a40','copa redondeada al sur del eje'),
('subida',553,141,29,100,84,'#5a6547','corona sobre terreno abierto'),
('subida',714,115,131,103,86,'#4e6147','corona en sombra parcial')]
def quarter(q):return round(q*4)/4
all=[];review=[]
for i,(view,u,v,bearing,l,w,color,detail) in enumerate(data):
    cx,cy,k=views[view]
    x,y=quarter(cx+(u-725)/k),quarter(cy-(v-515)/k)
    L,W=quarter(l/k),quarter(w/k)
    veh=view=='coches'
    t='vehiculo' if veh else 'copa'
    uid='P23-'+('V' if veh else 'C')+str(i+1).zfill(2)
    if veh:
        mask=Polygon([(x+a*W/2,y+b*L/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    else:mask=scale(Point(x,y).buffer(1),W/2,L/2)
    mask=rotate(mask,-bearing,origin=(x,y))
    huellas=[f'Parte_{j:04d}' for j,g in enumerate(V) if g.intersects(mask)]
    atr=[name for name,pt in S.items() if mask.distance(Point(pt))<1.0]
    eje=min(mask.distance(g) for g in tracks)
    centro=any(g.contains(Point(x,y)) for g in V)
    active=not(centro or atr or eje<.66 or (veh and huellas))
    source='IGN · PNOA MA · julio 2023 · 0,25 m · CC BY 4.0 scne.es'
    all.append(dict(id=uid,tipo=t,x=x,y=y,azimut=bearing,largo=L,ancho=W,color=color,fuente=source,conflicto=not active,huellas=huellas,actores=atr))
    review.append([uid,t,900+x*4,900-y*4,x,y,bearing,L,W,color,detail,'no' if not active else 'sí',','.join(huellas),','.join(atr),round(eje,2),source])
print(json.dumps(all,ensure_ascii=False,indent=1))
(root/'objetos_pnoa.json').write_text(json.dumps(all,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
with (root/'Lectura_PNOA.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';')
    w.writerow(['id','tipo_aparente','u_px_desde_borde_O','v_px_desde_borde_N','x_local','y_local','azimut_deg','largo_m','ancho_m','tono_orientativo','indicio','mostrar_en_prueba','huellas_solapadas','actores_proximos','margen_ejes_piloto_m','fuente'])
    w.writerows(review)
