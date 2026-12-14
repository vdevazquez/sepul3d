"""Contraste en planta y rasante de las dos líneas. Se conserva la geometría del eje OSM."""
import json,math,hashlib,csv
from pathlib import Path
from shapely import LineString,Polygon,Point,union_all
from shapely.ops import nearest_points
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
base=root.parents[1]/'BaseOriginal/Base_Sepulveda'
controls=read(root.parents[1]/'PrototipoWeb/control.json')
road={r[-1]:r[2]for r in read(base/'Calles_OSM.json')}
g=read(root.parent/'Nube/suelo2025.json')
def ground(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    return (1-u-v)*g[a][b]+u*g[a+1][b]+v*g[a][b+1] if u+v<=1 else (u+v-1)*g[a+1][b+1]+(1-u)*g[a][b+1]+(1-v)*g[a+1][b]
pt=read(root/'azogue_pies.json')
supports=union_all([Polygon(t)for t in pt])
visible=union_all([Polygon(t).buffer(0) for t in read(root/'azogue_pies_visuales.json')])
portico=[pt[0][3],pt[1][4],pt[1][3],pt[0][0]]
mid=lambda a,b:[round((x+y)/2,7)for x,y in zip(a,b)]
centers=[mid(portico[i],portico[i+1])for i in [0,2]]
space=Polygon(portico)
building=Polygon(read(base/'Volumenes_Catastro.json')[591][1][0])
assert abs(space.area+supports.area-building.area)<.00001
ceiling=read(root/'galibo_ensayo.json')['z_objetivo_m']
other=union_all([Polygon(v[0],v[1:]) for i,(floors,v) in enumerate(read(base/'Volumenes_Catastro.json')) if i!=591 and any(-16<x<17 and 62<y<94 for x,y in v[0])])
furn=union_all([Polygon(r['puntos'])for r in read(root/'mobiliario_santos.json')])
# Cortar con cada triángulo de la rejilla. Una función afín alcanza el máximo
# en algún vértice del polígono recortado, también si se trata de una arista.
def high(S):
    x,y,a,b=S.bounds
    points=[]
    for i in range(math.floor(x*2),math.ceil(a*2)):
        for j in range(math.floor(y*2),math.ceil(b*2)):
            X,Y=i*.5,j*.5
            for t in [[(X,Y),(X+.5,Y+.5),(X,Y+.5)],[(X,Y),(X+.5,Y),(X+.5,Y+.5)]]:
                q=Polygon(t).intersection(S)
                if q.is_empty:continue
                vertices=q.exterior.coords if q.geom_type=='Polygon' else q.coords
                points.extend([ground(*p),*p]for p in vertices)
    z,x,y=max(points)
    return dict(punto=[round(u,5)for u in [x,y,z]],puntos=len(points),z_min_m=round(min(points)[0],5),altura_minima_m=round(ceiling-z,5))
common=road['292739224']+road['32451203'][1:]+road['32451172'][1:]
r=road['31729919'][:6]
m=[r[1],*centers,r[3]]
out=dict(sistema='EPSG:25830 trasladado. Metros Blender. El eje OSM se conserva en Perfiles.csv.',
    motivo='El arco inferior se aprecia retranqueado en la fotografía de 2025 y hacia el sur respecto al eje. Marcha de prueba limitada al tramo interior de la calle.',caja=portico,centros=centers,pies=pt,
    control_restitucion='control_restitucion.json',altura_maxima_Z_local=ceiling,control_caja_sobre_toda_la_rasante=high(space),
    suelo_sha256=hashlib.sha256((root.parent/'Nube/suelo2025.json').read_bytes()).hexdigest(),
    nota='Holguras XY para discos del controlador sobre una polilínea estática. Se comprueba cada actor por separado. Sin simular paso, cinemática de montura, correas, balanceo, cámara ni otros peatones. Las cotas del intradós son provisionales.')
rows=[]
for name,route in [('OSM',r[1:4]),('ensayo',m)]:
    path=LineString(route)
    full=LineString(common+route+r[4:])
    data={'tramo_xy':route,'ruta_completa_en_planta_m':round(full.length,5),'tramo_planta_m':round(path.length,5),
      'longitud_bajo_huella_m':round(building.intersection(path).length,5),
      'longitud_en_colision_con_apoyos_m':round(supports.intersection(path).length,5),'Z_local_en_vertices':[round(ground(*p),5)for p in route]}
    pos=[*[path.project(Point(t)) for t in route],*[i*.025 for i in range(math.ceil(path.length*40))]]
    sampled=[]
    for u in sorted(set(pos)):
        t=path.interpolate(u)
        x,y=t.coords[0];z=ground(x,y)
        d=t.distance(supports.boundary)*(-1 if supports.contains(t)else 1)
        sampled.append([x,y,z,d])
        rows.append([name,round(u,6),*[round(v,6)for v in [x,y,z,d]],int(space.covers(t))])
    data.update(longitud_muestreada_xyz_m=round(sum(math.dist(p[:3],q[:3])for p,q in zip(sampled,sampled[1:])),5),
       distancia_firmada_minima_a_apoyos_muestreada_m=round(min(p[3]for p in sampled),5),
       distancia_XY_a_huellas_contiguas_m=round(path.distance(other),5),
       distancia_XY_a_mobiliario_y_muro_m=round(path.distance(furn),5),
       distancia_XY_a_apoyos_visuales_m=round(path.distance(visible),5),
       distancia_XY_a_apoyos_colision_m=round(path.distance(supports),5),
       actores={})
    for who in ('Elvira','Mula'):
        rad=controls['radio'+who]
        closest=min(path.distance(s)for s in [other,furn,supports])
        key=min([other,furn,supports],key=lambda s:path.distance(s))
        pts=nearest_points(path,key)
        data['actores'][who]={'radio_juego_m':rad,'bloqueo_en_caja_o_contiguos':bool(closest<rad),
            'margen_XY_m':round(closest-rad,5)if closest>=rad else None,'mas_cercanos_xy':[[round(t,5)for t in p.coords[0]]for p in pts]}
    out[name]=data
assert out['OSM']['longitud_en_colision_con_apoyos_m']>5
assert not any(item['bloqueo_en_caja_o_contiguos']for item in out['ensayo']['actores'].values())
print(json.dumps(out,indent=2,ensure_ascii=False))
(root/'control_paso.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
with (root/'Paso.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f,delimiter=';')
    w.writerow(['linea','abscisa_tramo_m','X_local_m','Y_local_m','Z_2025_local_m','distancia_firmada_apoyo_m','dentro_de_caja'])
    w.writerows(rows)
