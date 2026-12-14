"""Estudio de los dos frentes entre Victoriano de la Serna y el Teatro.
El acceso se denomina calle del Conde de Sepúlveda en la cartografía de partida.
Se miden las cubiertas y anclas de entrada con la nube de 2025 y los contornos DGC.
"""
import medir as m, numpy as np,sys,csv,hashlib
from shapely import contains_xy
from shapely.geometry import Polygon
from scipy.optimize import least_squares
def arr(i,obs,xyz):
 P=m.huella(i);G=Polygon(P)
 X,Z,C=xyz;mask=contains_xy(G.buffer(-.095),*X.T)&(C==6)&(Z>{508:93.3,509:92.0}[i])
 XY=X[mask];h=Z[mask]
 f={508:4,509:5}[i]
 A=P[(f+1)%len(P)];B=P[f];t=(B-A)/np.linalg.norm(B-A);v=np.array([-t[1],t[0]])
 def proj(xy):return np.array([(xy-A)@t,(xy-A)@v]).T
 q=proj(XY);L=(P[4 if i==508 else 2]-A)@t
 def at(s,e):return A+s*t+e*v
 # El cambio de vertiente de 508 y la pendiente de 509 se reconocieron en sección.
 def model(b,r):
  s,d=r[:,0],r[:,1]
  if i==508:return np.minimum(b[0]+b[1]*s+b[2]*d,b[3]+b[4]*s+b[5]*d)
  return b[0]+b[1]*s+b[2]*d+b[3]*s*s+b[4]*d*s+b[5]*d*d
 def fit(sel):
  b0={508:[95.78,.356,.149,97.283,-.602,-.0088],509:[92.5,.38,.051,0.,0.,0.]}[i]
  return least_squares(lambda b:(model(b,q)-h)[sel],b0,loss='soft_l1',f_scale=.046,max_nfev=500).x
 keep=np.random.default_rng(i).random(len(h))>.2
 reserved=model(fit(keep),q)-h;B0=fit(np.ones(len(h),bool));all_err=model(B0,q)-h
 near=(q[:,1]<2.0)
 controls=dict(area_xy_m2=round(G.area,4),banda_desde_cota_local_m={508:93.3,509:92.0}[i],clase=6,n_ecos=len(h),residuo_reserva_20pc=m.estadistica(reserved[~keep]),residuo_total=m.estadistica(all_err),residuo_reserva_desde_frente_hasta_2m=m.estadistica(reserved[~keep&near]),ecos_residuo_total_mayor_30cm=int(np.sum(abs(all_err)>.3)),coeficientes=B0.round(8),origen_xy=A,eje_s=t,eje_d=v,longitud_visible_huella=round(float(L),4),frente=f'F{i:04d}-00-{f:03d}')
 entrada=proj(np.array(obs))
 controls.update(punto_direccion_en_ejes_frente_m=entrada.round(5))
 centro=at(entrada[0],0.);near_z=m.suelo(np.array([centro-.2*v,centro-.45*v,centro-.75*v]))
 controls.update(centro_proyectado_xy=centro.round(4),cotas_malla_suelo_menos_020_045_075=near_z.round(4))
 G0=proj(P);minS,minD=G0.min(0);maxS,maxD=G0.max(0)
 # Contorno original, densificación cada 50 cm e intersecciones exactas de la arista de 508.
 pts=np.concatenate([np.linspace(u,b,num=max(1,int(np.ceil(np.linalg.norm(b-u)/.5))),endpoint=False) for u,b in zip(P,np.roll(P,-1,0))])
 if i==508:
  pts=list(pts)
  def sep(d):return (B0[3]-B0[0]+(B0[5]-B0[2])*d)/(B0[1]-B0[4])
  for d in np.arange(.1,maxD,.15):
   x=at(sep(d),d)
   if contains_xy(G.buffer(-.06),*x):pts.append(x)
  for a,b in zip(G0,np.roll(G0,-1,0)):
   aa=a[0]-sep(a[1]);bb=b[0]-sep(b[1])
   if aa*bb>=0:continue
   p=a+(b-a)*aa/(aa-bb)
   pts.append(at(*p))
  pts=np.array(pts)
 else:
  X0=np.array([at(s,d) for s in np.arange(minS,maxS,.57) for d in np.arange(minD,maxD,.57)])
  pts=np.concatenate([pts,X0[contains_xy(G.buffer(-.18),*X0.T)]])
 R=m.triangulos(P,pts,model(B0,proj(pts)))
 # Qhull puede emitir abanicos de área numérica nula en un borde colineal.
 # Se conservan las caras de área positiva y se vuelve a contar la frontera.
 A=R['puntos'][R['tri'],:2];v1=A[:,1]-A[:,0];v2=A[:,2]-A[:,0];area2=v1[:,0]*v2[:,1]-v1[:,1]*v2[:,0]
 R['tri']=R['tri'][area2>1.e-5]
 assert abs(area2[area2>1.e-5].sum()/2-G.area)<.0002
 edges=set()
 for face in R['tri']:
  for a,b in zip(face,np.roll(face,-1)):
   if (b,a) in edges:edges.remove((b,a))
   else:edges.add((a,b))
 assert len({k for a in edges for k in a})==len(edges)
 R['limite']=np.array(sorted(edges))
 controls.update(cota_cubierta_local_min_max=np.round([min(R['puntos'][:,2]),max(R['puntos'][:,2])],4))
 return R,controls
if __name__=='__main__':
 N=np.load(sys.argv[1]);q=(N['x']>5)&(N['x']<19)&(N['y']<-1+3)&(N['y']>-16)
 x,y,z,c=(N[k][q].astype(float) for k in 'xyzc')
 xyz=np.column_stack([x,y]),z,c
 obs={u['segmento_mas_cercano']:[float(u['X_local']),float(u['Y_local'])] for u in csv.DictReader((m.aqui/'Enlace_direcciones.csv').open(encoding='utf-8-sig'),delimiter=';')}
 controls=dict(metodo='Huella municipal DGC 40227. Recorte interior de 9,5 cm de la clase 6 alta en la nube NPC01. Ajuste robusto soft_l1 con 46 mm de escala. Reservado aleatorio del 20 % después de la lectura preliminar de los perfiles. Semilla igual al número de parte. Anclas de entrada por proyección del punto de dirección, sin fijar la localización del umbral. Coordenadas relativas métricas. Ver LEEME.',campos='Coeficientes de 508 para el mínimo de dos planos c + a·S + b·D. En 509 se usa c + a·S + b·D + h·S² + i·DS + j·D². Las irregularidades en los bordes y los salientes altos del encuentro entre cubiertas quedan por comprobar.',nube_sha256=hashlib.sha256(m.Path(sys.argv[1]).read_bytes()).hexdigest())
 f={}
 for i,j in [(508,4),(509,5)]:
  f[i],controls[i]=arr(i,obs[f'F{i:04d}-00-{j:03d}'],xyz)
  print(i,controls[i])
 m.grabar('formas_fernan.json',f);m.grabar('control_fernan.json',controls)
