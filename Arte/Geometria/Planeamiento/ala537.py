"""Contraste de la parte oriental del Teatro. Entrada NPZ generada por Nube/recortar.py.
La propuesta no modifica la huella, la pieza occidental ni el alzado de Barbacana.
"""
from pathlib import Path
import math,sys,hashlib,collections,json
import numpy as np
from shapely import contains_xy,distance,points,LineString,Polygon
from shapely.ops import split
from scipy.optimize import least_squares
out=Path(__file__).resolve().parent
geom=out.parent
sys.path.insert(0,str(geom/'Techos'))
import ajustar as techos
read=techos.read
def write(name,d):
    (out/name).write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def stats(e):
    return {'n':len(e),'p05_p50_p90_p95_p98_max_m':np.percentile(e,[5,50,90,95,98,100]).round(5).tolist()}
def mat(xy):return np.column_stack([np.ones(len(xy)),xy])

ring=np.asarray(techos.allparts[537][1][0])
footprint=Polygon(ring)
western=LineString([ring[9],ring[0]])
southern=LineString([ring[8],ring[9]])
theater=geom.parent/'Subida'/'formas_teatro.json'
west=np.asarray(read(theater)['535']['puntos'])
W=(ring[0]-ring[9])/western.length
D=W[::-1]*[1,-1]
seam=west[distance(points(west[:,:2]),western)<.00001]
seam=seam[np.argsort((seam[:,:2]-ring[9])@W)]
seam_s=(seam[:,:2]-ring[9])@W
assert len(seam)==4 and np.max(np.abs(seam[[0,-1],:2]-ring[[9,0]]))<.00001
def contact(u):return np.interp(u,seam_s,seam[:,2])

data=techos.q
inside=contains_xy(footprint,data[:,0],data[:,1])
xy=data[inside,:2];h=data[inside,2]
pts=points(xy)
dist_south=distance(pts,southern)
border=distance(pts,footprint.exterior)
sel=(border>.095)&(dist_south>.60)
assert 550<sel.sum()<580
# Ajuste de dos vertientes cuya transición se lee en las bandas N y E.
# La franja interior de 1,65 m junto a 535 se interpola hasta el borde ya modelado.
def interpolate(xy,B,transition=True):
    z=(mat(xy)@B.T).min(1)
    if not transition:return z
    d=(xy-ring[9])@D
    u=(xy-ring[9])@W
    blend=np.clip(1.-d/1.65,0.,1.)
    blend=blend**2*(3.-2.*blend)
    return z+blend*(contact(u)-.315*d-z)

def fit(mask,initial):
    def residual(k):
        return interpolate(xy[mask],k.reshape(-1,3))-h[mask]
    return least_squares(residual,np.asarray(initial).ravel(),loss='cauchy',f_scale=.073,max_nfev=450).x.reshape(-1,3)
initial=[[105.4,-.26,-.27],[104.1,-.34,.14]]
B=fit(sel,initial)
errors=np.abs(interpolate(xy,B)-h)
def cross(initial):
    test=[]
    blocks=(np.floor(xy[:,0])+2*np.floor(xy[:,1]))%5
    for j in range(5):
        reserve=sel&(blocks==j)
        planes=fit(sel&~reserve,initial)
        test.extend(np.abs(interpolate(xy[reserve],planes)-h[reserve]))
    return stats(test)
one=cross(initial[1:])
two=cross(initial)
assert two['p05_p50_p90_p95_p98_max_m'][3]<one['p05_p50_p90_p95_p98_max_m'][3]

# Cortar por la intersección exacta de planos y soldar las aristas compartidas.
first=ring[-1]
perimeter=np.vstack([ring,first+(seam_s[1:-1,None]*W)])
footprint2=Polygon(perimeter)
diff=B[0]-B[1]
slope=diff[1:]
C=-slope*diff[0]/np.dot(slope,slope)
offset=slope[::-1]*[1,-1]*120
pieces=list(split(footprint2,LineString([C+offset,C-offset])).geoms)
assert len(pieces)>=2 and abs(sum(q.area for q in pieces)-footprint.area)<.000001
mapping={};coords=[];tri=[]
for cell in pieces:
    v,f,_=techos.triangulate(cell,.78)
    new=[]
    for p in v:
        key=tuple(p.round(7))
        if key not in mapping:
            mapping[key]=len(coords)
            coords.append(p)
        new.append(mapping[key])
    tri.extend(np.asarray(new)[f])
