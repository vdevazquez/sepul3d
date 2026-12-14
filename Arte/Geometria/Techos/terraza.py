"""Frente de 0815 y retorno de 0817. Nube de 2025 y lectura puntual institucional."""
from ajustar import *
from scipy.optimize import least_squares
from shapely import contains_xy,Polygon,LineString,Point
from shapely.ops import unary_union
A,B=np.array(allparts[815][1][0])[[7,5]]
T=(B-A)/np.linalg.norm(B-A);N=np.array([T[1],-T[0]])
site=(raw['x']>46)&(raw['x']<54)&(raw['y']>-3)&(raw['y']<10)&(raw['z']<84)
x,y,z,c=[raw[k][site].astype(float) for k in ('x','y','z','c')]
xy=np.c_[x,y]
u=(xy-A)@T;w=(xy-A)@N
canopy=(z>=81.16)&(z<=82.05)&(u>=5.1)&(u<=10)&(w>.4)&(w<2.3)
H=np.c_[np.ones(canopy.sum()),u[canopy]-7.5,w[canopy]]
Z=z[canopy]
def fit(X,t):return least_squares(lambda p:X@p-t,[82.1,0.,-.35],loss='cauchy',f_scale=.075).x
P=fit(H,Z)
def estimate(v):return P[0]+P[1]*(v[0]-7.5)+P[2]*v[1]
def summary(q):
    return {'n':len(q),'min_p05_p50_p95_max_m':np.percentile(q,[0,5,50,95,100]).round(5).tolist()}
e=[]
for m in np.array_split(np.argsort(H[:,1]),5):
    train=np.setdiff1d(np.arange(len(H)),m)
    h=fit(H[train],Z[train])
    e.extend(abs(H[m]@h-Z[m]))
curb=(c==3)&(x>50.29)&(x<50.81)&(y>-2.25)&(y<3.51)&(z>78.55)&(z<79.3)
X=np.c_[np.ones(curb.sum()),y[curb]]
edge=np.linalg.lstsq(X,x[curb],rcond=None)[0]
support=(c==2)&(x>51.1)&(x<52.44)&(y>1.)&(y<3.6)&(z>78.70)&(z<79.2)
road=(c==2)&(x>49)&(x<50.25)&(y>1.)&(y<3.6)&(z<78.55)
# Límite deliberadamente retenido en las zonas donde coinciden los apoyos
# bajos de clase 2 y los ecos de la banda alta observada. El fondo no está
# levantado bajo la lona. No se asigna mobiliario privado.
left=(A+5.73*T+.064*N).round(6).tolist()
right=(A+9.84*T+.064*N).round(6).tolist()
border=[left,[49.69,7.16],[49.61,6.12],[49.92,4.90],[50.37,3.98],[50.46,2.01]]
outline=border+[[52.45,2.01],[52.45,4.435],right]
floor=Polygon(outline)
streets=read(base/'Calles_OSM.json')
roadway=LineString(next(q[2]for q in streets if q[-1]=='32451172'))
buildings=unary_union([Polygon(r[0],r[1:]) for i,(h,r)in enumerate(allparts) if any(abs(x-50)<20 and abs(y-5)<20 for x,y in r[0])])
assert floor.is_valid
floor_echos=contains_xy(floor,x,y)&(c==2)
old=77.3266+5.191+(4.73-5.191)*(w[canopy]-.073)/(1.11-.073)
corners=[[5.58,.073],[9.81,.073],[9.81,2.11],[5.58,2.11]]
span=Polygon([A+p*T+d*N for p,d in corners])
vals=[]
for p,d in corners:
    h=estimate((p,d));pt=A+p*T+d*N
    vals.append([*pt.tolist(),float(h)])
lateral=contains_xy(span,x,y)&(c==2)&(z<78.55)
railground=(x>49.43)&(x<50.56)&(y>1.82)&(y<4.4)&(z>79.55)&(z<79.95)
qv=at(np.array(outline))
near=[]
for name,pt in read(root.parents[1].parent/'PrototipoWeb/lugares.json').items():
    near.append([floor.distance(Point(pt)),name])
