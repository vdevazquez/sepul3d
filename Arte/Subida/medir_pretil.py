"""Registro del borde sur de El Salvador desde el recorte original con pulsos completos.
python medir_pretil.py PNOA_2025_437_4573.laz cp.zip
El fichero condensado de apoyos se puede volver a utilizar con python medir_pretil.py --local.
"""
from pathlib import Path
import numpy as np,sys,json,zipfile,math,collections
from xml.etree import ElementTree as ET
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
import shapely as sg
from pie0530 import R,read,sha,save,stats,antigua,G
from medir_desembarco import valorar
P=np.array([-60.2785,36.6215]);Q=np.array([-92.279,41.052])
L=np.linalg.norm(Q-P);T=(Q-P)/L;N=np.array([-T[1],T[0]])
end=32.23
def se(q):return np.array([(q-P)@T,(q-P)@N]).T
def xy(s,e):
 s,e=np.broadcast_arrays(np.asarray(s),np.asarray(e))
 return P+s[...,None]*T+e[...,None]*N
def rangeq(v):
 return np.quantile(v,[0,.05,.5,.95,1]).round(6).tolist()
def hist(t):
 return {int(i):int(n) for i,n in zip(*np.unique(t,return_counts=True))}
def valid_cp(zf):
 assert sha(zf)==read(R/'contraste_0530.json')['parcelas']['zip_sha256']
 valid=0
 with zipfile.ZipFile(zf) as z:
  with z.open(next(v for v in z.namelist() if v.endswith('.cadastralparcel.gml'))) as f:
   for _,el in ET.iterparse(f):
    if el.tag.rsplit('}',1)[-1]!='CadastralParcel':continue
    for pos in el.iterfind('.//{*}exterior//{*}posList'):
     h=np.fromstring(pos.text,sep=' ').reshape(-1,2)-[437250,4572050]
     if np.min(np.linalg.norm(h-P,axis=1))>.0001:continue
     poly=sg.Polygon(h)
     if not all(poly.covers(sg.Polygon(G[i][1][0]).centroid) for i in [394,395,396]):continue
     assert any(np.linalg.norm(a-P)<.0001 and np.linalg.norm(b-Q)<.0001 for a,b in zip(h[:-1],h[1:]))
     valid+=1
    el.clear()
 assert valid==1
def extract(src,cp):
 import laspy
 assert sha(src)==read(R/'contraste_0530.json')['lidar']['sha256']
 valid_cp(cp)
 lst=[]
 with laspy.open(src) as f:
  for q in f.chunk_iterator(500000):
   x=np.asarray(q.x)-437250;y=np.asarray(q.y)-4572050
   mask=(abs(x+76.0)<21)&(abs(y-39.0)<11)&(np.asarray(q.withheld)==0)&(np.asarray(q.classification)!=7)
   if mask.any():
    b=q[mask]
    lst.append(np.column_stack([x[mask],y[mask],np.asarray(b.z)-900,b.classification,b.intensity,b.gps_time,b.return_number,b.number_of_returns,b.point_source_id,b.scan_angle]))
 w=np.vstack(lst);x,y,z,c,i,t,n,nn,srcid,ang=w.T
 S,E=se(w[:,:2]).T
 groups=collections.defaultdict(list)
 for j,u in enumerate(t):groups[(int(srcid[j]),u)].append(j)
 # Conservar primero y último eco de cada pulso para comprobar si la misma visual toca ambos niveles.
 first=np.array([min(groups[(int(srcid[j]),u)],key=lambda k:n[k]) for j,u in enumerate(t)])
 last=np.array([max(groups[(int(srcid[j]),u)],key=lambda k:n[k]) for j,u in enumerate(t)])
 keep=(S>=-3.75)&(S<=32.90)&(E>=-1.65)&(E<=2.50)&(z>=105.)&(z<=110.6)
 a=np.argsort(S);k=a[keep[a]]
 s0=first[k];s1=last[k]
 tbl=np.column_stack([S[k],E[k],z[k],c[k],i[k],n[k],nn[k],S[s0],E[s0],z[s0],c[s0],S[s1],E[s1],z[s1],c[s1]])
 base=read(R/'contraste_0530.json')
 out=dict(archivo_sha256=sha(src),parcelas_sha256=sha(cp),origen_local=[437250,4572050,900],codigo_crs='EPSG:25830',P=P.tolist(),Q=Q.tolist(),T=T.tolist(),N=N.tolist(),longitud_CP_m=round(float(L),6),pasadas=hist(srcid[k]),angulo_barrido_grados=rangeq(ang[k]*.006),campos=['s','e','z','clase','intensidad','número','total','s_primero','e_primero','z_primero','clase_primero','s_último','e_último','z_último','clase_último'],unidades='Metros en el sistema del segmento CP de P a Q. S sigue la linde hacia el oeste. E crece hacia el camino bajo. Sumar 900 a Z. P y Q corresponden al lado meridional de la parcela del templo en la edición de 21/08/2026.',datos=tbl.round(7).tolist(),credito=base['credito'])
 save('observaciones_pretil.json',out)
 return out
