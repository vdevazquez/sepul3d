"""Cámaras exteriores de control sobre ejes de los datos OSM recibidos."""
import sys,json,math
sys.dont_write_bytecode=True
from diagnostico import *
from shapely import LineString
v=leer(base.parent/'Camaras.json')
out={k:v[k] for k in ['Torre','Aerea']}
ids=leer(base/'Cubiertas.json')['sustituye_visual']
u={s[-1]:s for s in leer(base.parents[3]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')}
laminas=leer(base/'Propuestas.json')
ter=soporte()
def camara(nombre,xy,objetivo,fov=56,altura=1.65,id=None):
    t=next(j for j in laminas if j['id']==objetivo)
    p=Polygon(P[objetivo][1][0]);des=np.array(p.centroid.coords[0])
    nivel=float(corte_vertical(ter,np.array([xy]))[0])
    assert math.isfinite(nivel)
    z=nivel+altura
    fin=np.array(t['puntos'])[:,2].mean()-.88
    dx,dy=des-xy
    d=math.hypot(dx,dy)
    dato=dict(pose=[*xy,z,-math.atan2(dx,dy),math.atan2(fin-z,d),0.],focal_px=360/math.tan(math.radians(fov*.5)),
              tamano_px=[1280,720],parte=objetivo,altura_sobre_suelo_m=altura)
    if id:
        way=LineString(u[id][2]);dist=way.distance(Point(*xy));assert dist<.012
        dato.update(OSM=id,abscisa_m=red(way.project(Point(*xy))),distancia_al_eje_m=red(dist))
    out[nombre]=dato
for nombre,n,p,d in [
    ('SG1','292739240',781,15.4),('SG5','292739251',779,13.5),('SG8','292739251',744,23.5),
    ('SC21','82478995',732,[107.54,-117.49]),('SC27','82478995',727,[57.49,-86.24]),('SC30','82478995',487,[-37.92,-108.08]),
    ('SC38','82478995',444,[-42.6,-152.14]),('PZ3','292739221',480,[-90.13,-134.84])]:
    xy=d if type(d) is list else list(LineString(u[n][2]).interpolate(d).coords[0])
    camara(nombre,xy,p,56.,1.65,n)
camara('Lateral',[42.3,-107.3],726,54,19.5)
camara('Cornisa',[82.1,-103.5],732,56.,18.)
# Controles peatonales por el eje, con la pendiente de la línea de vista tomada en la propia rasante.
for nombre,via,abscisa,sentido in [('Paso27','82478995',183.,1),('Paso30','82478995',278.,1),
                                    ('Paso21','82478995',116.,1),('Paso38','82478995',350.,-1),
                                    ('PasoGil','292739251',3.,1),('PasoGilB','292739251',27.,-1),
                                    ('PasoSG1','292739240',15.4,1)]:
    h=LineString(u[via][2])
    x,y=[np.array(h.interpolate(d).coords[0])for d in [abscisa,abscisa+8*sentido]]
    z,w=corte_vertical(ter,np.vstack([x,y]))
    assert np.isfinite(z+w)
    dx,dy=y-x
    out[nombre]=dict(pose=[*x,z+1.65,-math.atan2(dx,dy),math.atan2(w-z,math.hypot(dx,dy))+.107,0.],
                     tamano_px=[1280,720],focal_px=360/math.tan(math.radians(28)),altura_sobre_suelo_m=1.65,
                     OSM=via,abscisa_m=abscisa,rumbo_segun_eje=sentido,distancia_al_eje_m=red(h.distance(Point(*x))))
import csv
perfiles=base.parents[2]/'Geometria/Presencia/Sectores_camaras.csv'
with perfiles.open(encoding='utf-8-sig')as f:
    for q in csv.DictReader(f,delimiter=';'):
        if q['vista'] not in ['EV114','IV326']:continue
        out[q['vista']]=dict(pose=[*[float(q[x])for x in 'xyz'],-float(q['rumbo_rad_desde_norte']),float(q['elevacion_rad']),0.],
            tamano_px=[1280,720],focal_px=360/math.tan(math.radians(28)),altura_sobre_suelo_m=1.65,
            abscisa_m=float(q['s_m']),trayecto=q['via'],sentido=q['sentido'])
xy=np.array([39.23,-30.90])
z=corte_vertical(ter,xy.reshape(1,2))[0]+1.65
dx,dy=np.array([47.02,-35.92])-xy
out['C29']=dict(pose=[*xy,z,-math.atan2(dx,dy),math.atan2(81.62-z,math.hypot(dx,dy)),0.],
    tamano_px=[1280,720],focal_px=1280*21/36,altura_sobre_suelo_m=1.65,descripcion='Recreación de C29, esquina de España y Trigo en Geometria/integrar.py')
(base/'Camaras.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
