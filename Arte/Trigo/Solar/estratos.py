"""Distinguir los retornos superpuestos en la referencia 0543.
La huella de colisión y el movimiento permanecen idénticos.
"""
import residuos as r
from residuos import ruta,soporte,D,P,H,X,piso,huellas,np,json,distance_matrix,connected_components,terreno,pieza
from shapely import Polygon,union_all
import hashlib,itertools
d=json.loads((ruta/'pulsos.json').read_text())
a=np.array(d['pulsos'])
assert np.all(a[:,0]==np.arange(len(P)))
clase=a[:,1]
doble=(a[:,5]==1)&(a[:,6]>1)
pares=[b for b in d['parejas']if doble[b['i']]]
origen=np.zeros(len(X),bool)
for b in pares:
 if b['diferencia_z_m']>.75:origen[b['i']]=True
assert origen.sum()==6 and np.all(doble[origen])
residuo=H-piso(X)
def separar(train,radio=.52,umbral=.27,limite=.28):
 xy=X[train]
 z=H[train]
 utiles=residuo[train]>limite
 n,g=connected_components((distance_matrix(xy,xy)<radio)&(np.abs(z[:,None]-z[None,:])<umbral)&utiles[:,None]&utiles[None,:],directed=False)
 capas=[train[g==k]for k in np.unique(g[origen[train]])]
 resto=train[~np.isin(g,g[origen[train]])]
 sub=soporte(P[resto])
 bajos=resto[np.concatenate([u for u in sub if len(u)>1])]
 sueltos=resto[np.concatenate([u for u in sub if len(u)==1])] if any(len(u)==1 for u in sub) else np.array([],int)
 return bajos,capas,sueltos
def geometria(para,exp=1.,radio=.86):
 return [pieza(u,para,.121,exp,radio)for u in huellas(para)if u.area>.008]
def geometrica(piezas):
 areas=[]
 rect=[]
 aristas=set()
 for p in piezas:
  q=np.array(p['techo'])
  t=np.array(p['caras'])
  F=q[t]
  N=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0])
  assert np.all(N[:,2]>0)
  areas.extend(np.c_[np.abs(N[:,2])*.5,np.linalg.norm(N,axis=1)*.5,np.rad2deg(np.arctan2(np.linalg.norm(N[:,:2],axis=1),N[:,2]))])
  for u in F:rect.append(Polygon(u[:,:2]))
  for f in t:
   for a,b in zip(f,np.roll(f,1)):
    aristas.add((min(a,b),max(a,b)))
  ext={tuple(sorted(t))for t in p['extremos']}
  # El contorno extruido se mide aparte. Solo aquí hay faldón vertical.
  assert ext.issubset(aristas)
 out=union_all(rect)
 v,z,ang=np.array(areas).T
 return dict(area_planta_m2=round(float(out.area),5),area_superior_m2=round(float(z.sum()),5),
  inclinacion_max_grados=round(float(ang.max()),3),
  area_proyectada_sobre_60_grados_m2=round(float(v[ang>60].sum()),5),
  area_proyectada_sobre_75_grados_m2=round(float(v[ang>75].sum()),5),fraccion_sobre_60=round(float(v[ang>60].sum()/v.sum()),6),
  fuera_del_solar_m2=round(out.difference(r.abierto).area,8),
  volumen_externo_de_cierre_incluido=False,
  caras=sum(2*len(p['caras'])+2*len(p['extremos'])for p in piezas))