def seleccionar(w):
 s,e,z,c,i,n,nn,s0,e0,z0,c0,s1,e1,z1,c1=w.T
 # La banda inclinada de selección procede de la vista de perfil bruta y se reestima más abajo.
 # No convertir una clasificación automática de vegetación en suelo oficial.
 dif=z-(108.04+.063*s)
 tramo=(s>=0)&(s<=end)
 corona=tramo&(e>=-.45)&(e<=.30)&(np.abs(dif)<.120)&(n==1)
 # Sólo observaciones situadas fuera de ambas caras. En la banda alta coincidencia de pendiente
 # y segundos retornos bajo el borde del alero sirven de contraste interno.
 alto=tramo&(e>=-1.6)&(e<=-.45)&(dif>=-.75)&(dif<=-.105)&(c<=3)
 bajo=tramo&(e>=.36)&(e<=1.45)&(c==2)&(dif<-.72)
 return {'coronacion':corona,'alto':alto,'bajo':bajo}
def nodos(k):
 return np.linspace(0,end,int(k)+1)
def matriz(x,k):
 return CubicSpline(nodos(k),np.eye(k+1),axis=0,bc_type='natural')(x)
def evaluar(m,s):
 return matriz(s,m['tramos'])@np.array(m['z'])
def fit(a,k,escala=.031):
 s,e,z=a[:,:3].T;X=matriz(s,k)
 b0=np.linalg.lstsq(X,z,rcond=None)[0]
 res=least_squares(lambda b:X@b-z,b0,loss='soft_l1',f_scale=escala)
 assert res.success
 return dict(tramos=k,s=nodos(k).round(7).tolist(),z=res.x.round(7).tolist())
def validar(a,k):
 s,e,z=a[:,:3].T
 b=fit(a,k)
 q=np.linspace(0,end,3224)
 grade=np.diff(evaluar(b,q))/np.diff(q)
 test=np.zeros(len(a))
 for g in np.unique(np.floor(s)):
  sel=np.floor(s)==g
  fit_k=fit(a[~sel],k)
  test[sel]=evaluar(fit_k,s[sel])-z[sel]
 return dict(coef=b,pendiente_min_max=rangeq(grade)[::4],muestra=valorar(evaluar(b,s)-z),retirar_1m=valorar(test))
