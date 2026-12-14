"""Contraste de clases 2 y 6 cerca de la cubierta del cruce. No cambia la nube."""
from ajustar import *
from shapely import contains_xy
from shapely.geometry import Polygon
raw_area=np.c_[raw['x'],raw['y'],raw['z'],raw['c']].astype(float)
raw_area=raw_area[(raw_area[:,0]>-58)&(raw_area[:,0]<-16)&(raw_area[:,1]>92)&(raw_area[:,1]<130)]
rings=allparts[566][1]
footprint=Polygon(rings[0],rings[1:])
def stats(t):
    return {'n':len(t),'min_p05_p50_p95_max_m':np.percentile(t,[0,5,50,95,100]).round(4).tolist()}if len(t)else{'n':0}
def count(h):
    rows=raw_area[contains_xy(h,*raw_area[:,:2].T)]
    c2=rows[rows[:,3]==2]
    c6=rows[rows[:,3]==6]
    return rows,c2,c6
info=[]
for d in [0,.5,1.2]:
    poly=footprint.buffer(-d)
    obs,ground,roof=count(poly)
    row={'retiro_borde_m':d,'area_m2':round(poly.area,4),'retornos':len(obs),'clase_2_z_local':stats(ground[:,2]),
         'clase_6_z_local':stats(roof[:,2]),'clases':{int(c):int(sum(obs[:,3]==c)) for c in np.unique(obs[:,3])}}
    if d==0:echoes=obs.round(4).tolist()
    if d==1.2:
        mid=np.asarray(poly.exterior.coords).round(5).tolist()
        patios=[np.asarray(q.coords).round(5).tolist() for q in poly.interiors]
    # Cada punto de clase 2 se compara con su vecino más próximo de clase 6.
    dist,ix=cKDTree(roof[:,:2]).query(ground[:,:2])
    dz=np.abs(ground[:,2]-roof[ix,2])
    row['por_proximidad_de_clase_6']=[]
    for limit in [.5,1.,2.,3.]:
        keep=dist<=limit
        residual=dz[keep]
        row['por_proximidad_de_clase_6'].append({'hasta_m':limit,'c2_con_vecino':int(sum(keep)),
            'vecinos_de_clase_6_distintos':int(len(np.unique(ix[keep]))),
            'DZ_absoluto':stats(residual),'DZ_menor_05_m':int(sum(residual<.50))})
    info.append(row)
# Se acotan dos franjas exteriores entre 75 cm y 2,75 m del alzado
# dejando libres los extremos y descartando cualquier otra huella.
from shapely.ops import unary_union
adjacent=[]
for h,r in allparts:
    if min(math.dist((x,y),(-36,110))for x,y in r[0])<45:
        p=Polygon(r[0],r[1:])
        if not p.is_valid:p=p.buffer(0)
        adjacent.append(p)
buildings=unary_union(adjacent)
fronts=[]
for i in [2,3,4]:
    a,b=np.array(rings[0][i:i+2])
    t=(b-a)/np.linalg.norm(b-a)
    n=np.array([-t[1],t[0]])
    if footprint.contains(Point((a+b)*.5+n*.12)):n=-n
    poly=Polygon([a+.5*t+n*.75,b-.5*t+n*.75,b-.5*t+n*2.75,a+.5*t+n*2.75]).difference(buildings)
    obs,ground,roof=count(poly)
    fronts.append({'arista':i,'area_m2':round(poly.area,4),'clase_2_z_local':stats(ground[:,2]),
                   'clase_6_z_local':stats(roof[:,2]),'retornos':len(obs)})
report={'control':info,'franjas_delante_del_frente':fronts,'contorno_interior_1_2m':mid,'patios_1_2m':patios,
        'metodo':'Se conserva el patio. Para cada clase 2 interior se cuenta su vecino de clase 6 en planta y la diferencia de cota sin compensar pendientes. Se dan también las franjas de calle entre 0,75 y 2,75 m frente a cada arista, excluyendo otras huellas.',
        'lectura':'En la zona central el patrón de alturas de clase 2 se parece al de la cubierta. Su continuidad a corta distancia con la clase 6 y el salto respecto de los tres frentes impiden extender la etiqueta de suelo hasta la calle.',
        'aviso':'Pendiente de contrastar en sección con mediciones de campo. Terrazas, patios y cambios de rasante reales pueden explicar parte de los ecos. Este control no modifica las clases originales ni extrapola una rasante bajo la casa.',
        'base_nube_sha256':hashlib.sha256(cloud.read_bytes()).hexdigest(),'retornos_x_y_z_local_clase':echoes,
        'credito':read(root/'singulares.json')['credito']}
(root/'control_566.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(info[-1],fronts)