near.sort()
report={'parte':[815,817],'origen_ejes_lona':A.tolist(),'tangente':T.tolist(),'normal_exterior':N.tolist(),
        'vuelo':'13/09/2025 · 437-4572 y 437-4573',
        'referencia':'DGC 40227, contraste visual exterior de Barbacana 2, 14/04/2015. Sin redistribuir la imagen ni las inscripciones. Comprobación de la mancha clara de la lona en la ortofoto expedita de 2025.',
        'lona':{'plano_local':P.round(8).tolist(),'convencion':'Z=a+b(u−7,5)+c·w. u desde (46,78 12,55), w perpendicular hacia la calle.',
                'residuo_ajuste_m':summary(abs(H@P-Z)),'residuo_cinco_bandas_m':summary(e),
                'u_observado_m':summary(u[canopy]),'w_observado_m':summary(w[canopy]),
                'z_observada_local':summary(Z),'primera_proyeccion_m':1.11,'proyeccion_actual_m':2.11,
                'z_anterior_intrados_cerca_lejos': [82.5176,82.0566],'residuo_plano_anterior_extrapolado_m':summary(abs(old-Z)),
                'esquinas_uw':corners,'esquinas_xyz':np.array(vals).round(6).tolist(),
                'distancia_eje_m':round(span.distance(roadway),6),'retornos_suelo_bajo_lona':int(sum(lateral))},
        'lateral_817':{'x_en_funcion_de_y':edge.round(8).tolist(),'residuo_lateral':summary(abs(X@edge-x[curb])),
            'cota_superior_terreno':summary(z[support]),'cota_inferior_terreno':summary(z[road]),
            'eco_sobre_coronacion_z':summary(z[railground])},
        'planta':outline,'recorrido_murete':border,'area_m2':round(floor.area,5),
        'distancia_eje_m':round(floor.distance(roadway),6),'huellas_solapadas_m2':round(floor.intersection(buildings).area,7),
        'rasante_en_vertices':qv.round(3).tolist(),
        'observaciones_c2_en_planta':summary(z[floor_echos]),'c2_bajos_en_planta':int(sum(floor_echos&(z<78.6))),
        'actor_mas_cercano':near[0],'aviso':'La diferencia de cota acredita dos niveles en el tramo leído. La sombra de la lona deja sin control la mayor parte del tablero. Límite de colisión, alzado del muro y barandilla de ensayo. No se confirma acceso público.',
        'base_nube_sha256':hashlib.sha256(cloud.read_bytes()).hexdigest(),'credito':read(root/'singulares.json')['credito']}
panels=[outline[:5]+outline[-2:],outline[4:8]]
assert all(abs(Polygon(q).area-Polygon(q).convex_hull.area)<1.e-6 for q in panels)
assert abs(sum(Polygon(q).area for q in panels)-floor.area)<1.e-6
curb_outline=[[50.46,2.01],[50.572,.53],[50.827,.53],[50.715,2.01]]
mask=unary_union([floor,Polygon(curb_outline)])
assert mask.is_valid and mask.intersection(buildings).area<1.e-6
assert not (contains_xy(mask,x,y)&(c==2)&(z<78.6)).any()
report['contorno_borde_bajo']=curb_outline
report['distancia_eje_borde_bajo_m']=round(Polygon(curb_outline).distance(roadway),6)
report['holgura_horizontal_mula_m']=round(mask.distance(roadway)-.57,6)
assert report['holgura_horizontal_mula_m']>.17
report['lona']['galibo_minimo_conservador_m']=round(min(q[2]for q in vals)-.227-78.960,6)
assert report['lona']['galibo_minimo_conservador_m']>1.99
report['lona']['altura_libre_en_ocho_retornos_bajos_m']=summary(P[0]+P[1]*(u[lateral]-7.5)+P[2]*w[lateral]-.227-z[lateral])
report['panos_cerrados']=panels
sys.path.insert(0,str(root.parent))
from recortes import Retales,stairs
atlas=Retales()
def current(xy):
    x,y=xy
    z=atlas.elevation(x,y,int((152.5-y)*2),int((152.5+x)*2))
    return z if z is not None else float(at(np.array([xy]))[0])
update=[]
def height(point,target):
    h0=float(at(np.array([point]))[0])
    h=current(point)
    levels={'ancla':point,'cota_anterior_m':round(h0,6),'cota_nueva_m':round(h,6),
            'alto_anterior_m':round(target-h0,4),'cota_absoluta_local_conservada_m':target}
    # Resolución técnica de 0,05 mm para dar el mismo valor en el suelo de doble
    # precisión y en las coordenadas de precisión simple del controlador.
    levels['alto_nuevo_m']=round(round((target-h)*20000)/20000,5)
    assert abs(levels['alto_nuevo_m']+h-target)<.000026
    update.append(levels)
    return levels['alto_nuevo_m']
collisions=[{'puntos':pts,'alto':height(pts[0],79.817),'elemento':'murete y tablero de ensayo'} for pts in panels]
collisions.append({'puntos':curb_outline,'alto':height(curb_outline[0],78.952),'elemento':'borde bajo de la banda lateral'})
report['cambio_apoyos']=update
report['rasante_inicial_en_vertices']=qv.round(3).tolist()
report['rasante_en_vertices']=[round(current(a),6)for a in outline]
report['sha256_Pie0817']=hashlib.sha256(stairs['0817'].read_bytes()).hexdigest()
(root.parent/'mobiliario_terraza.json').write_text(json.dumps(collisions,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,indent=2,ensure_ascii=False))
assert report['c2_bajos_en_planta']==0 and report['huellas_solapadas_m2']<.0001 and report['distancia_eje_m']>1.0 and report['lona']['distancia_eje_m']>.8
(root/'control_terraza.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
