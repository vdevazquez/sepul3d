"""Lonas estacionales de septiembre de 2025. No altera el montaje fijo.
Ejecutar desde Referencias con python Estacional/estudiar.py PNOA_2025_437_4573.laz
"""
from pathlib import Path
import sys
aqui=Path(__file__).parent.resolve()
sys.path.insert(0,str(aqui.parent))
from lectura_moviles import *
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from shapely import Polygon
A=np.array([56.5,-22.25]); B=np.array([83.,-34.])
t=(B-A)/np.linalg.norm(B-A); n=np.array([t[1],-t[0]])
# Aproximaciones independientes a los cinco máximos visibles dentro de la banda.
centros=np.array([[70.43,-16.43,82.04],[72.66,-16.80,82.0],[75.42,-17.35,81.97],[71.5,-14.5,81.95],[76.5,-15.43,81.87]])
def grupos(path):
 import laspy
 d=laspy.read(path)
 x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
 m=(x>65)&(x<80)&(y>-22)&(y<-9)
 a=np.c_[x[m],y[m],z[m],d.intensity[m],d.point_source_id[m],np.asarray(d.classification)[m]]
 u=(a[:,:2]-A)@t;v=(a[:,:2]-A)@n
 dz=a[:,2]-piso(*a[:,:2].T)
 c=(dz>1.91)&(dz<3.1)&(u>8)&(u<19)&(v>-18)&(v<-9)
 assert np.all(a[c,4]==7531)
 q=a[c,:3]
 distancia,ix=cKDTree(centros[:,:2]).query(q[:,:2])
 return a,dz,a[c,:],[q[(ix==i)&(distancia<1.63)]for i in range(len(centros))]
def distancia(cen,p,k,theta):
 vs=(p-cen)[:,:2]
 if k==0:return np.linalg.norm(vs,axis=1)
 ang=np.arange(k)*2*np.pi/k+theta
 return np.max(vs@np.array([np.cos(ang),np.sin(ang)]),axis=1)
def ajuste(cen,p,k,entrenar=None):
 def resid(q):return p[:,2]-q[2]+q[3]*distancia(q[:3],p,k,q[4])
 def obj(q):return resid(q)if entrenar is None else resid(q)[entrenar]
 def estim(ang):
  return least_squares(obj,[*cen,.33,ang],bounds=([*(cen[:2]-.45),cen[2]-.3,.1,-3.15],[*(cen[:2]+.45),cen[2]+.3,.8,3.15]),loss='soft_l1',f_scale=.025)
 ensayos=[estim(ang)for ang in np.arange(0,2*np.pi/k,.22)] if k else[estim(0)]
 q=min(ensayos,key=lambda r:r.cost).x
 return q,resid(q),distancia(q[:3],p,k,q[4])
def giro(theta):return np.array([[np.cos(theta),np.sin(theta)],[-np.sin(theta),np.cos(theta)]])
def evaluar(i,P):
 cen=centros[i]
 part=np.random.default_rng(814).permutation(len(P))%5
 resultados={}
 for k in [0,4,6,8]:
  q,r,d=ajuste(cen,P,k)
  pred=np.zeros(len(P));qs=[]
  for j in range(5):
   train=part!=j;alt,rr,dd=ajuste(cen,P,k,train)
   qs.append(alt);pred[~train]=rr[~train]
  resultados['cono'if k==0 else str(k)+' planos']=dict(
    mediana_p90_max_vertical_m=np.percentile(abs(pred),[50,90,100]).round(4).tolist(),
    desv_cuspide_xyz_m=np.std(qs,axis=0)[:3].round(4).tolist(),
    max_cambio_planta_m=round(np.linalg.norm(np.array(qs)[:,:2]-q[:2],axis=1).max(),4))
 q,r,d=ajuste(cen,P,4)
 theta=q[4]%(np.pi/2)-np.pi/2
 env=(P[:,:2]-q[:2])@giro(theta).T
 return dict(id='L'+str(i+1),n=len(P),comparacion=resultados,seleccion=i<4,
   cuspide_xyz_m=q[:3].round(6).tolist(),angulo_rad=round(theta,8),pendiente=round(q[3],6),
   apotema_p90_m=round(np.percentile(d,90),5),
   limites_locales_observados_m=[env.min(0).round(3).tolist(),env.max(0).round(3).tolist()])
