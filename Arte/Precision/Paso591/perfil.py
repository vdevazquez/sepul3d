"""Contraste de la alineación de Santos. Se conserva íntegra la rasante 2025."""
from jardin import *
from scipy.stats import theilslopes
from shapely.geometry.polygon import orient
l0,l1=.3,19.22
alto=(s>l0)&(s<l1)&(z>=80.85)&(z<=81.19)
banda=alto&(abs(d)<=.45)
indices=np.flatnonzero(banda)
indices=indices[np.argsort(s[indices])]
ini,fin=s[indices[0]],s[indices[-1]]
anterior=np.array([-8.465,80.612])
ajuste=theilslopes(z[banda],s[banda])
muebles=leer(G/'mobiliario_santos.json')
arranque=sh.union_all([sh.Polygon(h['puntos'])for h in muebles if h['elemento'].startswith('arranque del muro')])
vias=[sh.LineString(r[2])for r in leer(S/'Calles_OSM.json')if r[-1]in ('31729919','292739247')]
# Límites parciales. El corte meridional de la muestra es un recorte del estudio.
recinto=sh.Polygon([*frente,[-26.497,85.082],[-25.717,83.9415],[-23.56729,79.7],[-11.167,77.203],anterior])
# Mantener al menos 13 cm dentro del linde, con muesca bajo el remate de Santos.
# No extender sobre cerramiento, firme A01 ni exterior. J01 es material, no vía.
todos=sh.union_all([sh.Polygon(k['puntos']) for k in firmes])
pasto=orient(recinto.difference(todos.union(arranque)),sign=1)
assert pasto.geom_type=='Polygon' and pasto.is_valid and not pasto.interiors
coordenadas=lambda p:[[round(float(n),8)for n in q]for q in p]
j01={'id':'J01','tipo':'suelo_de_jardin','puntos':coordenadas(pasto.exterior.coords[:-1]),'azimut':32,
     'fuente':'Santos Justo y Pastor. Recorte parcial interior a DGC INSPIRE CP, arbolado PNOA MA julio 2023 y LiDAR-PNOA-cob3 13/09/2025. Copas visibles. Estrato inferior sin resolver.',
     'estado':'Solo material visual de estudio. Ninguna inferencia de cobertura herbácea exacta, pendiente, acceso ni uso público.'}
def lineas():
    antU,antN=vec([-6.957,77.363],anterior)
    a=anterior-.032*antU
    # Encuentro de dos rectas paralelas al pie patrimonial aparente.
    b=frente[1]+.13*(normales[0]+normales[1])/(1+float(normales[0]@normales[1]))
    e=estacion(fin,.13)
    cara=np.array([a,b,e]);t0,n0=vec(a,b);t1,n1=vec(b,e)
    esp=.345
    interior=cara+esp*np.array([n0,(n0+n1)/(1+n0@n1),n1])
    # Z de encuentro con el arranque existente. Ajuste mediano en el quiebro y el extremo.
    niveles=[81.094,*[red(ajuste.intercept+ajuste.slope*h)for h in (abscisas[1],fin)]]
    return np.array(coordenadas(cara)),np.array(coordenadas(interior)),niveles
