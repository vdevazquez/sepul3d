"""Contraste en Barbacana 2. Solo se escribe en la carpeta de este ensayo."""
from pathlib import Path
import collections, json, hashlib
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import Delaunay
import shapely as sh
D=Path(__file__).resolve().parent
def read(name):return json.loads((D/name).read_text())
def save(name,v):(D/name).write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def sha(name):return hashlib.sha256((D/name).read_bytes()).hexdigest()
M=np.array(read('../../Nube/suelo2025.json'))
P=np.loadtxt(D/'Observaciones.csv',delimiter=';',skiprows=1)
x,y,z,c=P[:,:4].T
B=read('../../Geometria/mobiliario_terraza.json')
c2=c==2
c3=(c==3)&(x>50.29)&(x<50.81)&(y>-2.25)&(y<3.51)&(z>78.55)&(z<79.3)
assert c3.sum()==23
def rms(w):
 a=np.abs(w)
 return dict(n=len(a),mediana=round(float(np.median(a)),6),p95=round(float(np.percentile(a,95)),6),maximo=round(float(np.max(a)),6))
def regular(q):
 j,i=(q[:,0]+152.5)*2,(152.5-q[:,1])*2
 a,b=i.astype(int),j.astype(int);v,u=j-b,i-a
 return np.where(u+v<=1,M[a,b]*(1-u-v)+M[a+1,b]*u+M[a,b+1]*v,M[a+1,b+1]*(u+v-1)+M[a+1,b]*(1-v)+M[a,b+1]*(1-u))
def alturas(q,pie,precision='float64'):
 h=regular(q)
 V=np.asarray(pie['vertices'],dtype=precision).astype(float)
 used=np.zeros(len(q),bool)
 for a,b,d in V[np.asarray(pie['triangulos'])[:,:3]]:
  u,v=np.linalg.solve(np.stack([b[:2]-a[:2],d[:2]-a[:2]],axis=1),(q-a[:2]).T)
  hit=(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1+1.e-8)&~used
  h[hit]=a[2]+u[hit]*(b[2]-a[2])+v[hit]*(d[2]-a[2])
  used|=hit
 return h,used
def ajuste(seleccion):
 a=P[seleccion,:3]
 X=np.c_[np.ones(len(a)),a[:,0]-50,a[:,1]]
 fit=lambda s:least_squares(lambda p:X[s]@p-a[s,2],[78.,0.,0.],loss='soft_l1',f_scale=.025).x
 b=fit(np.ones(len(a),bool)); errores=[]
 for m in np.array_split(np.argsort(a[:,1]),5):
  train=np.setdiff1d(np.arange(len(a)),m)
  errores.extend(X[m]@fit(train)-a[m,2])
 return lambda x,y:float(b@[1,x-50,y]),dict(plano=b.round(9).tolist(),residuos_m=rms(X@b-a[:,2]),cinco_bandas_retenidas_m=rms(np.array(errores)))
def analizar():
 # El instante de pulso permite identificar dos pasadas de espejo de una misma faja.
 rows=[]
 for t in (441803598.098,441803598.101):
  s=c3&(P[:,6]>=t)&(P[:,6]<t+.001)
  a=P[s];e=np.c_[np.ones(len(a)),a[:,1]]
  b=np.linalg.lstsq(e,a[:,0],rcond=None)[0]
  ndvi=(a[:,14]-a[:,11])/(a[:,14]+a[:,11])
  rows.append(dict(tiempo_gps_extremos=[float(min(a[:,6])),float(max(a[:,6]))],n=len(a),unicos=int(sum(a[:,5]==1)),faja=np.unique(a[:,7]).astype(int).tolist(),
                   recta_X_a_mas_bY=b.round(8).tolist(),residuo_X_m=rms(e@b-a[:,0]),
                   Y_min_max_m=[float(min(a[:,1])),float(max(a[:,1]))],ndvi_mediana=round(float(np.median(ndvi)),4)))
 assert sum(q['n'] for q in rows)==sum(c3)
 q=c2&(x>=49.7)&(x<=51.6)&(y>=-2.25)&(y<=3.51)
 return dict(barridos_clase3=rows,ndvi_mediana_suelo_junto_al_borde=round(float(np.median((P[q,14]-P[q,11])/(P[q,14]+P[q,11]))),4),
   cautela='NPC01. El color y la alineación con el barrido no identifican el material ni la posición del canto. Ninguna clase 3 pasa a ser suelo.')
