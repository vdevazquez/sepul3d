"""Cubiertas en la plaza del Trigo. NumPy, SciPy y Shapely 2.2.0. No consulta imágenes en red.
python Arte/Trigo/levantamiento.py /ruta/nube.npz
"""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from shapely import contains_xy,Polygon,LineString,box,constrained_delaunay_triangles
from shapely.ops import split
from shapely import unary_union
from collections import Counter
import json,sys,math

root=Path(__file__).parent.resolve()
read=lambda p: json.loads(p.read_text(encoding="utf-8"))
huellas=read(root.parents[1]/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json')
alturas=read(root.parent/'Geometria'/'volumenes.json')
raw=np.load(sys.argv[1])
x,y,z,c=[raw[k] for k in 'xyzc']
mask=(x>-10)&(x<55)&(y>-62)&(y<-20)
xy=np.c_[x[mask],y[mask]].astype(float)
z,c=z[mask].astype(float),c[mask]
techos={};informe={}
def pol(k): return Polygon(huellas[k][1][0])
def salvar(name,data): (root/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
def cortes(poly,normal,abscisa):
 d=normal/np.linalg.norm(normal)
 p=normal*abscisa/(normal@normal)
 v=np.array([-d[1],d[0]])
 return [g for g in split(poly,LineString([p-v*250,p+v*250])).geoms if g.area>1e-8]

def malla(poly,caras,matriz):
 # Triangulación de cada faldón conservando las aristas compartidas.
 index={};xyz=[];faces=[];lim=Counter();area=0
 def add(u,v):
  nonlocal index
  k=tuple(np.round([u,v],7))
  if k not in index:
   x,y=matriz(k);index[k]=len(xyz)
   xyz.append([round(x,6),round(y,6),round(float(min(p[0]*u+p[1]*v+p[2] for p in caras)),6)])
  return index[k]
 piezas=[poly]
 if len(caras)>1:
  u,v,t=caras[0]-caras[1]
  piezas=cortes(poly,np.array([u,v]),-t)
 for pedazo in piezas:
  for a in constrained_delaunay_triangles(pedazo).geoms:
   idx=[add(*point) for point in a.exterior.coords[:3]]
   if not a.exterior.is_ccw:idx.reverse()
   assert len(set(idx))==3
   faces.append(idx);area+=a.area
   for f,t in zip(idx,idx[1:]+idx[:1]):
    if (t,f) in lim:del lim[t,f]
    else:lim[f,t]+=1
 assert abs(area-poly.area)<1.e-6 and all(n==1 for n in lim.values())
 assert abs(sum(math.dist(xyz[i][:2],xyz[j][:2]) for i,j in lim)-poly.length)<1.e-4
 return dict(puntos=xyz,tri=faces,limite=list(lim))

def marco(a,b):
 A=np.array(a);u=(np.array(b)-A)/math.dist(a,b)
 T=np.array([u,[-u[1],u[0]]])
 return lambda p:(p-A)@T.T,lambda p:p@T+A
def resumen(v):
 return {k:round(float(s),4) for k,s in zip(('mediana','p95','maximo'),np.percentile(np.abs(v),[50,95,100]))}
def estimar(nombre,ids,poly,coord,inversa,zmin,guess,base,margin=.30):
 # Recorte antes del reparto, sin confundir los ecos de medianera o fachada con el tejado.
 uv=coord(xy);adentro=contains_xy(poly.buffer(-margin),*uv.T)
 uso=adentro & (c==6)&(z>=zmin)
 pts=np.c_[uv[uso],np.ones(uso.sum())]
 Z=z[uso];assert len(Z)>9
 idx=np.random.default_rng(4130+ids[0]).permutation(len(pts))
 test=idx[::5];train=np.delete(idx,np.arange(0,len(idx),5))
 assert not set(test)&set(train)
 def evalua(v,ii):return np.min(pts[ii]@v.reshape(-1,3).T,axis=1)-Z[ii]
 fit=least_squares(evalua,np.array(guess).ravel(),args=(train,),loss='cauchy',f_scale=.09,max_nfev=500)
 coefs=fit.x.reshape(-1,3)
 assert fit.success and np.max(np.linalg.norm(coefs[:,:2],axis=1))<.82
 delta=evalua(fit.x,test)
 brutos=np.zeros(len(test))
 for k in ids:
  grupo=contains_xy(pol(k),*xy[uso][test].T)
  brutos[grupo]=alturas[k][1]-Z[test][grupo]
 datos=malla(poly,coefs,inversa)
 techos[nombre]={'z_base_m':base,**datos}
 informe[nombre]={'partes':ids,'area_m2':round(poly.area,3),'margen_interior_m':margin,'umbral_minimo_z_local_m':zmin,
 'ecos_en_recorte':int(adentro.sum()),'ecos_altos_clase_6':len(pts),'entrenamiento':len(train),'prueba':len(test),
 'plano_u_v_z':np.round(coefs,7).tolist(),'datos_iniciales_m':resumen(brutos),'residuo_validacion_m':resumen(delta),
 'observaciones_fuera_de_50_cm':int((np.abs(delta)>.50).sum())}
 print(nombre,len(pts),np.round(coefs,4).tolist(),resumen(delta))

for nombre,ids,a,b,z0,guess in [
 ('Trigo2',[549,550],[28.35,-49.48],[20.86,-50.21],83.35,[[0,.44,84.12],[-.07,-.41,87.43]]),
 ('Trigo9',[552],[45.77,-37.88],[40.77,-41.27],84.6,[[0,.505,84.94],[0,-.52,90.68]])]:
 uv,xy0=marco(a,b)
 shape=unary_union([Polygon(uv(np.array(pol(k).exterior.coords))) for k in ids])
 estimar(nombre,ids,shape,uv,xy0,z0,guess,min(alturas[k][0] for k in ids))
 informe[nombre].update({'inicio':a,'extremo':b,'ancho_m':round(math.dist(a,b),5)})
uv,xy0=marco([-1.64,-31.12],[4.98,-38.86])
def local(k):return Polygon(uv(np.array(pol(k).exterior.coords)))
frente=local(545).intersection(box(-30,-2,8.52,7.56))
retorno=local(545).intersection(box(-30,7.56,30,30))
lateral=local(543).intersection(box(-30,6.375,30,30))
ala=unary_union([local(545),local(543)]).difference(unary_union([frente,retorno,lateral])).intersection(box(-1,-1,10.94,15)).simplify(.000001)
# La pieza estrecha se estima también con sus ecos vecinos de 0544.
estimacion=unary_union([local(544),frente],grid_size=.000001)
estimar('Trigo4',[544,545],estimacion,uv,xy0,86.6,[[-.03,.33,87.25],[0,-.42,91.74]],76.8,margin=.19)
techos['Trigo4']={**malla(frente,np.array(informe['Trigo4']['plano_u_v_z']),xy0),'z_base_m':76.8}
informe['Trigo4']['area_sustituida_m2']=round(frente.area,4)
for name,poly,cut,init in [('Fondo4',retorno,86.90,[[0,-.27,90.55]]),('Fondo5',lateral,86.7,[[0,-.26,90.2]]),('Medianera45',ala,84.6,[[-.06,.02,85.62]])]:
 estimar(name,[543,545],poly,uv,xy0,cut,init,76.15,margin=.09)
for n in ('Trigo4','Fondo4','Fondo5','Medianera45'):
 informe[n].update(inicio=[-1.64,-31.12],extremo=[4.98,-38.86])
# El núcleo de 0543 contrasta con su límite y con las piezas inmediatas. No cuenta casas.
desfase={}
for k in (543,541,544,545):
 info={}
 for margen in [0,.5,1]:
  P=pol(k).buffer(-margen)
  m=contains_xy(P,*xy.T)
  info[str(margen)]={'area_m2':round(P.area,3),'clase':dict(sorted(Counter(int(i) for i in c[m]).items())),
   'cota_p10_50_90_m':np.round(np.percentile(z[m],[10,50,90])+900,3).tolist() if np.any(m) else []}
 desfase[k]=info
salvar('cubiertas.json',techos)
salvar('ajuste.json',{'metodo':'Regresión robusta Cauchy. Reserva 1 de 5 retornos de la misma campaña. Validación interna, sin puntos topográficos de control. Cotas locales en metros al restar 900. Planos en un sistema U longitudinal de fachada y V hacia dentro. Z es el mínimo de a·U + b·V + c.', 'resultados':informe,'comparacion_huella_0543':desfase,'credito':'Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro 40227.'})

# Relieve irregular bajo la zona sin cubierta de 0543. Solo interpola sobre el soporte
# convexo de los ecos inferiores, en triángulos cuyos lados son menores que 1,70 m.
from scipy.spatial import Delaunay
bajo=local(543).difference(unary_union([ala,lateral])).buffer(-.035)
s=contains_xy(bajo,*uv(xy).T)&np.isin(c,[1,2,3,4])&(z<81.)
juntas=np.c_[xy[s],z[s]]
seleccion=[]
for t in Delaunay(juntas[:,:2]).simplices:
 a,b,d=juntas[t,:2]
 poly=Polygon([a,b,d])
 if max(math.dist(a,b),math.dist(b,d),math.dist(a,d))<1.70 and poly.area>.00001:
  seleccion.append(t.tolist())
salvar('retornos_bajos.json',{'puntos':np.round(juntas,4).tolist(),'tri':seleccion,
 'criterio':'Retornos por debajo de Z local 81 en la zona sin cubierta de 0543. No se asigna uso ni material real. Terreno jugable y límite del Catastro se conservan.'})
