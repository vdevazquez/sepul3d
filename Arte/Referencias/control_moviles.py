"""Verifica las piezas de Moviles en GLB y el suelo del primer tramo. NumPy, SciPy, Shapely 2 y laspy."""
from lectura_moviles import *
from geometria_control import triangulos,distancia_superficie
from shapely import contains_xy,distance
from shapely.geometry import Polygon,Point,LineString,MultiPoint
from shapely.ops import substring
from scipy.spatial import cKDTree
import csv
nube=np.vstack([vuelo(Path(src))for src in sys.argv[1:-1]])
base=Path(sys.argv[-1])/"Base_Sepulveda"
datos=leer(raiz/'mobiliario_moviles.json')
tria,sha=triangulos('Moviles')
assert sha==leer(raiz/'Rayos_moviles.json')['sha256']
cajas=[Polygon(g['puntos'])for g in datos]
previas=[]
for fn in sorted(raiz.parent.glob('*/mobiliario_*.json')):
    if fn.name=='mobiliario_moviles.json':continue
    for q in leer(fn):
        p=Polygon(q['puntos'] if isinstance(q,dict)else q)
        if p.bounds[0]<96 and p.bounds[2]>0 and p.bounds[1]<5 and p.bounds[3]>-61:previas.append(p)
dgc=[Polygon(p[1][0],p[1][1:]) for p in leer(base/'Volumenes_Catastro.json')]
rutas=leer(base/'Calles_OSM.json')
via=LineString([xy for id in (292739224,32451203,32451172)for d in rutas if int(d[5])==id for xy in d[2]])
eje=substring(via,0,65)
actores=leer(raiz.parents[1]/'PrototipoWeb/lugares.json')
agentes=MultiPoint(list(actores.values()))
def m(v):return round(float(v),5)
mask=np.zeros(len(tria),bool)
figuras={}
puntos=bandas(nube)
for i,(q,P) in enumerate(zip(datos,cajas)):
    dentro=contains_xy(P,*tria[:,:,:2].reshape(-1,2).T).reshape((-1,3))
    assert np.all(dentro[:,0]==dentro.all(axis=1)) and not np.any(mask&dentro[:,0])
    k=dentro[:,0];mask|=k
    d=tria[k].reshape((-1,3))
    altura=d[:,2]-piso(*d[:,:2].T)
    delta=piso(*q['puntos'][0])+q['alto']-max(d[:,2])
    medidas=dict(triangulos=int(sum(k)),area_xy_m2=m(P.area),margen_caja_z_m=m(delta),
        cota_relativa_al_suelo_min_max_m=[m(min(altura)),m(max(altura))],
        distancia_eje65_m=m(P.distance(eje)),distancia_actores_m=m(P.distance(agentes)),
        distancia_plantas_DGC_m=m(min(distance(P,dgc))),distancia_equipamiento_previo_m=m(min(distance(P,previas))),
        distancia_mismo_lote_m=m(min(distance(P,cajas[:i]+cajas[i+1:]))))
    if i<7:
        d=distancia_superficie(tria[k],puntos[i][:,:3])
        medidas['residuo_3D_mediana_max_m']=np.percentile(d,[50,100]).round(4).tolist()
    assert delta>0 and min(altura)<0 and min(distance(P,dgc))>0 and min(distance(P,previas))>0
    assert min(distance(P,cajas[:i]+cajas[i+1:]))>0 and P.distance(eje)>.57 and P.distance(agentes)>.57
    figuras[q['elemento']]=medidas