cara,trasera,niveles=lineas()
s0=float((cara[0]-frente[0])@dirs[0])
def perfil():
    # Evitar que la cubierta del jardín invada la estrecha franja de calle con suelo observado.
    # La primera arista se ajusta al centro del zócalo de ensayo y luego vuelve al linde.
    recorte=sh.Polygon([*((cara+trasera)*.5),*frente[2:],[-26.497,85.082],[-25.717,83.9415],[-23.56729,79.7],[-11.167,77.203]])
    jardin=orient(pasto.intersection(recorte),sign=1)
    assert jardin.is_valid and jardin.geom_type=='Polygon' and not jardin.interiors
    j01['puntos']=coordenadas(jardin.exterior.coords[:-1])
    p1=sh.Polygon(j01['puntos'])
    assert p1.intersection(todos).area<1e-6 and p1.intersection(arranque).area<1e-6 and min(p1.distance(v) for v in vias)>.60
    bajo=sh.contains_xy(p1,x,y)
    base=sh.Polygon(np.concatenate((cara,trasera[::-1])))
    assert base.is_valid
    huellas=[]
    for i in [0,1]:
        caja=sh.Polygon([cara[i],cara[i+1],trasera[i+1],trasera[i]])
        assert abs(caja.convex_hull.area-caja.area)<1e-9 and caja.is_valid
        top=max(niveles[i:i+2])
        huellas.append({'id':'Jardin','puntos':coordenadas(caja.exterior.coords[:-1]),'Zsuperior':top,'alto':red(top-tri([cara[i]],dem)[0]),'elemento':'zócalo de ensayo bajo arbolado, tramo '+str(i+1)})
    assert base.distance(arranque)<1e-6
    pt2=sh.points(x[c==2],y[c==2])
    d2=sh.distance(base,pt2)
    assert np.min(d2)>.045 and base.distance(vias[0])>.70
    altoMod=np.interp(s,[s0,abscisas[1],fin],niveles)
    pulsados=[[int(i),int(j)]for i in indices for j in np.flatnonzero((ecos[:,6]==ecos[i,6])&(c==2)&(ecos[:,4]>ecos[i,4]))]
    pc2=[j for i,j in pulsados]
    assert not sh.contains_xy(p1,x[pc2],y[pc2]).any()
    assert len(np.unique(ecos[indices,6]))==len(indices)
    # Conteo en cuatro bandas de control, mismo espesor, mismo eje y mismos límites verticales.
    franjas={f'{a:.2f} a {a+.90:.2f}':int(np.sum((d>=a)&(d<a+.9)&alto))for a in (-2.25,-1.35,-.45,.45,1.35)}
    etapas=[]
    for i in indices:
        j=next((k for a,k in pulsados if i==a),None)
        etapas.append([int(i)+2,*[red(k)for k in [x[i],y[i],z[i],s[i],d[i],altoMod[i],z[i]-altoMod[i]]],int(c[i]),int(ecos[i,4]),int(ecos[i,5]),*([j+2,red(d[j]),red(z[j])]if j!=None else ['','',''])])
    tabla(D/'Indicios.csv',[['fila_Jardin_csv','x','y','z','s','d','z_ensayo','residuo_z','clase','retorno','total','fila_c2','d_c2','z_c2'],*etapas])
    rayos=[]
    for r in puntos:
        X,Y,Z=r['xyz']
        (L,H),=proyectar([[X,Y]])
        cerca=np.hypot(X-x,Y-y)<.75
        terreno=sh.Point(X,Y)
        rayos.append([*r['pixel'],X,Y,Z,r['tipo'],'/'.join(r['nombre']),'/'.join(r['coincidentes']),red(L),red(H),int(p1.contains(terreno)),red(p1.boundary.distance(terreno)),*[int(sum(cerca&(c==k)))for k in range(1,7)],red(np.min(np.hypot(X-x[c==2],Y-y[c==2]))),red(math.hypot(*r['normal'][:2])/max(1e-6,abs(r['normal'][2])))])
    tabla(T/'Lecturas6447.csv',[['px','py','X','Y','Z','tipo','nombre','coplanares','s_linde','d_linde','en_J01','distancia_borde_J01',*[f'ecos_{k}_r75cm'for k in range(1,7)],'distancia_c2_m','tangente_cara'],*rayos])
    # Ensayo de omisión de sectores completos para cuantificar sensibilidad a una interrupción.
    estimaciones=[]
    for b in np.arange(0,fin,2.0):
        m=banda&((s<b)|(s>=b+2))
        tr=theilslopes(z[m],s[m])
        estimaciones.append([red(b),int(sum(m)),red(tr.intercept+tr.slope*abscisas[1]),red(tr.intercept+tr.slope*fin)])
    result={'fecha':'2026-12-14','epsg':25830,'traslacion':[437250,4572050,900],
    'referencias':{str(p.relative_to(R)):sha(p)for p in [D/'Jardin.csv',D/'perfil.py',G/'mobiliario_santos.json',G/'azogue_pies_visuales.json',N/'suelo2025.json',S/'Calles_OSM.json',T/'AL.json']},
    'indicios':{'linde_estudio':frente.tolist(),'s_min_max':[red(l0),red(l1)],'franjas_m':franjas,'z_min_max':[80.85,81.19],'ecos':int(sum(banda)),'clases':{str(int(k)):int(sum(banda&(c==k)))for k in np.unique(c[banda])},'d_m':stats(d[banda]),'Z_m':stats(z[banda]),'s_primero_ultimo':[red(ini),red(fin)],'intervalo_max_m':red(max(np.diff(s[indices]))),'fin_sin_datos_m':red(abscisas[3]-fin),'pulsos_con_clase2':len(pc2),'extremo_interior_c2_m':red(max(d[pc2])),'theil_sen':{'pendiente':red(ajuste.slope),'interseccion':red(ajuste.intercept),'pendiente_intervalo95':[red(ajuste.low_slope),red(ajuste.high_slope)],'residuo_m':stats((z-s*ajuste.slope-ajuste.intercept)[banda])},'omitir_intervalos_2m_s_n_z_quiebro_z_fin':estimaciones,'residuo_ensayo_m':stats((z-altoMod)[banda])},
    'material':{'area_m2':red(p1.area),'recorte_firme_m2':red(recinto.intersection(todos).area),'solape_final_m2':red(p1.intersection(todos).area),'ejes_minimo_m':red(min(v.distance(p1)for v in vias)),'conteo':{str(int(k)):int(sum(bajo&(c==k)))for k in np.unique(c[bajo])},'rayos_en_J01':sum(row[10]for row in rayos)},
    'ensayo':{'calle':cara.tolist(),'interior':trasera.tolist(),'z':niveles,'ancho_aprox_m':.345,'s':[red(s0),red(abscisas[1]),red(fin)],'lado_m':red(sh.LineString(cara).length),'area_m2':red(base.area),'sobre_adoquin_m2':red(base.intersection(todos).area),'solape_arranque_m2':red(base.intersection(arranque).area),'distancia_minima_a_clase2_m':red(np.min(d2)),'distancia_eje_m':red(min(base.distance(v) for v in vias)),'c2_interior':int(sum(d2==0))}}
    print(json.dumps(result,ensure_ascii=False))
    guardar(D/'Perfil.json',result)
    guardar(D/'mobiliario_jardin.json',huellas)
    guardar(D/'J01.json',j01)
if __name__=='__main__':perfil()
