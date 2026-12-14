"""Ensayo del pretil entre la carretera y la bajada de San Esteban.
Se acota la cresta con ecos de cota alta y se contrasta con el suelo próximo.
"""
from ajustar import *
from scipy.optimize import least_squares
from shapely import LineString,Polygon,union_all,contains_xy
from shapely.geometry.polygon import orient
site=allparts[491][1][0][3:2:-1]+allparts[492][1][0][4::-1]+allparts[493][1][0][5:2:-1]
line=LineString(site)
xy=np.array(site,dtype=float)
A,B=xy[0],xy[-1]
T=(B-A)/math.dist(A,B)
N=np.array([T[1],-T[0]])
S=(xy-A)@T;D=(xy-A)@N
pt=np.c_[raw['x'],raw['y'],raw['z'],raw['c']].astype(float)
ss=(pt[:,:2]-A)@T;dd=(pt[:,:2]-A)@N
pick=(ss>.06)&(ss<20.1)&(dd-np.interp(ss,S,D)>1.85)&(dd-np.interp(ss,S,D)<3.45)&(pt[:,3]!=2)&(pt[:,2]>77.76)&(pt[:,2]<79.25)
J=pt[pick]
V=np.c_[ss[pick],dd[pick],J[:,2],J[:,3]]
roads={r[-1]:LineString(r[2]) for r in read(base/'Calles_OSM.json')}
# Diferenciar los retornos bajos de la sombra del desnivel de los de la cresta.
Z=V[:,2];U=V[:,0];D=V[:,1]
upper=Z-77.14-.045*U>.60
coeff=least_squares(lambda a:Z[upper]-a[0]-a[1]*U[upper],[77.99,.044],loss='cauchy',f_scale=.046)
def height(u):return float(coeff.x[0]+coeff.x[1]*u)
low=(pt[:,3]==2)&(ss>0)&(ss<20.)&(dd>1.8)&(dd<5.)&(pt[:,2]<80)
# Extremos fiables. No se prolonga la baranda sobre el acceso al túnel
# que figura en la red OSM. El espesor y los puntos de quiebro son hipótesis.
guide=np.array([[3.50,3.319],[5.60,3.42],[9.1,3.607],[12.36,3.748],[14.5,3.638],[17.12,3.364]])
def xyz(u,d):return [*np.round(A+T*u+N*d,6).tolist(),round(height(u),5)]
traces=[[xyz(u,d+v)for v in [-.166,.166]]for u,d in guide]
polys=[];data=[]
def add(pts,kind,h):
    p=orient(Polygon([v[:2]for v in pts]),1)
    assert p.is_valid and p.area>0 and p.convex_hull.area-p.area<1.e-6
    polys.append(p)
    data.append({'elemento':kind,'puntos':[list(v)for v in p.exterior.coords[:-1]],'alto':h})
for a,b in zip(traces,traces[1:]):add([a[0],b[0],b[1],a[1]],'pretil de la carretera junto al paso inferior · tramo de ensayo',1.18)
muro=union_all(polys)
edge=xy[1:];delta=np.diff(edge,axis=0);lens=np.linalg.norm(delta,axis=1)
tang=delta/lens[:,None]
norm=np.c_[tang[:,1],-tang[:,0]]
miters=np.array([norm[0]]+[(p+q)/(1+p@q)for p,q in zip(norm,norm[1:])]+[norm[-1]])
us=np.r_[0,np.cumsum(lens)]
def pos(u,d):
    k=int(max(0,min(len(us)-2,np.searchsorted(us,u)-1)))
    t=(u-us[k])/lens[k]
    return np.round(edge[k]+t*delta[k]+d*((1-t)*miters[k]+t*miters[k+1]),6).tolist()
# Solo se cierra la parte baja del acceso exterior. El rellano alto
# conserva paso visual y se comprueba por rayos en Blender.
lo=16.763;hi=float(us[-1])-.039
outline=[lo]+[float(v)for v in us if lo<v<hi]+[hi]
for a,b in zip(outline,outline[1:]):
    add([pos(a,.003),pos(b,.003),pos(b,1.036),pos(a,1.036)],'parte baja de la escalera exterior de ensayo',2.93)
# Papelera anclada cerca de la puerta, posición de ensayo a contrastar.
add([pos(a,b)for a,b in [(13.549,.022),(13.918,.022),(13.918,.335),(13.549,.335)]],'papelera de pared de 2015',1.15)
allgeo=union_all(polys)
near={k:v for k,v in roads.items() if v.distance(allgeo)<7.}
clearance={k:round(v.distance(allgeo),6)for k,v in near.items()}
overlap=[i for i,v in enumerate(allparts)if Polygon(v[1][0],v[1][1:]).intersection(allgeo).area>.000001]
low_in=contains_xy(muro,pt[low,0],pt[low,1])
print('estaciones',us,'cierre',hi,'xyz',traces[0])
print('pasos',clearance,'invasion',overlap,'ecos de clase 2 en muro',low_in.sum())
observed=(U>=guide[0,0])&(U<=guide[-1,0])&upper
resid=Z-height(0)-coeff.x[1]*U
offset=np.abs(D-np.interp(U,guide[:,0],guide[:,1]))
checksd=np.maximum(offset[observed]-.166,0)
print('tramo',np.c_[V[observed],resid[observed],offset[observed]].round(3))
selected=(ss>=24)&(ss<=25)&(dd>.1)&(dd<1.38)&(pt[:,2]>79.)&(pt[:,2]<80)
print('desembarco',pt[selected].round(3))
assert not low_in.any() and not overlap
print([round(p.distance(roads["1080409811"]),3) for p in polys]);assert min(clearance.values())>.57
def stats(v):return dict(n=len(v),mediana_m=round(float(np.median(abs(v))),5),maximo_m=round(float(abs(v).max()),5))
report=dict(trayectoria_muro=traces,abscisas_0492_0493_m=np.round(us,6).tolist(),origen=A.tolist(),tangente=T.tolist(),normal=N.tolist(),
    guia_m=guide.tolist(),recta_Z_local=coeff.x.round(7).tolist(),puntos_ajuste=np.c_[V[upper],resid[upper]].round(5).tolist(),
    residuos_Z_en_apoyos=stats(resid[upper]),residuos_Z_en_tramo=stats(resid[observed]),distancia_al_recinto_en_planta=stats(checksd),
    ecos_suelo_en_muro=int(low_in.sum()),retornos_entorno_acceso=pt[selected].round(6).tolist(),
    celdas_escalera_m=outline,obstaculos=len(data),distancia_ejes_m=clearance,solapes_DGC=overlap,
    advertencia='Ensayo, sin asegurar el grosor ni la continuidad de las albardillas. Los puntos elevados no demuestran que se conserve el antepecho completo. El eje 1080409812 pasa por un túnel bajo la calzada. Se omite el túnel de la navegación. No se resuelve su cota ni la rasante bajo la escalera.')
(root/'control_antepecho.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
(root.parent/'mobiliario_bajada.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