assert mask.all()
def perfil():
    # Comparar diferencias de cota a 2 m y el peralte a ±0,90 m. No inferir el canto de cada losa.
    s=np.arange(0,65.01,.25)
    pos=lambda t:np.asarray([eje.interpolate(float(m)).coords[0]for m in t])
    xy=pos(s);z=piso(*xy.T)
    lo=np.maximum(0,s-1);hi=np.minimum(65,s+1)
    g=100*(piso(*pos(hi).T)-piso(*pos(lo).T))/(hi-lo)
    v=pos(hi)-pos(lo);u=v/np.linalg.norm(v,axis=1)[:,None]
    n=np.c_[-u[:,1],u[:,0]]
    izq=xy+.90*n;der=xy-.90*n
    peralte=100*(piso(*izq.T)-piso(*der.T))/1.8
    ground=nube[nube[:,3]==2,:3]
    D=cKDTree(ground[:,:2])
    cerca=np.column_stack([D.query(k)[0]for k in [xy,izq,der]])
    cap=leer(geom/'firmes.json')
    def revestir(p):return ','.join(r['id']for r in cap if Polygon(r['puntos']).covers(Point(p)))or 'base'
    with (raiz/'Perfil_plazas.csv').open('w',encoding='utf-8-sig',newline='')as f:
        csvw=csv.writer(f,delimiter=';')
        csvw.writerow('eje_m x_local_m y_local_m z_local_m pendiente_pct_seccion_2m peralte_pct_izq_menos_der distancia_suelo_clase_2_m distancia_izq_m distancia_der_m firme_eje firme_izq firme_der'.split())
        for i,k in enumerate(s):
            csvw.writerow([m(a)for a in [k,*xy[i],z[i],g[i],peralte[i],*cerca[i]]]+[revestir(r[i])for r in [xy,izq,der]])
    def destacar(j):return dict(m=m(s[j]),xyz=[m(a)for a in [*xy[j],z[j]]],pendiente_pct=m(g[j]),transversal_pct=m(peralte[j]))
    return dict(n=len(s),extremos=[destacar(0),destacar(-1)],cota_min_max=[destacar(np.argmin(z)),destacar(np.argmax(z))],
        pendiente_min_max=[destacar(np.argmin(g)),destacar(np.argmax(g))],peralte_min_max=[destacar(np.argmin(peralte)),destacar(np.argmax(peralte))],
        max_dist_suelo_eje_izq_der_m=np.max(cerca,axis=0).round(3).tolist(),
        nodos_sin_punto_a_50cm_eje_izq_der=np.sum(cerca>.50,axis=0).tolist(),
        metodo='Cada 25 cm sobre el eje blanco OSM. Pendiente en 2 m salvo extremos. Desnivel transversal de izquierda menos derecha con 1,80 m de ancho según el sentido de ida. Distancia en planta al retorno clasificado como suelo más próximo del mismo vuelo.')
def osm():
    info=leer(raiz.parent/'Calles/Atributos_OSM.json')
    salida=[]
    for q in info['nodos']:
        x,y=q['xy'][0]
        if x<5 or x>38 or y>0 or y< -54:continue
        dgc0=distance(dgc,Point(x,y))
        j=np.argmin(dgc0)
        s=nube[(np.linalg.norm(nube[:,:2]-[x,y],axis=1)<=.8)&(nube[:,4]>.18)&(nube[:,4]<3.)]
        salida.append(dict(id=q['id'],fecha=q['fecha_edicion'],xy=[x,y],tipo=q['etiquetas'],
            distancia_a_eje_m=m(eje.distance(Point(x,y))),parte_proxima=int(j),distancia_dgc_m=m(dgc0[j]),
            retornos_h_018_3m_radio_080m=len(s)))
    return salida
def rampa():
    # Delimitación del grupo de retornos altos en el lado T8. No se convierte en obra sin sección contrastada.
    info=leer(raiz.parent/'Calles/Atributos_OSM.json')
    q=next(q for q in info['vias']if q['id']==292739242)
    paso=LineString(q['xy'])
    x,y,z,c,h=nube.T
    sub=nube[(x>41.25)&(x<43.09)&(y>-36.88)&(y<-35.06)&(z>77.94)&(z<78.91)]
    pol=MultiPoint(sub[:,:2]).convex_hull
    ocupados=[(g['elemento'],pol.distance(P))for g,P in zip(datos,cajas)]
    cruce=pol.intersection(paso)
    return dict(via_peatonal=q['id'],fecha_osm=q['fecha_edicion'],n=len(sub),area_casco_convexo_m2=m(pol.area),
        anillo_xy_m=np.array(pol.exterior.coords).round(3).tolist(),
        z_min_max_m=[m(min(sub[:,2])),m(max(sub[:,2]))],h_relativa_suelo_min_max_m=[m(min(sub[:,4])),m(max(sub[:,4]))],
        longitud_cruce_OSM_m=m(cruce.length),cruce_xy_m=list(np.array(cruce.coords).round(3).tolist())if not cruce.is_empty else[],
        distancia_ruta_principal_m=m(pol.distance(eje)),distancia_elemento_lote_m=m(min(d for _,d in ocupados)),
        reserva='Interpretable como peto y remate de un cambio de cota. Revisar la sección y el paso de la vía peatonal. El envolvente convexo incluye huecos sin medir. No es una huella ni un obstáculo jugable.')
salida=dict(sha256=sha,vertices_de_triangulos_bajo_caja=len(tria)*3,previas_comparadas=len(previas),muebles=figuras,
    perfil=perfil(),nodos_osm=osm(),trigo8=rampa(),credito='© OpenStreetMap contributors · ODbL 1.0. PNOA, Catastro y créditos completos en Espacio_publico.md y Docs/Fuentes.md.')
(raiz/'Control_moviles.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(salida['perfil']);print(salida['trigo8'])
