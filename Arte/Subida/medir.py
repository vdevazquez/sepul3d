"""Modelos de prueba. Ejecución con la nube local generada por ../Nube/recortar.py.
Ejemplo: PYTHONPATH=/tmp/deps_sepulveda python medir.py /tmp/nube.npz
No se utilizan píxeles de fotografías de la Sede. Las posiciones se miden en el vuelo de 2025 y sobre la huella suministrada.
"""
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay, cKDTree
from scipy.interpolate import LinearNDInterpolator
from scipy.optimize import least_squares
from shapely import contains_xy
from shapely.geometry import Polygon, LineString
import sys, json, hashlib, csv
aqui=Path(__file__).resolve().parent
src=aqui.parents[1]
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def grabar(p,d):
 (aqui/p).write_text(json.dumps(d,ensure_ascii=False,indent=2,default=lambda a:a.tolist())+'\n',encoding="utf-8")
def estadistica(x):
 a=np.abs(x)
 return dict(n=len(a),mediana_m=round(float(np.median(a)),4),p95_m=round(float(np.percentile(a,95)),4),max_m=round(float(np.max(a)),4))
partes=leer(src/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
eje=np.array(next(v[2][::-1] for v in leer(src/'BaseOriginal/Base_Sepulveda/Calles_OSM.json') if int(v[-1])==292662915))
def huella(i):return np.array(partes[i][1][0],float)
def xyz(p):return tuple(float(v) for v in p)
def nube(ruta):
 global xy,x,y,z,c
 D=np.load(ruta)
 rec=(D['x']>-69)&(D['x']<38)&(D['y']>-9)&(D['y']<49)
 x,y,z,c=(D[k][rec].astype(float) for k in 'xyzc')
 xy=np.column_stack([x,y])
def triangulos(P,Q,h):
 # Los nodos de borde se entregan en el sentido de la huella original.
 G=Polygon(P)
 T=Delaunay(Q);A=T.simplices
 A=A[contains_xy(G,*Q[A].mean(axis=1).T)]
 area=sum(Polygon(Q[t]).area for t in A)
 assert abs(area-G.area)<1.e-5,(area,G.area)
 U=np.column_stack([Q,h])
 edges={}
 for tri in A:
  for a,b in zip(tri,np.roll(tri,-1)):
   if (b,a) in edges:del edges[b,a]
   else:edges[a,b]=1
 return dict(puntos=U.round(5),tri=A,limite=np.asarray(list(edges.keys())))
def prever(P,F,h):
 # Plano local robusto, cinco iteraciones con residuo ponderado. No prolongar más allá de la parte.
 ds,is0=cKDTree(F).query(P,k=10);b=[]
 for p,d,i in zip(P,ds,is0):
  A=np.column_stack([np.ones(len(i)),F[i]-p]);w=1/(.045+d)
  for _ in range(5):
   q=np.linalg.lstsq(A*w[:,None],h[i]*w,rcond=None)[0];r=np.abs(h[i]-A@q)
   w=1/(.045+d)/np.sqrt(1+(r/.055)**2)
  b.append(q[0])
 return np.array(b)
def casa(i,minimo):
 P=huella(i);G=Polygon(P)
 U=contains_xy(G.buffer(-.095),x,y)&(z>minimo)&(c==6)
 F=xy[U];H=z[U];rng=np.random.default_rng(i)
 test=rng.random(len(F))<.2
 def resolver(F,H):
  # Se mantiene todo el perímetro. Se añaden puntos de borde cada 55 cm como máximo.
  a=np.concatenate([np.linspace(u,v,num=max(1,int(np.ceil(np.linalg.norm(v-u)/.55))),endpoint=False) for u,v in zip(P,np.roll(P,-1,0))])
  q=np.concatenate([a,F]);h=np.r_[prever(a,F,H),H]
  return triangulos(P,q,h)
 check=resolver(F[~test],H[~test]);p=check['puntos']
 err=LinearNDInterpolator(p[:,:2],p[:,2])(F[test])-H[test]
 assert np.isfinite(err).all()
 base=resolver(F,H);p=base['puntos']
 return base,dict(metodo='Cubierta clase 6 sobre la huella catastral. Reserva aleatoria del 20 % de los ecos, semilla igual al índice de la parte. Se reconstruye la malla final con todos.',n=len(F),z_min_max_m=np.array([p[:,2].min(),p[:,2].max()]).round(3),area_m2=round(G.area,3),residuo_20pc_retenido=estadistica(err))
def torre():
 P=huella(531);G=Polygon(P)
 U=contains_xy(G.buffer(-.055),x,y)
 # En la huella hay copa sobre las tejas y retornos bajos de suelo. El intervalo se eligió en sección.
 F=xy[U&(z>102.68)&(z<104.05)];H=z[U&(z>102.68)&(z<104.05)]
 def predecir(v):
  # Cuatro faldones con vértice común. Distancia a cada borde dividida por la del vértice.
  l=[]
  for a,b in zip(P,np.roll(P,-1,0)):
   n=np.array([a[1]-b[1],b[0]-a[0]])
   l.append((F-a)@n/((v[:2]-a)@n))
  return v[2]+np.min(l,axis=0)*(v[3]-v[2])
 def fit(T):return least_squares(lambda v:(predecir(v)-H)[T],[*P.mean(0),102.87,103.96],loss='soft_l1',f_scale=.035).x
 keep=np.random.default_rng(531).random(len(F))>.2
 r=fit(keep);err=(predecir(r)-H)[~keep]
 v=fit(np.ones(len(F),dtype=bool)); Q=np.vstack([P,v[:2]])
 return triangulos(P,Q,np.r_[np.repeat(v[2],4),v[3]]),dict(metodo='Hipótesis de cubierta a cuatro aguas. El clasificador automático atribuye los ecos de cubierta a vegetación. Selección de la banda entre 102,68 y 104,05 m locales por sección, con retornos de copa residuales. Reserva aleatoria del 20 % tras seleccionar la banda.',n_huella_interior=int(U.sum()),n_banda=len(H),clases_banda=sorted(set(map(int,c[U&(z>102.68)&(z<104.05)]))),alero_m=round(v[2],3),vertice_xyz=np.round([*v[:2],v[3]],3),area_m2=round(G.area,3),residuo_20pc_retenido=estadistica(err),residuo_toda_banda=estadistica(predecir(v)-H))
def suelo(xy):
 A=np.asarray(xy).reshape(-1,2)
 D=np.array(leer(src/'Arte/Nube/suelo2025.json'))
 I=(152.5-A[:,1])*2;J=(152.5+A[:,0])*2;i=I.astype(int);j=J.astype(int);u=I-i;v=J-j
 return np.where(u+v<=1,(1-u-v)*D[i,j]+u*D[i+1,j]+v*D[i,j+1],(u+v-1)*D[i+1,j+1]+(1-u)*D[i,j+1]+(1-v)*D[i+1,j])
def pretil():
 # El eje OSM solo orienta el recorte de búsqueda. El trazo se ajusta a puntos del vuelo.
 A=np.array([-8.1,22.43]);B=np.array([-16.75,30.99]);u=(B-A)/np.linalg.norm(B-A);v=np.array([u[1],-u[0]])
 t=(xy-A)@u;q=(xy-A)@v
 # Distancia a la crestita identificada en la sección vertical. Selección manual del intervalo, repetible.
 eje_jalonado=np.array([[-8.23,22.64],[-9.5,24.60],[-11.36,26.67],[-13.23,28.46],[-15.17,30.13],[-16.71,30.90]])
 target=np.interp(t,(eje_jalonado-A)@u,(eje_jalonado-A)@v)
 poz=95.085+.205*t
 m=(t>.08)&(t<12.36)&(abs(q-target)<.39)&(c==3)&(abs(z-poz)<.19)
 def fit(d):
  p=np.polyfit(t[m],d[m],2)
  return least_squares(lambda a:np.polyval(a,t[m])-d[m],p,loss='soft_l1',f_scale=.055).x
 e=fit(q);h=fit(z)
 T=np.linspace(t[m].min(),t[m].max(),17);a=A+T[:,None]*u+np.polyval(e,T)[:,None]*v
 H=np.polyval(h,T);cota=suelo(a)
 assert np.min(H-cota)>.22
 dx=u+(2*e[0]*T+e[1])[:,None]*v
 normal=dx[:,::-1]*[1,-1]/np.linalg.norm(dx,axis=1)[:,None]
 right=a+.24*normal;left=a-.24*normal
 pol=[]
 for k in range(len(T)-1):
  P=np.array([left[k],left[k+1],right[k+1],right[k]])
  pol.append(dict(puntos=P.round(4),alto=round(float(np.max(H[k:k+2]))-float(suelo(P[0])[0]),4)))
 rows=np.column_stack([left,right,H,cota])
 sums=dict(metodo='Curva cuadrática robusta ajustada en XYZ. Lectura de perfil en la franja de clase 3 interpretada como coronación del pretil al cruzar el vuelo con la vista oblicua de 2015. Selección visual de transecto y evaluación de ajuste sobre los mismos retornos. Ancho propuesto 0,48 m, sin medición directa.',n=int(m.sum()),longitud_m=round(LineString(a).length,3),residuos_xy_aprox=estadistica(q[m]-np.polyval(e,t[m])),residuos_z=estadistica(z[m]-np.polyval(h,t[m])),altura_sobre_malla_m=np.round([min(H-cota),max(H-cota)],3),extremos_xy=a[[0,-1]].round(3))
 return rows.round(5),sums,pol
def posterior():
 F=leer(aqui/'firme.json')[0];m=Polygon(F['puntos']);L=LineString(eje); assert m.is_valid
 cruces=[int(n) for n,(_,p) in enumerate(partes) if m.intersects(Polygon(p[0],p[1:]))]
 assert not cruces
 assert L.difference(m).length<1.e-5
 return dict(uso='Contorno de presentación del material por lectura de ortofoto y soporte de clase 2. La visibilidad de la calle no establece el punto exacto de cada cambio de firme.',area_m2=round(m.area,4),retornos_clase2=int(np.sum(contains_xy(m,x,y)&(c==2))),solapes_partes=cruces,eje_fuera_m=round(L.difference(m).length,3))
def mobiliario():
 # Dos ecos alineados y la vista de control dejan la localización del poste aún aproximada.
 j=(x>-10.7)&(x<-10.15)&(y>23.7)&(y<24.1)&(z>96.7)&(z<97.3)&(c==4)
 p=xy[j].mean(0)
 # Intersección aparente de la copa leída en planta y la posición ante el pequeño cuerpo de la subida.
 a=np.array([-21.30,32.31])
 k=(np.linalg.norm(xy-a,axis=1)<2.9)&(c==5)&(z>98.6)&~contains_xy(Polygon(huella(531)),x,y)
 control=dict(poste=dict(n=int(j.sum()),xy=p.round(3),estado='Posición probable por retornos altos de clase 4 y observación lateral de un poste. La altura y la sección son provisionales.'),arbol=dict(n_vegetacion_circundante=int(k.sum()),xy=a,estado='Presencia de árbol delante de la torre en 2015. Copa aparente de 2025. Pie y dimensiones por medir.'))
 return control,[dict(puntos=(p0+np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*r).round(4),alto=h)for p0,r,h in [(p,.114,5.25),(a,.151,4.0)]]
def procesar():
 ruta=Path(sys.argv[1]);nube(ruta)
 f={};informe={'aviso':'Todo en metros respecto de E 437250 N 4572050 cota 900, ETRS89 / UTM 30N. Los ajustes del vuelo no son medidas independientes en calle. Cubiertas, acabados y posiciones provisionales.', 'nube_sha256':hashlib.sha256(ruta.read_bytes()).hexdigest(),'suelo_sha256':hashlib.sha256((src/'Arte/Nube/suelo2025.json').read_bytes()).hexdigest(),'credito':leer(src/'Arte/Geometria/Techos/singulares.json')['credito']}
 f['casa'],informe['casa_0530']=casa(530,96)
 f['torre'],informe['torre_0531']=torre()
 f['pretil'],informe['pretil'],pol=pretil()
 informe['material']=posterior()
 informe['mobiliario'],postes=mobiliario()
 f['poste'],f['arbol']=(informe['mobiliario'][k]['xy'] for k in ('poste','arbol'))
 col=pol+postes
 E=LineString(eje);PP=[Polygon(p['puntos']) for p in col]
 assert all(q.is_valid for q in PP)
 informe['margen_eje_a_objeto_m']=round(min(q.distance(E) for q in PP),3)
 grabar('formas.json',f);grabar('control.json',informe);grabar('mobiliario_codo.json',col)
 print(informe)
if __name__=='__main__':procesar()
