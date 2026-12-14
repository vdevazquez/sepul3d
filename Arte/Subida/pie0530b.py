"""Segundo ensayo de contacto de 0530 a lo largo del primer tramo de la linde CP.
python pie0530b.py nube.npz --guardar
El resultado se emite en Pie0530B.json, distinto del primer ensayo Pie0530.json.
"""
from pie0530 import R,read,sha,save,stats,ajuste,antigua,nueva,xy,se,O,F,T,N,A,U,V,L,G
from scipy.optimize import least_squares
from scipy.spatial import Delaunay
import numpy as np,shapely as sg,sys,math,collections
def fuente(npz):
 P=np.load(npz);sel=(P['c']==2)&(P['x']>-14)&(P['x']<0)&(P['y']>14)&(P['y']<32)
 return np.column_stack([P[k][sel] for k in ('x','y','z')]).astype(float)
def banda(obs):
 s,e=se(obs[:,:2]).T
 z=obs[:,2]
 # Separar por lado y altura. El ajuste robusto utiliza las tendencias de los dos niveles de suelo.
 masks=[(s>-.8)&(s<12.5)&(e>.05)&(e<2.5)&(z>93.4)&(z<96.5),
        (s>-.5)&(s<12.5)&(e<-.19)&(e>-1.6)&(z>91)&(z<93.5)]
 def estimar(q,side):
  a=masks[side]&(abs(s-q)<1.9)
  w=np.exp(-.5*((s[a]-q)/.85)**2)
  X=np.column_stack([np.ones(a.sum()),s[a]-q,e[a]])
  assert len(X)>=5,(q,side,len(X))
  # La escasa cobertura transversal cerca de la linde exige regularizar la extrapolación.
  # El término penaliza una pendiente transversal superior a 1 cm por 10 cm sin apoyo de los datos.
  def obj(b):
   return np.r_[np.sqrt(w)*(X@b-z[a]),b[2]*np.ones(3)*.65]
  a0=least_squares(obj,[np.median(z[a]),0,0],loss='soft_l1',f_scale=.046)
  assert a0.success
  return a0.x,dict(n=int(a.sum()),mas_cercano_transversal_m=round(float(np.min(abs(e[a]))),4),coeficientes=a0.x.round(5).tolist())
 return estimar
def zona():
 celdas=[];boxes=[]
 for i in range(247,267):
  y=152.5-(i+.5)*.5
  xf=O[0]+(y-O[1])*T[0]/T[1]
  left=math.floor((xf-1.20)*2)/2;right=math.ceil((xf+.90)*2)/2
  if y>26.65:left=max(-10.5,left-.5);right-=.5
  if y<21.5:left=min(left,-5.5);right=-3.
  for j in range(int(left*2+305),int(right*2+305)):
   box=sg.box(j*.5-152.5,152.5-i*.5-.5,j*.5-152,152.5-i*.5)
   celdas.append([i,j]);boxes.append(box)
 region=sg.union_all(boxes);assert region.bounds==(-10.5,19.,-3.,29.)
 assert isinstance(region,sg.Polygon) and not region.interiors
 return celdas,region
