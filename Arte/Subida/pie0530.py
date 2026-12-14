"""Ensayo independiente de contacto en el extremo de F0530-00-000.
python pie0530.py nube.npz [--guardar]
Paquetes NumPy, Shapely 2.2 y SciPy. Solo escribe en el directorio de este script.
"""
from pathlib import Path
import numpy as np,sys,json,collections,math,hashlib,copy
from scipy.optimize import least_squares
from scipy.spatial import Delaunay
import shapely as sg
R=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text('utf8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,v):(R/name).write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n','utf8')
G=read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
grid=np.array(read(R.parent/'Nube/suelo2025.json'))
A,B,C,D=np.array(G[530][1][0])[:4]
L=np.linalg.norm(B-A);U=(B-A)/L;V=np.array([-U[1],U[0]])
# Dos vértices de la linde del patio situado detrás del edificio. INSPIRE CP, 40227, edición 21/08/2026.
O=np.array([-4.2380,20.4110]);F=np.array([-7.6675,26.6710]);T=(F-O)/np.linalg.norm(F-O);N=np.array([-T[1],T[0]])
def se(q):return np.array([(q-O)@T,(q-O)@N]).T
def xy(s,e):return O+s*T+e*N
def antigua(p):
 p=np.asarray(p);f=2*(152.5-p[:,1]);l=2*(p[:,0]+152.5);i=f.astype(int);j=l.astype(int);u=f-i;r=l-j;g=grid
 return np.where(u+r<=1,g[i,j]*(1-u-r)+g[i,j+1]*r+g[i+1,j]*u,g[i+1,j+1]*(u+r-1)+g[i,j+1]*(1-u)+g[i+1,j]*(1-r))
def nueva(p,patch,dtype=np.float64):
 p=np.asarray(p)
 out=antigua(p);q=np.array(patch['vertices'],dtype=dtype).astype(float);faces=np.array(patch['triangulos'])[:,:3]
 assigned=np.zeros(len(p),bool)
 for a,b,c in q[faces]:
  u,v=((p-a[:2])@np.linalg.inv(np.array([b[:2]-a[:2],c[:2]-a[:2]]))).T
  k=(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.00000001)&~assigned
  out[k]=a[2]+(b[2]-a[2])*u[k]+(c[2]-a[2])*v[k]
  assigned[k]=True
 return out
def stats(v):
 return dict(n=len(v),**{k:round(float(x),6) for k,x in zip(['mediana','p95','maximo'],np.percentile(abs(v),[50,95,100]))}) if len(v) else None
def fuente(npz):
 P=np.load(npz);sel=(P['c']==2)&(P['x']>-11)&(P['x']<0)&(P['y']>14)&(P['y']<28)
 return np.column_stack([P[k][sel] for k in ('x','y','z')]).astype(float)
def ajuste(obs):
 s,e=se(obs[:,:2]).T
 z=obs[:,2]
 arriba=(s>-2.25)&(s<1.6)&(e>.05)&(e<1.8)&(z>93.4)&(z<94.5)
 abajo=(s>-.56)&(s<2.10)&(e<-.19)&(e>-1.9)&(z>91)&(z<92.05)
 planes=[];controle={}
 X=np.column_stack([np.ones(len(s)),s,e])
 for k,idx in [('calle',arriba),('patio',abajo)]:
  def solve(mask):return least_squares(lambda a:X[mask]@a-z[mask],np.linalg.lstsq(X[mask],z[mask],rcond=None)[0],loss='soft_l1',f_scale=.035).x
  b=solve(idx);planes.append(b)
  res=[]
  for j in np.flatnonzero(idx):
   keep=idx.copy();keep[j]=False
   res.append(float(X[j]@solve(keep)-z[j]))
  controle[k]=dict(n=int(idx.sum()),plano=b.round(7).tolist(),error_al_retirar_cada_eco_m=stats(np.array(res)),error_en_ajuste_m=stats(X[idx]@b-z[idx]))
 return planes,controle