def resolver(piezas):
 # Para no intersecar piezas se elige un contorno conservador en torno a cada cúspide.
 # Se conservan el ángulo y la pendiente. Los extremos del material sin apoyo son interpretativos.
 select=[q for q in piezas if q['seleccion']]
 P=np.array([q['cuspide_xyz_m']for q in select])
 R=[giro(q['angulo_rad'])for q in select]
 a0=np.array([q['apotema_p90_m']for q in select])
 def limites(a):
  vals=[]
  for i in range(len(P)):
   for j in range(i):
    delta=P[i,:2]-P[j,:2]
    ax=np.vstack([R[i],R[j]])
    gap=abs(ax@delta)-a[i]*abs(ax@R[i].T).sum(1)-a[j]*abs(ax@R[j].T).sum(1)
    vals.append(gap.max()-.03)
  return np.array(vals)
 resultado=minimize(lambda a:np.sum((a-a0)**2),a0,constraints=[dict(type='ineq',fun=limites)],method='SLSQP')
 assert resultado.success
 for q,a,r,p in zip(select,resultado.x,R,P):
  q['semilado_estudio_m']=round(a,5)
  q['esquinas_xy_m']=(p[:2]+np.array([[-1,-1],[1,-1],[1,1],[-1,1]])@r*a).round(6).tolist()
  q['cota_pie_estimada_m']=round(float(piso(*p[:2])),5)
def orto(piezas):
 # Solo estadística de los valores de la imagen georreferenciada. No se altera ni se redistribuye una nueva imagen.
 from PIL import Image
 out=[]
 for p in (raiz/'IGN'/'PNOA_2023_07_25cm.jpg',raiz.parent/'Subida'/'PNOA_expedita_2025.jpg'):
  paso,by,bx,alto,este,norte=map(float,p.with_suffix('.jgw').read_text().split())
  assert bx==by==0 and paso==.25 and alto==-.25
  arr=np.asarray(Image.open(p))
  V,U=np.mgrid[0:arr.shape[0],0:arr.shape[1]]
  X=este-437250+U*paso;Y=norte-4572050+V*alto
  ventana=(X>66)&(X<81)&(Y>-22)&(Y<-10)
  coords=np.c_[X[ventana],Y[ventana]]
  colores=arr[ventana].astype(float)
  brillo=np.mean(colores,axis=1)
  reflejo=(brillo>190)&(np.ptp(colores,axis=1)<65)
  coberturas=[]
  for q in piezas:
   if not q['seleccion']:continue
   Q=(coords-q['cuspide_xyz_m'][:2])@giro(q['angulo_rad']).T
   region=np.all(abs(Q)<q['semilado_estudio_m'],axis=1)
   coberturas.append(dict(id=q['id'],pixeles=int(sum(region)),claros=int(sum(reflejo&region)),
    color_mediano=np.median(colores[region],axis=0).round(1).tolist()))
  out.append(dict(fichero=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
      lectura='Tono claro en la banda. Las fechas y el desplazamiento de objetos altos impiden inferir posición de los mástiles o permanencia de la terraza.',
      ventanas=coberturas))
 return out
if __name__=='__main__':
 a,dz,c,G=grupos(Path(sys.argv[1]))
 piezas=[evaluar(i,q)for i,q in enumerate(G)]
 resolver(piezas)
 for q in piezas:
  m=np.linalg.norm(a[:,:2]-q['cuspide_xyz_m'][:2],axis=1)<.45
  q['retornos_bajo_cuspide_0_a_160_cm_radio_45cm']=int(sum(m&(dz>0)&(dz<1.6)))
  print(q['id'],q['n'],q['comparacion']['4 planos']['mediana_p90_max_vertical_m'],q.get('semilado_estudio_m'))
 r=dict(aviso='Solo contraste estacional. No incorporar como capa fija. Las lonas y los apoyos hipotéticos se guardan por separado.',
   vuelo='437-4573, pasada 7531, 13/09/2025',origen='EPSG:25830 trasladado. E − 437250, N − 4572050 y H − 900 en metros.',
   credito=leer(raiz/'Lectura_moviles.json')['credito'],
   criterio='Ventana 1,91 < altura sobre la rasante < 3,10 m delante de España 3 y 4. Cinco máximos candidatos. Cada retorno se asigna al más próximo en planta a menos de 1,63 m. Comparación de cono y cuatro, seis u ocho planos mediante ajuste robusto y cinco particiones. La planta de ensayo se reduce respecto al percentil 90 para separar cubiertas al menos 3 cm.',
   n_ventana=len(c),clases_las=list(map(int,np.unique(c[:,5]))),n_no_asignados=len(c)-sum(map(len,G)),
   n_ajuste=sum(len(v)for v in G[:4]),n_descartados_tras_ajuste=len(G[4]),
   limites='L4 tiene observaciones casi exclusivamente en una mitad. L5 queda fuera por baja cobertura e inestabilidad de la cúspide. Las comparaciones miden separación vertical en una superficie ideal que se prolonga lateralmente. El control de malla limitada mide la distancia real al GLB. No hay observación directa del pie de ningún mástil.',
   piezas=piezas,control_radiometrico=orto(piezas))
 (aqui/'Lectura.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