def construir():
 # Las clases 2 se separan por dos bandas de apoyo, nunca por la altura de la malla.
 banda=c2&(y>-2.75)&(y<3.51)
 bajo,ctlb=ajuste(banda&(x>48.5)&(x<50.63))
 alto,ctla=ajuste(banda&(x>51.1)&(x<52.44))
 # Contorno a pasos de 0,50. El ensanche evita un eco a 17 mm de la junta este.
 cells=[[i,j] for i in range(297,310) for j in range(405,409 if i>=302 else 408)]
 union=sh.union_all([sh.box(j*.5-152.5,152.-i*.5,j*.5-152.,152.5-i*.5) for i,j in cells])
 assert union.bounds==(50.,-2.5,52.,4.) and union.is_valid and not union.interiors
 ring=list(union.exterior.coords)[:-1]
 assert all(np.isclose(np.linalg.norm(np.subtract(a,b)),.5) for a,b in zip(ring,ring[1:]+ring[:1]))
 obs=P[c2&sh.contains_xy(union,x,y),:3]
 V=[]; ids={};F=[];edges=collections.Counter();tipos=[]
 def vert(x,y,z):
  a,b,h=round(float(x),8),round(float(y),8),round(float(z),8)
  if (a,b) not in ids:ids[a,b]=len(V);V.append([a,b,h])
  else:assert abs(V[ids[a,b]][2]-h)<1.e-7
  return a,b
 def face(t,tipo):
  a,b,d=[ids[tuple(p)] for p in t]
  p,q,r=np.array(V)[[a,b,d],:2]
  det=np.linalg.det(np.stack([q-p,r-p]))
  assert abs(det)>1.e-8
  if det<0:b,d=d,b
  F.append([a,b,d,0]);tipos.append(tipo)
  for u,v in [(a,b),(b,d),(d,a)]:edges[tuple(sorted((u,v)))]+=1
 for pt,h in zip(ring,regular(np.asarray(ring))):vert(*pt,h)
 for p in obs:vert(*p)
 def raw(qx):
  p,=obs[obs[:,0]==qx]
  return vert(*p)
 # Al sur no se supone que continúe el murete. Conexión ancha, de pendiente
 # desconocida, entre las líneas de ecos bajos y altos realmente observados.
 left=[(50.5,-2.5)];right=[(51.,-2.5)]
 for l,r in [(50.586,51.402),(50.572,51.384),(50.557,51.368),(50.545,51.351)]:
  left.append(raw(l));right.append(raw(r))
 corregir=78.379-bajo(50.545,-1.095)
 for yy in [-.641,-.225,.193]:
  t=(yy+1.095)/1.625
  xl=50.545+t*(50.572-50.545)
  left.append(vert(xl,yy,bajo(xl,yy)+(1-t)*corregir))
 right.extend([raw(qx) for qx in [51.332,51.314,51.277,51.259,51.241,51.223]])
 # En la franja modelada se toma el pie geométrico del ensayo existente.
 # El borde alto sigue la línea de clase 2 hasta Y 1,857. La parte de
 # mayor inclinación se recoge bajo el tablero a partir de Y 2,01.
 for yy in [.53,.85,1.22,1.6,2.01,2.4,2.8,3.2,3.55]:
  xl=50.46+(2.01-yy)*.112/1.48 if yy<=2.01 else 50.46+(2.01-yy)*.09/1.97
  left.append(vert(xl,yy,bajo(xl,yy)))
  if yy>=2.01:
   xr=xl+.216
   right.append(vert(xr,yy,alto(xr,yy)))
 left.append((50.5,4.));right.append((51.,4.))
 def arco(a,b,por):
  for order in [ring,ring[::-1]]:
   k=order.index(a);q=order[k:]+order[:k];q=q[:q.index(b)+1]
   if por in q:return q
  raise ValueError(por)
 oeste=sh.Polygon(left+arco(left[-1],left[0],(50.,0.))[1:-1])
 este=sh.Polygon(right+arco(right[-1],right[0],(52.,0.))[1:-1])
 cambio=sh.Polygon(left+right[::-1])
 assert all(q.is_valid for q in (oeste,este,cambio))
 assert not sh.contains_xy(cambio,*obs[:,:2].T).any()
 for nombre,area in [('calle',oeste),('enlace',cambio),('alto',este)]:
  puntos=list(area.exterior.coords)[:-1]+[tuple(p) for p in obs[sh.contains_xy(area,*obs[:,:2].T),:2]]
  pts=np.array(puntos)
  t=[sh.Polygon(pts[f]) for f in Delaunay(pts).simplices]
  t=[p for p in t if p.area>1e-8 and area.covers(p)]
  resto=area.difference(sh.union_all(t))
  if resto.area>1.e-9:t.extend(p for p in sh.constrained_delaunay_triangles(resto).geoms if p.area>1e-9)
  assert abs(sum(p.area for p in t)-area.area)<1.e-7
  for p in t:face(list(p.exterior.coords)[:-1],nombre)
 contorno={tuple(sorted((ids[k],ids[l]))) for k,l in zip(ring,ring[1:]+ring[:1])}
 assert all(n==(1 if e in contorno else 2) for e,n in edges.items()) and contorno<=edges.keys()
 assert set(np.array(F)[:,:3].flatten())==set(range(len(V)))
 for tipo in ['float64','float32']:
  tv=np.array(V,dtype=tipo).astype(float)[np.array(F)[:,:3]]
  assert np.min(np.linalg.det(tv[:,1:,:2]-tv[:,:1,:2]))>1.e-8
  polys=[sh.Polygon(q[:,:2]) for q in tv]
  assert abs(sum(p.area for p in polys)-union.area)<1.e-7
  assert sh.union_all(polys).symmetric_difference(union).area<1.e-7
 pie=dict(celdas=cells,vertices=V,triangulos=F)
 support=obs[:,:2]
 z0=regular(support)
 z1,k=alturas(support,pie);assert k.all() and max(abs(z1-obs[:,2]))<1.e-7
 zr,k=alturas(np.array(ring),pie);assert k.all() and max(abs(zr-regular(np.array(ring))))<1.e-7
 z2,k=alturas(support,pie,'float32');assert k.all() and max(abs(z2-obs[:,2]))<1.e-5
 n=sh.LineString(next(q[2] for q in read('../../../BaseOriginal/Base_Sepulveda/Calles_OSM.json') if int(q[-1])==32451172))
 gradientes=np.linalg.norm(np.linalg.solve(tv[:,1:,:2]-tv[:,:1,:2],(tv[:,1:,2]-tv[:,:1,2])[...,None])[...,0],axis=1)
 # Área del paño fuera del contorno con 0,257 m de separación. La tolerancia
 # de discretización de los arcos del buffer es inferior a 0,02 mm.
 excluida=sh.union_all([sh.Polygon(p['puntos']) for p in B]).buffer(.257,quad_segs=96)
 disponibles=[p.difference(excluida).area for p in polys]
 mayor=max(float(g) for g,a in zip(gradientes,disponibles) if a>1e-8)
 excesiva=sum(a for a,g in zip(disponibles,gradientes) if g>1.15)
 assert excesiva<1.e-7 and mayor<1.15
 cercania=[]
 for sitio in [[50.27,.33],[50.46,2.01],[50.572,.53],[50.0710713,-1.4773492],[51.01,1.75]]:
  q=P[c2,:3];distancia=np.linalg.norm(q[:,:2]-sitio,axis=1)
  cercania.append(dict(xy=sitio,eco_cercano=q[np.argmin(distancia)].tolist(),distancia_m=round(float(min(distancia)),6)))
 cambios=[]
 for p,previo in zip(B,[2.4535,1.9458,.5874],strict=True):
  q=np.array([p['puntos'][0]])
  a=regular(q)[0];b=alturas(q,pie,'float32')[0][0]
  cambios.append(dict(xy=q[0].tolist(),anterior=round(float(a),6),nuevo=round(float(b),6),alto_anterior=previo,alto_para_mismo_techo=round(float(previo+a-b),5)))
 informe=dict(fecha='2026-12-14',vuelo='2025-09-13',epsg=25830,origen_m=[437250,4572050,900],
  creditos='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL. Eje © OpenStreetMap contributors ODbL 1.0.',
  datos={name:sha(name) for name in ['terreno.py','recortar.py','Observaciones.csv','../../Nube/suelo2025.json','../../Geometria/mobiliario_terraza.json','../../../BaseOriginal/Base_Sepulveda/Calles_OSM.json']},
  metodo='Cota local Z=a+b(X−50)+cY, ajuste robusto en clase 2. Dos interpolaciones y un enlace provisional entre niveles.',
  plano_bajo=ctlb,plano_alto=ctla,clasificacion=analizar(),celdas=len(cells),area_m2=union.area,vertices=len(V),caras=len(F),
  caras_por_ambito=dict(collections.Counter(tipos)),minima_area_XY_float32_m2=round(min(p.area for p in polys),8),area_solape_m2=0.,
  superficie_exterior_a_radio_0257_m2=round(sum(disponibles),7),pendiente_maxima_exterior_a_radio_0257=round(mayor,7),area_exterior_sobre_115_por_ciento_m2=round(excesiva,7),
  maxima_pendiente_por_ambito={k:round(float(max(gradientes[np.array(tipos)==k])),5) for k in sorted(set(tipos))},
  distancia_eje_al_pie_modelado_m=round(n.distance(sh.LineString([B[2]['puntos'][1],B[2]['puntos'][0],B[1]['puntos'][0]])),6),
  cruce_eje_con_limite_de_interpolacion_sur_xy=list(n.intersection(sh.LineString(left)).coords)[0],cercania_clase_2=cercania,
  contorno=[ids[p] for p in ring],bajo=[ids[p] for p in left],alto=[ids[p] for p in right],anclajes=cambios,
  ecos_clase2=obs.tolist(),residuos_suelo_m=dict(antes=rms(z0-obs[:,2]),despues=rms(z1-obs[:,2]),despues_float32=rms(z2-obs[:,2])))
 return pie,informe
if __name__=='__main__':
 pie,informe=construir()
 if not (D/'Pie0817.json').exists() or read('Pie0817.json')!=pie:save('Pie0817.json',pie)
 informe['sha256_malla']=sha('Pie0817.json')
 save('Control.json',informe)
 for k in ['clasificacion','celdas','vertices','caras','maxima_pendiente_por_ambito','residuos_suelo_m','anclajes','sha256_malla']:print(k,informe[k])
