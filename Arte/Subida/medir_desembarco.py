"""Contraste de la pendiente al final de la Subida El Salvador con la parcela de la iglesia.
python medir_desembarco.py nube.npz cp.zip
No modifica la nube, la malla regular ni las piezas de juego.
"""
from pathlib import Path
import numpy as np,sys,json,zipfile,math
from xml.etree import ElementTree as ET
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import shapely as sg
from pie0530 import R,read,sha,save,stats,antigua,grid
ways=read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
road=np.array(next(w[2] for w in ways if int(w[-1])==292662915)[::-1])
A,B=road[-2:]
L=float(np.sum(np.linalg.norm(np.diff(road,axis=0),axis=1)))
U=(B-A)/np.linalg.norm(B-A);V=np.array([-U[1],U[0]])
def se(q):return np.array([(q-B)@U+L,(q-B)@V]).T
def xy(s,e):return B+(s-L)*U+e*V
P=np.array([-60.2785,36.6215]);Q=np.array([-56.868,42.0015])
ch=se(np.array([P,Q]))
CP=np.linalg.solve(np.column_stack([np.ones(2),ch[:,1]]),ch[:,0])
def comprobar_cp(zf):
 assert sha(zf)==read(R/'contraste_0530.json')['parcelas']['zip_sha256']
 iglesia=read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
 result=[]
 with zipfile.ZipFile(zf) as z:
  with z.open(next(v for v in z.namelist() if v.endswith('.cadastralparcel.gml'))) as f:
   for _,el in ET.iterparse(f):
    if el.tag.rsplit('}',1)[-1]!='CadastralParcel':continue
    for pos in el.iterfind('.//{*}exterior//{*}posList'):
     h=np.fromstring(pos.text,sep=' ').reshape(-1,2)-[437250,4572050]
     if np.min(np.linalg.norm(h-P,axis=1))>.0001:continue
     poly=sg.Polygon(h)
     if not poly.contains(sg.Point(B)):continue
     assert any(np.linalg.norm(a-P)<.0001 and np.linalg.norm(b-Q)<.0001 for a,b in zip(h[1:],h[:-1]))
     centro={i:poly.covers(sg.Polygon(iglesia[i][1][0]).centroid) for i in [394,395,396]}
     assert all(centro.values())
     result.append(dict(segmento_local=[P.tolist(),Q.tolist()],contiene_centroides_iglesia=centro,recta_s_en_funcion_e=CP.round(7).tolist(),cruce_eje_local=xy(CP[0],0).round(5).tolist(),zip_sha256=sha(zf)))
    el.clear()
 assert len(result)==1
 return result[0]
def nube(npz):
 P=np.load(npz);sel=(P['c']==2)&(P['x']>-69)&(P['x']< -48)&(P['y']>29)&(P['y']<49)
 return np.column_stack([P[k][sel] for k in ('x','y','z')]).astype(float)
def plano(b,s,e):return b[0]+b[1]*(s-90)+b[2]*e
def proyectar(b,s,e,radio=0.):
 a=plano(b[:3],s,e)
 if len(b)==3:return a
 c=plano(b[3:6],s,e)
 if radio==0:return np.minimum(a,c)
 # Radio de empalme en metros de abscisa. La curva queda entre las tangentes.
 r=abs(b[1]-b[4])*radio
 return np.minimum(a,c)-np.maximum(0,r-abs(a-c))**2/(4*r)
def corte(b):return np.array([90+(b[3]-b[0])/(b[1]-b[4]),(b[5]-b[2])/(b[1]-b[4])])
def fit(p,rad=0.,tipo='libre'):
 S,E=se(p[:,:2]).T
 if tipo=='unico':
  f=lambda b:b
  init=[106.6,.5,-.05]
 elif tipo=='parcela':
  f=lambda b:np.array([*b[:3],b[0]+(b[1]-b[3])*(CP[0]-90),b[3],b[2]+(b[1]-b[3])*CP[1]])
  init=[106.6,.68,-.08,.085]
 else:
  f=lambda b:b
  init=[106.6,.68,-.08,107.26,.085,-.04]
 res=least_squares(lambda b:proyectar(f(b),S,E,rad)-p[:,2],init,loss='soft_l1',f_scale=.025)
 assert res.success
 return f(res.x)
def regular(train,where):
 # Réplica local de ../Nube/superficie.py. En el recorte el peso LiDAR es 1, sin mezcla con MDT05.
 i0=np.floor((152.5-where[:,1])*2).astype(int);j0=np.floor((where[:,0]+152.5)*2).astype(int)
 I,J=np.meshgrid(np.arange(i0.min(),i0.max()+2),np.arange(j0.min(),j0.max()+2),indexing='ij')
 z=train[:,2];p=np.column_stack([.5*J.ravel()-152.5,152.5-.5*I.ravel()])
 distance,k=cKDTree(train[:,:2]).query(p,14)
 assert np.max(distance[:,0])<1.2
 v=z[k];delta=train[k,:2]-p[:,None,:]
 X=np.concatenate([np.ones((*k.shape,1)),delta],axis=-1)
 weights=np.exp(-np.square(distance/np.maximum(.68,distance[:,0:1]+.38)))
 median=np.median(v[:,:7],axis=1);w=weights/(1+np.square((v-median[:,None])/.55))
 for _ in range(3):
  B=X.transpose(0,2,1)*w[:,None,:]
  coeff=np.linalg.solve(B@X+np.diag([.0000001,.02,.02]),B@v[...,None])
  res=v-(X@coeff)[...,0]
  w=weights/(1+np.square(res/.145))
 fitted=np.clip(coeff[:,0,0],v[:,:6].min(1)-.04,v[:,:6].max(1)+.04)
 far=np.clip((distance[:,0]-.54)/.88,0,1)
 val=np.round(fitted*(1-far)+median*far,2).reshape(I.shape)
 i=i0-I.min();j=j0-J.min()
 u=(152.5-where[:,1])*2-i0;t=(where[:,0]+152.5)*2-j0
 return np.where(u+t<=1,val[i,j]*(1-u-t)+val[i,j+1]*t+val[i+1,j]*u,val[i+1,j+1]*(u+t-1)+val[i,j+1]*(1-u)+val[i+1,j]*(1-t))
