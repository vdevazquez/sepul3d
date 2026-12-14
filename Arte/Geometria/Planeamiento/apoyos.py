"""Contraste complementario del PECH con huellas DGC y el LiDAR PNOA de 2025.
Sin argumentos usa los centímetros incluidos en Arte/Nube. Pasar la nube NPZ de
Nube/recortar.py para repetir las medidas con la precisión del fichero de vuelo.
Requiere Python, NumPy y Shapely 2. Ninguna escritura fuera de Planeamiento.
"""
import json
import hashlib
from pathlib import Path
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon
import sys

out=Path(__file__).resolve().parent
geom=out.parent
src=geom.parents[1]/'BaseOriginal'/'Base_Sepulveda'
nube=geom.parent/'Nube'
read=lambda p: json.loads(p.read_text(encoding="utf-8"))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
original=read(src/'Volumenes_Catastro.json')
def polygon(k):
    rings=original[k][1]
    return Polygon(rings[0],rings[1:])

def lidar():
    if len(sys.argv)>1:
        f=Path(sys.argv[1])
        d=np.load(f)
        return 'vuelo',f,[d[k].astype(float) for k in 'xyzc']
    f=nube/'puntos.xyzc'
    buf=f.read_bytes()
    n=len(buf)//10
    assert len(buf)==10*n
    xyz=np.frombuffer(buf,count=n*3,dtype='<i2').reshape(3,n).astype(float).cumsum(axis=1)/100
    c=np.frombuffer(buf,offset=9*n,dtype='u1')
    return 'cm',f,[*xyz,c]

source,f,(x,y,z,c)=lidar()
def summary(k,erosion):
    q=polygon(k).buffer(-erosion)
    mask=contains_xy(q,x,y)
    h=z[mask]
    return {'retiro_m':erosion,'area_m2':round(q.area,4),
            'retornos':len(h),'suelo':int(np.sum(c[mask]==2)),'edificio':int(np.sum(c[mask]==6)),
            'Z_local_p05_50_95_m':np.percentile(h,[5,50,95]).round(3).tolist() if len(h) else []}
groups={str(i):[summary(i,d) for d in (0,.4,1) if not polygon(i).buffer(-d).is_empty]
        for i in [541,543,544,545,583,587,588,589,590,591,813]}
# Convenio exacto de superficie.py. El vector lateral positivo apunta al sur.
a=np.array([5.81,73.61])
b=np.array([-3.83,76.62])
t=(b-a)/np.linalg.norm(b-a)
n=np.array([-t[1],t[0]])
points=np.stack([x,y],axis=-1)
d=(points-a)@t
w=(points-a)@n
ground=c==2
building=contains_xy(polygon(591),x,y)
ground_part=ground & building
box=Polygon(read(geom/'control_paso.json')['caja'])
in_box=ground & contains_xy(box,x,y)
start,end=1.48,8.05
center,radius=1.13,1.05
interval=(d>=start)&(d<=end)&(np.abs(w-center)<=radius)
sel=interval&ground
sort=np.argsort(d[sel])
samples=np.stack([d[sel],w[sel],z[sel]],axis=1)[sort]
delta=np.diff(samples[:,0])
idx=int(np.argmax(delta))
L,R=samples[idx:idx+2,0]
def span(values):
    return [round(float(t),5) for t in (values.min(),values.max())]
assert (int(ground_part.sum()),int(in_box.sum()),int(sel.sum()))==(21,14,7)
assert 6.03<R-L<6.04
assert all(v['edificio']==0 for v in groups['543'] if v['retiro_m']==1)
assert all(groups[str(i)][0]['suelo']==0 for i in [587,588,589])
assert not np.any((d>L)&(d<R)&interval&ground)
control={'sistema':'EPSG:25830 trasladado. Metros desde E 437250, N 4572050, cota 900.',
    'creditos':'Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. IGN. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. DGC INSPIRE Edificios 40227, información derivada sin carácter oficial. © colaboradores de OpenStreetMap ODbL.',
    'toma':'13/09/2025','fuente':source,
    'precision':'centímetros del visor empaquetado' if source=='cm' else 'recorte NPZ directo de los dos LAZ',
    'sha256':{'entrada':digest(f),'volumenes':digest(src/'Volumenes_Catastro.json'),'caja':digest(geom/'control_paso.json')},
    'partes':groups,
    'paso':{'origen_abscisas':a.tolist(),'fin_eje':b.tolist(),'OSM':'31729919',
        'banda_transversal_m':[.08,2.18],'referencia_lateral':'positivo hacia el sur sobre la perpendicular a este segmento',
        'interpolacion_nominal_m':[start,end],'longitud_nominal_m':round(end-start,2),
        'suelo_en_huella':int(ground_part.sum()),'abscisas_eco_suelo_en_huella_m':span(d[ground_part]),
        'suelo_en_caja':int(in_box.sum()),'abscisas_eco_suelo_en_caja_m':span(d[in_box]),
        'intervalo_y_banda_suelo':int(sel.sum()),'muestras_s_transversal_Zlocal_m':samples.round(5).tolist(),
        'mayor_intervalo_abierto_sin_suelo_m':[round(float(L),5),round(float(R),5)],
        'longitud_sin_suelo_m':round(float(R-L),5),
        'limite':'Ecos de la clase 2 proyectados a planta. En la boca occidental hay retornos proyectados dentro de la huella. No justifican cotas directas en el centro del paso ni la altura libre. La franja es de laboratorio.'}}
