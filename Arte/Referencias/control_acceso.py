"""Muestreo sobre la malla exportada. Uso: python control_acceso.py ../../BaseOriginal."""
from lectura_moviles import raiz,geom,leer,np,piso,sys,Path,proyectar,json,hashlib
from geometria_control import triangulos,corte_vertical
from shapely import LineString,Polygon,Point,MultiPoint,contains_xy

base=Path(sys.argv[1])/'Base_Sepulveda'
eje=LineString(next(v[2]for v in leer(base/'Calles_OSM.json')if v[5]=='31729919'))
actores=MultiPoint(list(leer(raiz.parents[1]/'PrototipoWeb/lugares.json').values()))
file=raiz/'mobiliario_museo.json'
huellas=list(map(Polygon,leer(file)))
perfil=leer(raiz/'Acceso_museo.json')
terreno=next(v for v in leer(geom/'firmes.json')if v['id']=='M01')
t,digest=triangulos('Museo')
assert len(t)==leer(raiz/'Museo_ensayo.json')['malla']['triangulos']
assert len(huellas)==3
maceta=huellas[1]
c=np.array(maceta.centroid.coords[0])
assert np.linalg.norm(c-np.array(perfil['maceta']['nueva_xy_m']))<.002
assert all(maceta.distance(g)>.30 for g in [eje,actores,*huellas[::2]])
it=contains_xy(maceta.buffer(.001),*t[:,:,:2].reshape(-1,2).T)
plant=t.reshape(-1,3)[it]
assert len(plant)>25
alt=plant[:,2]-piso(*plant[:,:2].T)
assert -.22<alt.min()<0 and .3<alt.max()<.85
q=perfil['registro']
o=np.array(q['centro_xy_m'])
a=np.deg2rad(q['angulo_desde_este_grados'])
R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
square=np.array([[-1,-1],[-1,1],[1,1],[1,-1]])*q['lado_m']/2.
P=o+square@R
pol=Polygon(P)
assert Polygon(terreno['puntos']).covers(pol)
lados=np.linspace(-.2045,.2045,51)
xy=o+np.array(np.meshgrid(lados,lados)).reshape(2,-1).T@R
z=corte_vertical(t,xy)
h=z-piso(*xy.T)
assert np.isfinite(h).all() and h.min()>.004 and h.max()<.024
resultados=[]
for pose in perfil['camaras']:
    proy=lambda xyz:proyectar(pose['pose'],xyz,pose['focal_px'],[480,360])
    p=proy(np.c_[P,piso(*P.T)+.014])
    d=np.linalg.norm(p-np.array(perfil['registro_px']),axis=1)
    m=proy([[*c,float(piso(*c))]])[0]
    resultados.append(dict(factor=pose['factor'],esquinas_registro_px=p.round(2).tolist(),
       error_registro_px=d.round(2).tolist(),error_marca_pie_planta_px=round(np.linalg.norm(m-[191,589]),2),
       pie_planta_px=m.round(2).tolist()))
salida=dict(sha256_glb=digest,sha256_huellas=hashlib.sha256(file.read_bytes()).hexdigest(),
   maceta=dict(centro_xy_m=c.round(5).tolist(),area_m2=round(maceta.area,4),
     distancia_eje_OSM_31729919_m=round(maceta.distance(eje),4),distancia_lugares_m=round(maceta.distance(actores),4),
     z_relativa_a_suelo_min_max_m=[round(v,5)for v in [alt.min(),alt.max()]],
     distancia_murete_y_contrafuerte_m=[round(maceta.distance(v),4)for v in huellas[::2]]),
   tapa=dict(cubierta_por_M01=True,huella_colision=False,muestras_verticales=len(z),
     z_relativa_a_suelo_min_max_m=[round(v,5)for v in [h.min(),h.max()]],
     borde_muestreo_m=.0005,distancia_eje_OSM_31729919_m=round(pol.distance(eje),3)),
   contraste=resultados,
   alcance='Se muestrea el GLB en XY antes del desplazamiento de material de pavimento. Las cámaras usan el mismo fotograma y comparten puntos de apoyo. Las distancias son planimétricas. No miden el paso libre entre obstáculos que falten en la maqueta.')
(raiz/'Control_acceso_museo.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(salida['maceta'],salida['tapa'],salida['contraste'][1])