def muestra(obs,a=88.5,b=93.5,ancho=1.35):
 S,E=se(obs[:,:2]).T
 return (S>=a)&(S<b)&(np.abs(E)<=ancho)
def valorar(err):
 q=stats(err);q['rmse']=round(float(np.sqrt(np.mean(err**2))),6);return q
def prueba(obs):
 mask=muestra(obs);p=obs[mask]
 S,E=se(p[:,:2]).T
 ij=np.flatnonzero(mask)
 methodos=[('unico',0),('parcela',0),('libre',0),('libre',.08),('libre',.16),('libre',.24),('libre',.32),('libre',.4),('libre',.48),('libre',.56),('libre',.64),('libre',.8),('libre',1.)]
 result={}
 for tag,k in [('abscisa_50cm',np.floor((S-88.5)*2)),('transversales_45cm',np.floor((E+1.35)/.45))]:
  grupos=np.unique(k)
  validations={};spreads={}
  intervals=[]
  for group in grupos:
   train=p[k!=group];held=p[k==group]
   q,r=se(held[:,:2]).T
   for typ,rad in methodos:
    b=fit(train,rad,typ)
    name=typ+(('_'+str(int(round(100*rad)))+'cm') if rad else '')
    if len(b)>3:spreads.setdefault(name,[]).append(float(corte(b)[0]))
    pred=proyectar(b,q,r,rad)
    validations.setdefault(name,[]).extend((pred-held[:,2]).tolist())
   left=np.delete(obs,ij[k==group],0)
   pred=regular(left,held[:,:2])
   validations.setdefault('regular_50cm',[]).extend((pred-held[:,2]).tolist())
   intervals.append(len(held))
  result[tag]=dict(grupos=intervals,errores_m={name:valorar(np.array(v)) for name,v in validations.items()},corte_eje_min_max_m={name:[round(min(v),4),round(max(v),4)] for name,v in spreads.items()})
 return result
def medir(obs):
 mask=muestra(obs);p=obs[mask]
 S,E=se(p[:,:2]).T
 test=float(np.max(abs(regular(obs,p[:,:2])-antigua(p[:,:2]))))
 assert test<=.00001,test
 results={}
 for r in [0,.08,.16,.24,.32,.4,.48,.56,.64,.8,1.]:
  b=fit(p,r);c=corte(b);h=float(plano(b,c[0],0));zs=proyectar(b,S,E,r)
  result=dict(n=len(p),coeficientes=b.round(8).tolist(),corte_s_en_funcion_e=c.round(6).tolist(),z_tangentes_local_m=round(h,6),distancia_al_cruce_CP_m=round(float(c[0]-CP[0]),6),error_m=valorar(zs-p[:,2]))
  results[str(round(100*r))]=result
 axis=[]
 for a in [.75,1,1.3,1.6,1.88]:
  for lo in [88.,88.5,89.]:
   sub=obs[muestra(obs,lo,93.7,a)];b=fit(sub);S1,E1=se(sub[:,:2]).T
   axis.append(dict(ancho_por_lado_m=a,desde_m=lo,hasta_m=93.7,n=len(sub),corte_m=round(float(corte(b)[0]),5),pendiente_inferior=round(float(b[1]),5),pendiente_superior=round(float(b[4]),5),p95_m=round(float(np.quantile(abs(proyectar(b,S1,E1)-sub[:,2]),.95)),5)))
 return dict(ventana_m=dict(s=[88.5,93.5],e=[-1.35,1.35]),error_reproduccion_regular_m=test,ajustes=results,sensibilidad_de_ventana=axis,validacion_por_bandas=prueba(obs))
if __name__=='__main__':
 P0=nube(sys.argv[1]);r=medir(P0)
 r.update(via_osm=292662915,origen_local=[437250,4572050,900],longitud_eje_m=round(L,6),extremo=B.tolist(),direccion_ascendente=U.tolist(),normal_positiva=V.tolist(),recorte_sha256=sha(sys.argv[1]),parcela=comprobar_cp(sys.argv[2]),credito=read(R/'control_escalera.json')['credito'])
 save('medicion_desembarco.json',r)
 print(r['ajustes']['0'])
 for tag,q in r['validacion_por_bandas'].items():print(tag,[(k,v['rmse'],v['p95']) for k,v in q['errores_m'].items()])