def comparar(inferior,parametros):
 ys=[]
 for i in range(len(X)):
  train=np.delete(np.arange(len(P)),i)
  nn=soporte(P[train])
  viejo=train[np.concatenate([u for u in nn if len(u)>1])]
  bajo,capas,suelto=separar(train)
  if np.min(D[i,bajo])>=.86 or np.min(D[i,viejo])>=.86:continue
  # Una sola consulta por partición. La clase de informe se aplica después.
  pos=X[i:i+1]
  antes=terreno(pos,P[viejo])[0]
  desp=[terreno(pos,P[bajo],e,w)[0]for e,w in parametros]
  ys.append([i,abs(antes-H[i]),*[abs(z-H[i])for z in desp]])
 m=np.array(ys)
 dentro=np.isin(m[:,0],inferior)
 def tabla(z):
  return {'cantidad':len(z),'percentiles':[50,75,90,95,100],'error_m_por_metodo':np.round(np.percentile(z[:,1:],[50,75,90,95,100],axis=0).T,5).tolist()}
 return {'orden':['una superficie']+['inferior p='+str(e)+' r='+str(w)for e,w in parametros],
 'pruebas_sin_el_eco':tabla(m),'mismos_inferiores':tabla(m[dentro]),'resto':tabla(m[~dentro]),
 'nota':'Validación interna, misma pasada. La separación se vuelve a calcular en cada exclusión con los restantes. El ráster de referencia para discriminar alturas es común a las series. Para los ecos superiores, medir respecto al soporte inferior cuantifica la separación, no su precisión.'}
def escribir(n,x):
 (ruta/n).write_text(json.dumps(x,ensure_ascii=False,indent=None if isinstance(x,list)else 1,allow_nan=False)+'\n',encoding='utf8')
def preparar():
 idx=np.arange(len(X))
 bajo,altas,suelto=separar(idx)
 nuevos=geometria(bajo)
 viejos=json.loads((ruta/'bajos.json').read_text())
 out=[g for v in nuevos for g in v['ecos']]
 assert set(out)==set(bajo) and set(np.flatnonzero(clase==2))<=set(bajo)
 assert not any(b['j'] in np.concatenate(altas)for b in pares if b['j']is not None)
 puntos=np.concatenate([np.array(p['techo'])for p in nuevos])
 num=[0]*len(X)
 for ra,uz,ht in itertools.product([.47,.52,.57],[.245,.27,.295],[.24,.28,.32]):
  _,sup,_=separar(idx,ra,uz,ht)
  for n in np.concatenate(sup):num[n]+=1
 pars=[(1.,.86),(.72,.86),(1.25,.86),(1.,1.08),(1.,.68)]
 comprobar=comparar(bajo,pars)
 datos=dict(sha256=d['sha256'],ecos=len(X),clase2=int((clase==2).sum()),absolutos_m=[437250,4572050,900],
   seleccion='Envolvente baja y niveles independientes. Núcleos en primer retorno con otro eco del mismo pulso más de 75 cm por debajo. Enlaces hacia vecinos elevados sobre la rejilla más de 28 cm, en planta a menos de 52 cm, con diferencia menor de 27 cm.',
   primeras_de_pulso_multiple=np.flatnonzero(doble).tolist(),primeras_con_par_cotejado=pares,
   inferiores=sorted(bajo.tolist()),superiores=[sorted(g.tolist())for g in altas],aislados=suelto.tolist(),
   sensibilidad=dict(variantes=27,recuento_por_indice=num,siempre_superiores=num.count(27)),
   error_reproduccion_m=round(float(distance_matrix(P[bajo],puntos).min(1).max()),7),
   superficie_unica=geometrica(viejos),superficie_inferior=geometrica(nuevos),
   ajuste=comprobar,
   limites='Las piezas conectadas en la malla son una envolvente provisional solo del nivel bajo. Los otros ecos quedan íntegros en la lámina de control y la nube. Ni la superficie ni la nube identifican ruinas, obras, vegetación o cierre. La parte catastral conserva su perímetro infranqueable.')
 escribir('estratos.json',datos)
 escribir('inferior.json',nuevos)
 print(len(bajo),[len(u)for u in altas],suelto,datos['sensibilidad']['siempre_superiores'])
 for k in ['superficie_unica','superficie_inferior']:print(k,datos[k])
 for k in ['mismos_inferiores','pruebas_sin_el_eco']:print(k,comprobar[k])
if __name__=='__main__':preparar()