coords=np.asarray(coords)
T=np.asarray(tri)
H=interpolate(coords,B)
xyz=np.c_[coords,H]
edges=collections.Counter()
for f in tri:
    for m,n in zip(f,np.roll(f,-1)):
        if (n,m)in edges:del edges[n,m]
        else:edges[m,n]+=1
assert all(v==1 for v in edges.values())
E=np.asarray(list(edges))
area=.5*np.linalg.det(coords[T[:,1:]]-coords[T[:,:1]])
assert min(area)>1e-8 and abs(area.sum()-footprint.area)<1e-5
assert abs(np.linalg.norm(coords[E[:,0]]-coords[E[:,1]],axis=1).sum()-footprint.length)<1e-5
seam_mask=distance(points(coords),western)<.00001
dev=np.abs(H[seam_mask]-contact((coords[seam_mask]-ring[9])@W))
assert max(dev)<1e-5
all_errors=techos.validation(xyz,T,np.c_[xy,h])
Z0,Z1=techos.vol[537]
zb=techos.at(coords)
base=round(float(min(Z0,np.min(zb)-.23)),4)
v=read(geom/'Castillo'/'quiebro.json')['alta']
p=np.array(v['puntos'])
link=distance(points(p[:,:2]),southern)<.1
high=(dist_south<.6)&(h>94.57)
assert np.all((h>94.57)==high)
mark={
 'parte':537,'sector':'Frente oriental del mismo inmueble que el Teatro. DGC 40227, Fernán González 4. Visible desde Barbacana entre 0533 y 0538.',
 'creditos':'Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. IGN · © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. DGC 40227, INSPIRE Edificios y Direcciones, información derivada sin carácter oficial.',
 'nota':'Ajuste geométrico del vuelo de 13/09/2025. No se asigna uso a la planta ni se mide altura de huecos. El estudio de visibilidad del paño alto se documenta en Visibilidad.csv.',
 'entrada_SHA256':{'vuelo':sha(techos.cloud),'forma_535':sha(theater),'origen':sha(techos.base/'Volumenes_Catastro.json')},
 'anillo':ring.tolist(),'huella_m2':round(footprint.area,5),'cuerpo_previo_m':[Z0,Z1],
 'todos_clase6':stats(h),'distancia_vertical_absoluta_a_techo_anterior':stats(abs(h-Z1)),
 'filtro':'Retirada de 0,095 m de linderos para reducir superposición de fachadas y de 0,60 m del contacto sur con 0539. Las dos vertientes se eligen con control cruzado en cinco grupos de bloques de 1 m del mismo vuelo.',
 'retenidos_z_local':stats(h[sel]),'reservas_cruzadas_1_plano':one,'reservas_cruzadas_2_planos':two,
 'ajuste':{'ley':'Z = mínimo de los planos [c,a,b] con Z=c+aX+bY. En 1,65 m del borde 0535 se fuerza continuidad por transición suave al plano local del borde a pendiente transversal de −0,315.',
     'planos':B.round(9).tolist(),'residuo_absoluto_m':stats(errors[sel])},
 'enlace_castillo':{'retornos_altos_sobre_94_57':stats(h[high]),'distancia_al_lindero_m':stats(dist_south[high]),'cotas_de_cubierta_0539_en_borde':stats(p[link,2]),
     'decision':'La banda meridional alta se aproxima a la cota del vecino 0539. Mantener el límite catastral de las dos piezas. No prolongar la coronación alta en la franja de incidencia incierta.'},
 'enlace_teatro':{'coordenadas':seam.round(6).tolist(),'longitud_m':round(western.length,5),'vertices_controlados':int(seam_mask.sum()),'desfase_vertical_max_m':round(float(max(dev)),9)},
 'propuesta':{'base_m':base,'calados_apoyo_m':stats(zb-base),'cubierta_Z_local_m':stats(H),'vertices':len(xyz),'triangulos':len(T),
      'area_triangular_minima':round(float(min(area)),9),'superficie_horizontal_m2':round(float(sum(area)),6),
      'residuo_absoluto_m_de_malla_sobre_retenidos':stats(all_errors[sel]),'residuo_absoluto_m_de_malla_sobre_todo':stats(all_errors),
      'a_menos_de_25cm_de_todos':int(sum(all_errors<=.25)),'a_menos_de_25cm_de_retenidos':int(sum(all_errors[sel]<=.25))}}
write('Control_537.json',mark)
write('Faldon_537.json',{'puntos':xyz.round(7).tolist(),'tri':T.tolist(),'limite':E.tolist(),'base':base})
print(json.dumps(mark['propuesta'],ensure_ascii=False))
print('Reservas una y dos',one,two,'encuentro',mark['enlace_teatro'])
