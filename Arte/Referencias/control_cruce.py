"""Contraste de las dos casas en el cruce ante el Museo. Python, SciPy, NumPy y Shapely 2.
La reserva vuelve a ajustar la envolvente omitiendo el 20 % de los puntos. Es del mismo vuelo.
"""
from pathlib import Path
import json,csv,sys
import numpy as np
from shapely import contains_xy,polygons,union_all
from shapely.geometry import Polygon
from techo_cruce import cargar,superficie
from geometria_control import triangulos,corte_vertical,distancia_superficie,resumen

raiz=Path(__file__).resolve().parent
geom=raiz.parent/'Geometria'
def leer(p):return json.loads(p.read_text(encoding='utf-8'))
def proyeccion(t):
    p=t[:,:,:2]
    area=np.abs(np.linalg.det(p[:,1:,:]-p[:,0:1,:]))
    return union_all(polygons(p[area>1e-8]),grid_size=.003)
data=cargar(Path(sys.argv[1]))
P=leer(Path(sys.argv[2])/'Base_Sepulveda/Volumenes_Catastro.json')
mapa=leer(raiz/'Cruce_ensayo.json')
malla,digest=triangulos('Cruce')
assert np.isfinite(malla).all() and len(malla)==mapa['malla']['triangulos'] and len(malla)<35000
casas=mapa['sustituye_visual'];activos=[]
for f in sorted(raiz.parent.glob('*/*_ensayo.json')):
    if f.name=='Cruce_ensayo.json':continue
    datos=leer(f)
    if not isinstance(datos,dict):continue
    usados=datos.get('sustituye_visual',[])+datos.get('sobre_parte',[])
    assert set(casas).isdisjoint(usados),(f,usados)
    if usados:activos.append(f.stem)
assert set(casas).isdisjoint(leer(geom/'Techos/partes.json'))
lista=leer(raiz/'Techo_cruce.json')
g=np.asarray(leer(raiz.parent/'Nube'/'suelo2025.json'))
x,y=np.meshgrid(np.arange(-54.,-21.9,.50),np.arange(84.,124.01,.50))
suelo=np.c_[x.ravel(),y.ravel(),g[((152.5-y)*2).astype(int),((152.5+x)*2).astype(int)].ravel()]
reserva=((np.rint(data[:,0]*100).astype(int)*17+np.rint(data[:,1]*100).astype(int)*31)%5)==0
info={'modelo':'Cruce','sha256':digest,'triangulos':len(malla),'partes':{},'otros_contratos_sin_solape_de_id':activos}
contenido=[]
for id in casas:
    poly=Polygon(P[id][1][0],P[id][1][1:])
    xy=data[:,:2]
    d=data[contains_xy(poly.buffer(-.4),*xy.T)]
    pts=d[d[:,3]==6,:3]
    ez=corte_vertical(malla,pts[:,:2])-pts[:,2]
    dist=distancia_superficie(malla,pts)
    assert np.isfinite(ez).all()
    zmin,zmax=lista[str(id)]['ventana_z']
    admisible=(data[:,2]>=zmin)&(data[:,2]<zmax)
    retenidos=data[reserva&admisible&contains_xy(poly.buffer(-.4),*xy.T)]
    alt=superficie(P,id,data[~reserva])
    puntos=np.asarray(alt['puntos']);faces=np.asarray(alt['tri'])
    techo=puntos[faces]
    err_reserva=corte_vertical(techo,retenidos[:,:2])-retenidos[:,2]
    bajo=suelo[contains_xy(poly,*suelo[:,:2].T)]
    dif=bajo[:,2]-corte_vertical(malla,bajo[:,:2])
    assert np.isfinite(dif).all() and np.isfinite(err_reserva).all()
    info['partes'][id]={
        'GLB_clase_6':{'vertical':resumen(ez),'espacial_3D':resumen(dist)},
        'reserva_de_reajuste_banda_alta':resumen(err_reserva),
        'reserva_clase6':resumen(err_reserva[retenidos[:,3]==6]),
        'suelo_frente_a_cubierta':{'nodos_50cm_interiores':len(bajo),'sobresalen_mas_2cm':int(sum(dif>.02)),
        'sobresalen_mas_20cm':int(sum(dif>.20)),'exceso_maximo_m':round(float(max(0,max(dif))),3),
        'donde':bajo[np.argmax(dif),:2].tolist() if max(dif)>0 else None}}
    print(id,info['partes'][id])
    contenido.append((id,poly,retenidos,err_reserva,bajo,dif))
planta=proyeccion(malla)
info['planta_GLB']={}
for nombre,f in [('Santos',geom/'Santos_ensayo.glb'),('Museo',raiz/'Museo_ensayo.glb'),
    ('Azogue',geom/'Azogue_ensayo.glb'),('Teatro',raiz.parent/'Subida/Teatro_ensayo.glb'),
    ('Techos',geom/'Techos/Casco_2025.glb')]:
    ot,d=triangulos(f)
    otra=proyeccion(ot)
    info['planta_GLB'][nombre]={'sha256':d,'separacion_m':round(planta.distance(otra),3),
        'area_comun_m2':round(planta.intersection(otra).area,4)}
    print(nombre,info['planta_GLB'][nombre]['separacion_m'])
with (raiz/'Direcciones.csv').open(encoding='utf-8-sig',newline='') as f:
    numero=next(r for r in csv.DictReader(f,delimiter=';') if r['numero']=='1' and r['via_DGC']=='CL SANTOS JUSTO Y PASTOR')
a,b=map(np.asarray,P[566][1][0][2:4])
v=(a-b)/np.linalg.norm(a-b)
ad=np.array([float(numero['X_local']),float(numero['Y_local'])])
eje=np.asarray(mapa['eje_portada_ensayo'])
info['portada_0566']={'eje_modelo':eje.tolist(),'direccion_DGC':ad.tolist(),
  'separacion_m':round(float(np.linalg.norm(eje-ad)),3),
  'desplazamiento_longitudinal_m':round(float((ad-eje)@v),3),
  'lectura':'La entrada DGC se aleja del centro de la cornisa observada. Se requiere comprobación al pie.'}
print(info['portada_0566'])
(raiz/'Control_cruce.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