def crear(obs):
 estimar=banda(obs);(b1,b2),control=ajuste(obs)
 celdas,union=zona()
 rim=list(union.exterior.coords)[:-1]
 assert all(math.isclose(math.dist(p,q),.50) for p,q in zip(rim,rim[1:]+rim[:1]))
 s0=(-3.5,19.);s1=(-9.5,29.);s2=(-10.,29.)
 def split_rim(start,end):
  i=rim.index(start);w=rim[i:]+rim[:i];return w[:w.index(end)+1]
 edge1=split_rim(s1,s0);edge2=split_rim(s0,s1)
 if (-5.5,19.0) not in edge1:edge1,edge2=edge2[::-1],edge1[::-1]
 assert edge1[1]==s2
 edge1=edge1[1:]
 verts=[];ids={};tri=[];sides=collections.Counter()
 def point(q,z):
  q=tuple(map(float,q))
  if q not in ids:ids[q]=len(verts);verts.append([*q,float(z)])
  else:assert abs(verts[ids[q]][2]-z)<1.e-5
  return ids[q]
 def add(pts):
  f=[ids[tuple(q)] for q in pts];a,b,c=np.array(pts)
  nz=float((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
  assert abs(nz)>1.e-8
  if nz<0:f[1],f[2]=f[2],f[1]
  tri.append([*f,0])
  for i,j in zip(f,f[1:]+f[:1]):sides[tuple(sorted((i,j)))]+=1
 for q,z in zip(rim,antigua(rim)):point(q,z)
 cuts=[(-1.39,.197,.025,.02),(-1.18,.195,.015,.07),(-.95,.192,-.020,.15),(-.68,.188,-.040,.50),(-.43,.178,-.065,.90),(-.245,.124,-.103,1.),(-.115,.030,-.142,1.),(.065,-.018,-.176,1.),(.34,-.018,-.176,1.),(.62,-.018,-.176,1.)]
 cuts.extend([(round(z,3),-.018,-.176,1.) for z in np.arange(.9,7.18,.28)])
 cuts.extend([(7.25,-.006,-.158,1.),(7.52,.016,-.140,1.),(7.80,.042,-.118,1.),(8.10,.072,-.092,1.),(8.4,.108,-.056,1.),(8.7,.159,-.012,1.),(9.0,.230,.055,1.),(9.3,.337,.147,1.),(9.6,.520,.274,1.),(9.88,.715,.411,1.)])
 high=[];low=[];fit=[]
 for s,em,en,r in cuts:
  p=tuple(xy(s,em));q=tuple(xy(s,en))
  zh=float(np.array([1.,s,em])@b1)
  zl=float((1-r)*zh+r*np.array([1.,s,en])@b2)
  if s>.65:
   fit1,d1=estimar(s,0);fit2,d2=estimar(s,1)
   t=min(1.,(s-.65)/.8)
   zh=(1-t)*zh+t*(fit1[0]+em*fit1[2]);zl=(1-t)*zl+t*(fit2[0]+en*fit2[2])
   fit.append(dict(s=s,calle=d1,bajo=d2))
  point(p,zh);point(q,zl);high.append(p);low.append(q)
 street=sg.Polygon(edge1+high);tier=sg.Polygon(edge2+low[::-1]);breakline=sg.Polygon([s0]+high+[s2,s1]+low[::-1])
 assert all(v.is_valid for v in [street,tier,breakline]),[sg.is_valid_reason(v) for v in [street,tier,breakline]]
 assert abs(street.area+tier.area+breakline.area-union.area)<1.e-8
 k=sg.contains_xy(union,*obs[:,:2].T);sample=obs[k]
 assert not sg.contains_xy(breakline,*sample[:,:2].T).any()
 def piece(polygon,up):
  q=sample[sg.contains_xy(polygon,*sample[:,:2].T)]
  assert np.all(q[:,2]>93 if up else q[:,2]<93),q
  boundary=list(polygon.exterior.coords)[:-1]
  pts=list(boundary)
  for x,y,z in q:
   point((x,y),z);pts.append((x,y))
  pts=np.array(pts)
  subdivisions=[]
  for face in Delaunay(pts).simplices:
   q0=pts[face]
   t=sg.Polygon(q0)
   if t.area>5.e-9 and polygon.covers(t):subdivisions.append(q0)
  rest=polygon.difference(sg.union_all([sg.Polygon(v) for v in subdivisions]))
  if rest.area>1.e-9:
   for face in sg.constrained_delaunay_triangles(rest).geoms:
    if face.area>1.e-9:subdivisions.append(np.array(face.exterior.coords)[:-1])
  assert abs(sum(sg.Polygon(v).area for v in subdivisions)-polygon.area)<1.e-7,(up,sum(sg.Polygon(v).area for v in subdivisions),polygon.area)
  for v in subdivisions:add(v)
 piece(street,True);piece(tier,False)
 add([s0,high[0],low[0]])
 for i in range(len(high)-1):
  add([high[i],low[i],high[i+1]]);add([high[i+1],low[i],low[i+1]])
 add([high[-1],low[-1],s1]);add([high[-1],s1,s2])
 rim_edges={tuple(sorted((ids[u],ids[w]))) for u,w in zip(rim,rim[1:]+rim[:1])}
 assert all(n==(1 if edge in rim_edges else 2) for edge,n in sides.items())
 assert rim_edges<=sides.keys()
 V0=np.array(verts);p=[sg.Polygon(v[:,:2]) for v in V0[np.array(tri)[:,:3]]]
 assert abs(sum(t.area for t in p)-union.area)<1.e-7
 assert sg.union_all(p).symmetric_difference(union).area<1.e-7
 patch=dict(celdas=celdas,vertices=verts,triangulos=tri)
 z0=antigua(sample[:,:2]);z1=nueva(sample[:,:2],patch);w=sample[:,2]
 assert np.max(abs(z1-w))<1.e-7
 r=np.array(rim);assert np.max(abs(nueva(r,patch)-antigua(r)))<1.e-7
 def ids_many(r):return [ids[tuple(q)] for q in r]
 eje=sg.LineString(next(v[2] for v in read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json') if int(v[-1])==292662915))
 resumen=dict(origen=[437250,4572050,900],codigo_crs='EPSG:25830',ubicacion='F0530-00-000 y linde CP hasta el primer cambio de dirección',metodo='Dos líneas de cambio de nivel en la cara interior y empalme con el patio. Caras orientadas hacia arriba. Se preserva todo el contorno regular del recorte de 50 cm por lado. El paño es un recurso de interpolación provisional, sin paso nuevo ni acreditación del material ni de la posición precisa de un muro.',origen_s_e=O.tolist(),direccion_s=T.tolist(),direccion_exterior_e=N.tolist(),calle_y_patio=control,vertices_lado_alto=ids_many(high),vertices_lado_bajo=ids_many(low),borde=ids_many(rim),celdas=len(celdas),area_m2=union.area,vertices=len(verts),triangulos=len(tri),area_minima_en_planta_m2=min(q.area for q in p),apoyos=sample.round(5).tolist(),residuo_clase2_m=dict(inicial=stats(z0-w),ensayo=stats(z1-w)),ajuste_ampliacion=fit,separacion_eje_m=round(union.distance(eje),5),credito=read(R/'control.json')['credito'])
 return patch,resumen
if __name__=='__main__':
 obs=fuente(sys.argv[1]);patch,d=crear(obs)
 print(d['residuo_clase2_m'],d['area_minima_en_planta_m2'])
 print('celdas',d['celdas'],'puntos',d['vertices'],'triángulos',d['triangulos'],'dist eje',d['separacion_eje_m'])
 if '--guardar' in sys.argv:
  save('Pie0530B.json',patch);d['sha256_malla']=sha(R/'Pie0530B.json');d['sha256_recorte']=sha(sys.argv[1]);save('control_0530b.json',d)
