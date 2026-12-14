"""Contraste de la llegada al edificio del Teatro y del paso contiguo. Requiere Shapely >= 2.1.
python medir_teatro.py /tmp/nube.npz
"""
import medir as m
from shapely import contains_xy,constrained_delaunay_triangles
from shapely.geometry import Polygon,LineString
from shapely.ops import split
import numpy as np
from scipy.optimize import least_squares
import sys
def fit(i):
 P=m.huella(i);G=Polygon(P)
 sel=contains_xy(G.buffer(-.095),m.x,m.y)&(m.z>{535:91.9,534:91.3}[i])&(m.c==6)
 X=m.xy[sel];Z=m.z[sel];A=np.column_stack([np.ones(len(X)),X])
 # Semillas próximas a las tres vertientes observadas. Entrenamiento por mínimos cuadrados robustos.
 B0=np.array({535:[86.7,.31,-.14,105.4,-.26,-.27,104.1,-.34,.14],534:[85.6,.39,-.04,97.3,-.01,-.4,90.2,0,.35]}[i])
 def res(b):return np.min(A@b.reshape(-1,3).T,1)-Z
 def solve(ix):return least_squares(lambda b:res(b)[ix],B0,loss='soft_l1',f_scale=.048,max_nfev=500).x
 keep=np.random.default_rng(i).random(len(X))>.2
 h=solve(keep)
 B=solve(np.ones(len(X),dtype=bool)).reshape(-1,3)
 partes=[G]
 for j,b in enumerate(B):
  for d in B[:j]:
   q=b[1:]-d[1:];v=(d[0]-b[0])*q/(q@q);v1=q[::-1]*[1,-1]*500
   L=LineString([v-v1,v+v1]);partes=[t for p in partes for t in split(p,L).geoms if t.area>1e-8]
 geos=[a for f in partes for a in constrained_delaunay_triangles(f).geoms]
 assert abs(sum(v.area for v in geos)-G.area)<1e-4
 V=[];F=[];edges={}
 for a in geos:
  face=[]
  for p in list(a.exterior.coords)[:-1]:
   p=tuple(np.round(p,6))
   if p not in V:V.append(p)
   face.append(V.index(p))
  if not a.exterior.is_ccw:face=face[::-1]
  if len(set(face))!=3:continue
  F.append(face)
  for a,b in zip(face,face[1:]+face[:1]):
   if (b,a) in edges:del edges[b,a]
   else:edges[a,b]=1
 h1=np.min(np.column_stack([np.ones(len(V)),V])@B.T,axis=1)
 caras=dict(puntos=np.column_stack([V,h1]).round(6),tri=F,limite=list(edges.keys()))
 maxz=np.max(h1)
 control=dict(area_xy_m2=round(G.area,4),n_ecos=len(Z),residuo_reserva_20pc=m.estadistica(res(h)[~keep]),residuo_total=m.estadistica(res(B)),z_max_local=round(maxz,4),alturas_internas_m=np.round(B,6))
 return caras,control
def paso():
 P=m.huella(534);a,b,c,d=P
 G=Polygon(P)
 u=(a+b)*.5;v=(c+d)*.5
 t=np.linspace(-.8,1.8,161)
 tramo=u+(v-u)*t[:,None];z=m.suelo(tramo)
 s=((m.xy-u)@(v-u))/np.linalg.norm(v-u)
 r=((m.xy-u)@((v-u)[::-1]*[1,-1]))/np.linalg.norm(v-u)
 L=np.linalg.norm(v-u)
 sel=contains_xy(G,m.x,m.y)&(m.c==2)
 retorno=[]
 for j in [0,L]:
  k=(abs(s-j)<1.9)&(abs(r)<.78)&(m.c==2)
  retorno.append(dict(n=int(k.sum()),z_local_mediana=np.round(np.median(m.z[k]),3)))
 k=(t>=0)&(t<=1)
 return dict(cuerpo=534,paso_publico='Sin comprobación. Mantener el bloqueo de la base y el vano solo como estudio.',coordenadas_bocas_xy=np.round([u,v],3),franja_extremos_m=[1.9,.78],anchos_huella_catastral_m=np.round([np.linalg.norm(b-a),np.linalg.norm(c-d)],3),separacion_m=round(L,3),ecos_clase2_en_huella=int(sel.sum()),extremos=retorno,z_max_interpolada_eje_m=round(np.max(z[k]),3),tramo_central_sin_ecos_clase2_m=round(max(0,float(np.min(s[sel]))),3),observacion='Aumento de cota en la interpolación del interior respecto de los dos extremos. No se conoce la continuidad, el gálibo, el trazado de paso ni si está abierto hoy.')
if __name__=='__main__':
 m.nube(sys.argv[1])
 f={};informe={'metodo':'Tres vertientes por parte ajustadas con mínimos cuadrados robustos. Reserva aleatoria del 20 % después de la lectura preliminar de los planos. Comprobación interna del mismo vuelo. Coordenadas relativas en metros. Las columnas de cada plano son c, a, b de z = c + a X + b Y. Se conserva el menor valor en cada parte. La unión de las dos cubiertas junto al ala volada es incierta.','paso':paso()}
 for i in [535,534]:f[i],informe[i]=fit(i)
 m.grabar('formas_teatro.json',f);m.grabar('control_teatro.json',informe);print(informe)