def modelar(data):
 w=np.array(data['datos']);s,e,z,c,i,n,nn,s0,e0,z0,c0,s1,e1,z1,c1=w.T
 masks=seleccionar(w)
 d={}
 for nombre,k in masks.items():
  a=w[k]
  nearest=np.max(np.diff(s[k]))
  q={g:validar(a,g) for g in [1,2,3,4,5,6,8,10,12,14,16]}
  orden=sorted(q,key=lambda g:q[g]['retirar_1m']['rmse'])
  b=orden[0];g0=q[b]['retirar_1m']['rmse']
  # Preferir la opción más sencilla que no empeore el error cuadrático medio más de 1 mm.
  use=min([g for g in q if q[g]['retirar_1m']['rmse']<=g0+.001 and q[g]['pendiente_min_max'][0]>.0],default=b)
  d[nombre]=dict(n=int(k.sum()),clases=hist(c[k]),indices=np.flatnonzero(k).tolist(),e_m=rangeq(e[k]),s_m=rangeq(s[k]),hueco_max_entre_apoyos_m=round(float(nearest),5),intensidad=rangeq(i[k]),controles=q,elegido=use,ajuste=q[use]['coef'])
  if nombre!='coronacion':d[nombre]['malla_anterior_m']=valorar(antigua(xy(s[k],e[k]))-z[k])
  print(nombre,k.sum(),d[nombre]['clases'],d[nombre]['e_m'],d[nombre]['hueco_max_entre_apoyos_m'],use)
  print('retirar franja',[(g,round(q[g]['retirar_1m']['rmse'],4),q[g]['pendiente_min_max'][0]) for g in q])
  print('ajuste',q[use]['coef'],q[use]['retirar_1m'],d[nombre].get('malla_anterior_m'))
 # La anchura se estima por fracción central de la distribución transversal de los ecos de coronación.
 a=masks['coronacion'];edges=np.quantile(e[a],[.05,.95]);width=float(np.diff(edges)[0]);offset=float(np.mean(edges))
 # Dos señales del mismo pulso. Primer impacto en la pieza y último junto al camino inferior.
 t=a&(n==1)&(nn>1)&(z-z1>.60)
 sdiff=s[t]-s1[t];ediff=e1[t]-e[t];zdiff=z[t]-z1[t]
 r=masks['alto']&(s>=16)&(s<=29)
 j=r&(n>1)&(c0==6)&(z0>114.3)&(z0<115.5)
 upper=masks['alto'];low=masks['bajo']
 offset_table=[]
 for start in range(0,32,8):
  sel=a&(s>=start)&(s<start+8)
  offset_table.append(dict(inicio=start,n=int(sel.sum()),e_m=rangeq(e[sel])))
 # Control de un tramo alternativo sin exponer pulsos individuales en las vistas de trabajo.
 heights=[]
 for tt in np.arange(0,32.01,.5):
  h,u,v=[float(evaluar(d[nm]['ajuste'],tt)) for nm in ['coronacion','alto','bajo']]
  heights.append([round(float(i),4) for i in [tt,h,u,v,h-u,h-v]])
 print('anchura',width,offset,'dobles',t.sum(),'segundos',j.sum(),r.sum(),hist(c0[r]))
 print('altura',np.quantile(np.array(heights)[:,4:6],[0,1],axis=0))
 print('previo',valorar(antigua(xy(s[r],e[r]))-z[r]))
 obs=dict(archivo_sha256=sha(R/'observaciones_pretil.json'),origen_local=data['origen_local'],P=P.tolist(),Q=Q.tolist(),T=T.tolist(),N=N.tolist(),longitud_CP_m=data['longitud_CP_m'],perfiles=d,corredor_16_a_29=dict(apoyos=int(r.sum()),clases=hist(c[r]),segundos_alero=int(j.sum()),clases_primeros=hist(c0[j]),primeros_m=rangeq(z0[j]),ultimos_m=rangeq(z[j]),e_m=rangeq(e[r]),malla_anterior_m=valorar(antigua(xy(s[r],e[r]))-z[r])),parejas_remate_terreno=dict(n=int(t.sum()),primeros=hist(c[t]),ultimos=hist(c1[t]),separacion_longitudinal=rangeq(sdiff),separacion_lateral=rangeq(ediff),diferencia_altura=rangeq(zdiff)),banda_90_m=edges.round(6).tolist(),franjas_m=offset_table,ancho_estimado_m=round(width,6),centro_estimado_m=round(offset,6),intervalo_s=[0,end],tramo_medio_m=heights,columnas_tramo_medio=['S','Z remate','Z alto','Z bajo','altura sobre calle alta','altura sobre calle baja'],criterio='Ensayo por banda de ecos, sección pendiente de medición. La clasificación 3 o 4 no acredita por sí sola el material ni la transitabilidad. Se comprueba la continuidad de la sección y la coincidencia entre el primer y último retorno de un pulso. Formas de piedra y juntas no medidas.',credito=data['credito'])
 save('medicion_pretil.json',obs)
 return obs
if __name__=='__main__':
 data=read(R/'observaciones_pretil.json') if '--local' in sys.argv else extract(sys.argv[1],sys.argv[2])
 modelar(data)