# La cobertura aérea del hueco no es la de la huella completa.
# Se contrasta el presunto cierre con los dos ejes ya visibles en 2015.
door=read(out/'Barbacana6.json')['detalle_F0813']
A,B=map(np.asarray,door['origen_abscisas_desde_hacia_m'])
axis=(B-A)/np.linalg.norm(B-A)
normal=np.array([axis[1],-axis[0]])
u,v=((points-A)@axis,(points-A)@normal)
at_wall=(z>=75.99)&(z<=79.00)
def support(s0,s1,margin):
    m=(u>=s0)&(u<=s1)&(np.abs(v)<=margin)&at_wall
    return {'intervalo_u_m':[round(float(s0),4),round(float(s1),4)],'distancia_al_plano_max_m':margin,
            'n':int(m.sum()),'suelo':int((m&(c==2)).sum()),'edificio':int((m&(c==6)).sum())}
q=door['eje_m']
half=door['ancho_m']/2
control['Barbacana_6']={'id':door['frente'],'origen_abscisas':A.tolist(),'fin_abscisas':B.tolist(),
        'banda_local_Z_m':[75.99,79.00],
        'todo_el_frente':[support(0,np.linalg.norm(B-A),m)for m in (.2,.5,.75)],
        'eje_de_puerta_propuesto':[support(q-half,q+half,m)for m in (.2,.5,.75)],
        'advertencia':'La ausencia de puntos se extiende también a huecos observados. El vuelo aéreo no permite decidir si existe un cierre en la parte baja de la pared.'}
assert control['Barbacana_6']['eje_de_puerta_propuesto'][1]['n']==0

# Testero visible en el primer tramo. Margen de 0,40 m junto a la esquina para
# reducir la contaminación de la fachada principal en el ajuste de plano.
a,b=np.asarray(original[549][1][0][1:3])
t=(b-a)/np.linalg.norm(b-a)
normal=np.array([-t[1],t[0]])
s,u=(points-a)@t,(points-a)@normal
at_side=(s>=0)&(s<=4.9)&(np.abs(u)<=1)&(z>=77.85)&(z<=83.84)&(c==6)
def plane(m):
    # Desplazamiento normal desde DGC en función de abscisa y altura.
    a=np.stack([s[m],z[m]-80.,np.ones(int(m.sum()))],axis=1)
    result=np.linalg.lstsq(a,u[m],rcond=None)[0]
    residual=np.abs(u[m]-a@result)
    return dict(n=len(a),coeficientes=result.round(6).tolist(),abscisas_m=span(s[m]),Z_m=span(z[m]),
                distancia_absoluta_p50_p90_m=np.percentile(residual,[50,90]).round(6).tolist())
control['Trigo_2_lateral']={
    'id':'F0549-00-001','inicio_abscisas':a.tolist(),'fin_abscisas':b.tolist(),
    'normal_exterior':normal.round(7).tolist(),'criterio':'Clase 6. Primeros 4,90 m. Distancia a plano DGC hasta 1 m. Z entre 77,85 y 83,84 m.',
    'modelo':'Desplazamiento a exterior = a × abscisa + b × (Z − 80) + c. Mínimos cuadrados en la normal horizontal. Coeficientes [a,b,c].',
    'plano':plane(at_side),'sin_altos':plane(at_side&(z<82.8)),'mitad_sur':plane(at_side&(s<2.7)),
    'limite':'Muestreo aéreo escaso y concentración hacia el extremo sur. Mezcla de niveles y posible sesgo de registro. Sin evidencia de huecos o de descuadre estructural. Se conserva la huella DGC.'}
(out/('Apoyos_'+source+'.json')).write_text(json.dumps(control,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(source,control['paso'])

# Distancia a cada firme próximo al quiosco por su representación de colisión.
# El bando municipal no da límites de obra. No se genera un polígono de obra.
ki=geom.parent/'Referencias'/'mobiliario_soportales.json'
pf=geom/'firmes.json'
q=Polygon(read(ki)[-1]['puntos'])
assert q.is_valid and 83<q.centroid.x<85 and -20<q.centroid.y<-17
local={}
for rec in read(pf):
    layer=Polygon(rec['puntos'])
    if layer.distance(q)>12:continue
    local[rec['id']]={'distancia_m':round(layer.distance(q),4),'interseccion_m2':round(layer.intersection(q).area,4)}
if source=='cm':
    report={'sha256_mobiliario':digest(ki),'sha256_firmes':digest(pf),
            'objeto':'Última envolvente de mobiliario de los soportales junto al quiosco. Modelo provisional.',
            'centro_XY_m':[round(v,5) for v in q.centroid.coords[0]],'area_m2':round(q.area,5),
            'firmes_a_menos_de_12m':local,
            'advertencia':'Las áreas se refieren a dos polígonos de trabajo del ensayo previo a la obra. El alcance real de la intervención queda por comprobar.'}
    (out/'Quiosco_2026.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