def crear(obs,exactos=True):
 (b1,b2),control=ajuste(obs)
 # Ventana de 2,5 m de lado. Se conserva cada lado de 50 cm del contorno sin subdividirlo.
 celdas=[[i,j] for i in range(262,267) for j in range(294,299)]
 union=sg.union_all([sg.box(j*.5-152.5,152.5-i*.5-.5,j*.5-152,152.5-i*.5) for i,j in celdas])
 assert union.bounds==(-5.5,19.,-3.,21.5)
 rim=list(union.exterior.coords)[:-1]
 assert len(rim)==20
 # La línea alta sigue la fachada por dentro unos 2 cm y toma el límite del patio.
 # El pequeño cambio de alineación se absorbe detrás de la cara de calle.
 # En dirección sur, el nivel bajo pierde apoyo y vuelve a la rasante bajo la casa.
 s0=(-3.5,19.);s1=(-5.,21.5)
 def split_rim(start,end):
  i=rim.index(start);w=rim[i:]+rim[:i];return w[:w.index(end)+1]
 edge1=split_rim(s1,s0);edge2=split_rim(s0,s1)
 if (-5.5,19.0) not in edge1:edge1,edge2=edge2[::-1],edge1[::-1]
 verts=[];ids={};tri=[];sides=collections.Counter()
 def point(q,z):
  q=tuple(map(float,q))
  if q not in ids:ids[q]=len(verts);verts.append([*q,float(z)])
  else:assert abs(verts[ids[q]][2]-z)<1.e-5
  return ids[q]
 def add(pts):
  f=[ids[tuple(q)] for q in pts]
  a,b,c=np.array(pts)
  nz=float((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
  assert abs(nz)>1.e-8
  if nz<0:f[1],f[2]=f[2],f[1]
  tri.append([*f,0])
  for i,j in zip(f,f[1:]+f[:1]):sides[tuple(sorted((i,j)))]+=1
 for q,z in zip(rim,antigua(rim)):point(q,z)
 # Sección de estudio geométrica. Ni el ancho de la unión ni la forma de la esquina son medidas de fábrica.
 cuts=[(-1.39,.197,.025,.02),(-1.18,.195,.015,.07),(-.95,.192,-.020,.15),(-.68,.188,-.040,.50),(-.43,.178,-.065,.90),(-.245,.124,-.103,1.),(-.115,.030,-.142,1.),(.065,-.018,-.176,1.),(.34,-.018,-.176,1.),(.62,-.018,-.176,1.),(.9,-.018,-.176,1.),(1.09,-.018,-.176,1.)]
 high=[];low=[]
 for s,em,en,r in cuts:
  p=tuple(xy(s,em));q=tuple(xy(s,en))
  zh=float(np.array([1.,s,em])@b1)
  zl=float((1-r)*zh+r*np.array([1.,s,en])@b2)
  point(p,zh);point(q,zl);high.append(p);low.append(q)
 street=sg.Polygon(edge1+high);tier=sg.Polygon(edge2+low[::-1]);breakline=sg.Polygon([s0]+high+[s1]+low[::-1])
 assert all(v.is_valid for v in [street,tier,breakline])
 assert abs(street.area+tier.area+breakline.area-union.area)<1.e-8
 k=sg.contains_xy(union,*obs[:,:2].T);sample=obs[k]
 assert not sg.contains_xy(breakline,*sample[:,:2].T).any()
 def piece(polygon,up):
  q=sample[sg.contains_xy(polygon,*sample[:,:2].T)]
  assert np.all(q[:,2]>93 if up else q[:,2]<92)
  boundary=list(polygon.exterior.coords)[:-1]
  pts=list(boundary)
  if exactos:
   for x,y,z in q:
    point((x,y),z);pts.append((x,y))
  pts=np.array(pts)
  subdivisions=[]
  for face in Delaunay(pts).simplices:
   q0=pts[face]
   t=sg.Polygon(q0)
   if polygon.covers(t):subdivisions.append(q0)
  assert abs(sum(sg.Polygon(v).area for v in subdivisions)-polygon.area)<1.e-7,(up,sum(sg.Polygon(v).area for v in subdivisions),polygon.area)
  for v in subdivisions:add(v)
 piece(street,True);piece(tier,False)
 add([s0,high[0],low[0]])
 for i in range(len(high)-1):
  add([high[i],low[i],high[i+1]]);add([high[i+1],low[i],low[i+1]])
 add([high[-1],low[-1],s1])
 rim_edges={tuple(sorted((ids[u],ids[w]))) for u,w in zip(rim,rim[1:]+rim[:1])}
 assert all(n==(1 if edge in rim_edges else 2) for edge,n in sides.items())
 assert rim_edges<=sides.keys()
 V0=np.array(verts);p=[sg.Polygon(v[:,:2]) for v in V0[np.array(tri)[:,:3]]]
 assert abs(sum(t.area for t in p)-union.area)<1.e-7
 assert sg.union_all(p).symmetric_difference(union).area<1.e-7
 patch=dict(celdas=celdas,vertices=verts,triangulos=tri)
 z0=antigua(sample[:,:2]);z1=nueva(sample[:,:2],patch);w=sample[:,2]
 if exactos:assert np.max(abs(z1-w))<1.e-7
 r=np.array(rim)
 assert np.max(abs(nueva(r,patch)-antigua(r)))<1.e-7
 lateral=[]
 ss=np.linspace(3.,L,1000)
 for d in [0,.03,.10,.20,.2751,.3,.35,.40,.45,.5,.75,1]:
  P=A+ss[:,None]*U+d*V;z=antigua(P);b=nueva(P,patch);f=nueva(P,patch,np.float32)
  k=ss>3.75
  def st(y):return dict(cotas_m=[round(float(t),4) for t in [y[k].min(),y[k].max()]],salto_max_5cm_m=round(float(np.max(abs(y[22:]-y[:-22]))),6),salto_max_1cm_m=round(float(np.max(abs(y[4:]-y[:-4]))),6))
  lateral.append(dict(distancia_m=d,inicial=st(z),ensayo=st(b),error_f32_m=round(float(max(abs(f-b))),7)))
 def ids_many(r):return [ids[tuple(q)] for q in r]
 resumen=dict(origen=[437250,4572050,900],codigo_crs='EPSG:25830',ubicacion='F0530-00-000 y comienzo de la linde posterior',metodo='Doble línea en la cara interior y empalme con el patio. Caras orientadas hacia arriba. La malla exterior mantiene sus 20 lados de 50 cm sin subdividir. El paño es un recurso de interpolación provisional, sin paso nuevo ni acreditación del material ni de la posición precisa de un muro.',origen_s_e=O.tolist(),direccion_s=T.tolist(),direccion_exterior_e=N.tolist(),calle_y_patio=control,vertices_lado_alto=ids_many(high),vertices_lado_bajo=ids_many(low),borde=ids_many(rim),celdas=len(celdas),area_m2=union.area,vertices=len(verts),triangulos=len(tri),area_minima_en_planta_m2=min(q.area for q in p),apoyos=sample.round(5).tolist(),residuo_clase2_m=dict(inicial=stats(z0-w),ensayo=stats(z1-w)),lateral=lateral,credito=read(R/'control.json')['credito'])
 return patch,resumen
if __name__=='__main__':
 obs=fuente(sys.argv[1]);patch,d=crear(obs)
 print(d['calle_y_patio'],d['residuo_clase2_m'],d['area_minima_en_planta_m2'])
 print('celdas',d['celdas'],'puntos',d['vertices'],'triángulos',d['triangulos'])
 for a in d['lateral']:print(a)
 if '--guardar' in sys.argv:
  save('Pie0530.json',patch);d['sha256_malla']=sha(R/'Pie0530.json');d['sha256_recorte']=sha(sys.argv[1]);save('control_0530.json',d)
