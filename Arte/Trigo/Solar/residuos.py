"""Soporte de los ecos bajos en 0543. No interviene en el suelo de colisión."""
from huella import abierto,ruta,json
import numpy as np
from scipy.spatial import Delaunay,distance_matrix
from scipy.sparse.csgraph import connected_components
from scipy.interpolate import LinearNDInterpolator
from shapely import Polygon,union_all,get_parts,contains_xy
base=json.loads((ruta.parent/'retornos_bajos.json').read_text())
P=np.array(base['puntos'])
X=P[:,:2]
H=P[:,2]
D=distance_matrix(X,X)
g=np.array(json.loads((ruta.parents[1]/'Nube'/'suelo2025.json').read_text()))
def piso(Q):
 u=2*(Q[:,0]+152.5);v=2*(152.5-Q[:,1])
 i,j=u.astype(int),v.astype(int);u-=i;v-=j
 return np.where(u+v<=1,g[j,i]*(1-u-v)+g[j,i+1]*u+g[j+1,i]*v,g[j+1,i+1]*(u+v-1)+g[j+1,i]*(1-u)+g[j,i+1]*(1-v))
def soporte(P):
 # Radio horizontal en el entorno del percentil 95 del cuarto vecino
 # (0,75 m). No unir los picos separados ~1 m en Z por tener XY próximas.
 d=distance_matrix(P[:,:2],P[:,:2])
 z=P[:,2]
 n,cl=connected_components((d<.86)&(abs(z[:,None]-z[None,:])<.19+.57*d),directed=False)
 return [np.flatnonzero(cl==k) for k in range(n)]
def terreno(Q,puntos,exponente=1.,radio=.86):
 # Shepard local normalizado, interpolante y acotado por los ecos próximos.
 d=distance_matrix(Q,puntos[:,:2])
 limite=np.maximum(radio,d.min(axis=1)[:,None]+.05)
 w=np.maximum(0,1/np.maximum(1.e-12,d)-1/limite)**exponente
 return w@puntos[:,2]/np.sum(w,axis=1)
def huellas(idx,limite=.985):
 q=X[idx]
 if len(q)<3:return []
 t=Delaunay(q).simplices
 mt=idx[t]
 valida=(D[mt,np.roll(mt,1,axis=1)]<limite).all(1)
 v=union_all([Polygon(q[k]) for k in t[valida]])
 return sorted(get_parts(v),key=lambda g:g.area,reverse=True)
def comparar():
 filas=[]
 for i in range(len(P)):
  train=np.delete(P,i,axis=0)
  clases=soporte(train)

  # No se usa la Z que se pretende predecir al clasificar los retornos.
  d=distance_matrix(X[i:i+1],train[:,:2])[0]
  grupo=np.concatenate([c for c in clases if len(c)>1])
  z=LinearNDInterpolator(train[:,:2],train[:,2])(X[i:i+1])[0]
  if np.isnan(z) or d[grupo].min()>=.86:continue
  vals=[z,terreno(X[i:i+1],train[grupo])[0]]
  filas.append([i,*[float(abs(a-H[i])) for a in vals]])
 y=np.array(filas)
 return {'pruebas_sin_el_eco':len(y),'percentiles':[50,75,90,95,100],
 'error_anterior_m':np.round(np.percentile(y[:,1],[50,75,90,95,100]),5).tolist(),
 'error_local_m':np.round(np.percentile(y[:,2],[50,75,90,95,100]),5).tolist(),
 'limite':'Mismo vuelo. Se retiran por turno los puntos interiores. Comparación de interpolantes sin usar el valor retirado en la selección de vecinos. No es una validación topográfica.'}
def pieza(poly,sub,espacio=.121,exponente=1.,radio=.86):
 # Cerrar cada componente, sin prismas solapados entre caras contiguas.
 from shapely import Point
 apoyo=sub
 sub=np.array([k for k in sub if poly.covers(Point(X[k]))],int)
 ring=np.array(poly.exterior.coords[:-1])
 borde=[]
 for a,b in zip(ring,np.roll(ring,-1,axis=0)):
  n=int(np.ceil(np.linalg.norm(a-b)/espacio))
  borde.extend([a+(b-a)*(i/n) for i in range(n)])
 borde=np.array(borde)
 x0,y0,x1,y1=poly.bounds
 x,y=np.meshgrid(np.arange(x0,x1,espacio),np.arange(y0,y1,espacio*.866025))
 x[1::2]+=espacio/2
 v=np.c_[x.ravel(),y.ravel()]
 keep=poly.buffer(-espacio*.3)
 v=v[contains_xy(keep,*v.T)]
 if len(v):v=v[distance_matrix(v,X[sub]).min(1)>.055]
 nodos=np.unique(np.vstack([v,borde,X[sub]]).round(7),axis=0)
 tri=Delaunay(nodos).simplices
 # Para una arista cóncava la triangulación libre puede apartarse algunas
 # centésimas del contorno. Recortar antes que unir a través del vacío.
 centro=np.mean(nodos[tri],1)
 mask=contains_xy(poly,*centro.T)
 top=tri[mask]
 top=top[[(Polygon(nodos[f]).area>.000002) for f in top]]
 # Descartar cualquier triángulo que invada la calle.
 fuera=[f for f in top if Polygon(nodos[f]).difference(abierto).area>1.e-7]
 assert not fuera
 j,t=np.unique(top.ravel(),return_inverse=True)
 nodos=nodos[j];top=t.reshape(-1,3)
 z=terreno(nodos,P[apoyo],exponente,radio);ground=piso(nodos)
 caps=np.c_[nodos,z]
 aristas=set()
 for a,b,c in top:
  for edge in [(int(a),int(b)),(int(b),int(c)),(int(c),int(a))]:
   if edge[::-1] in aristas:aristas.remove(edge[::-1])
   else:aristas.add(edge)
 # Se necesita un contorno simple, sin uniones por un solo vértice.
 assert len({i for i,j in aristas})==len(aristas)
 bajo=np.minimum(z-.066,ground-.17)
 assert len(set(top.ravel()))==len(nodos)
 return dict(techo=np.round(caps,6).tolist(),base=np.round(bajo,6).tolist(),caras=top.tolist(),extremos=sorted(aristas),ecos=sub.tolist())
if __name__=='__main__':
 grupos=soporte(P)
 apoyo=np.concatenate([c for c in grupos if len(c)>1])
 pz=[pieza(poly,apoyo) for poly in huellas(apoyo) if poly.area>.008]
 tBase=np.array(base['tri'])
 t0=union_all([Polygon(X[t]) for t in tBase])
 out=union_all([Polygon(np.array(p['techo'])[k,:2]) for p in pz for k in p['caras']])
 crestas=set(i for a in pz for i in a['ecos'])
 omitidos=sorted(set(range(len(X)))-crestas)
 error=[]
 for p in pz:
  pts=np.array(p['techo'])
  for u in p['ecos']:error.append(min(np.linalg.norm(pts-P[u],axis=1)))
 assert max(error)<.0001
 control={'ecos':len(X),'agrupaciones':[len(g) for g in grupos],
          'representados':len(crestas),'excluidos':P[omitidos].tolist(),
          'umbral_horizontal_m':.86,'umbral_vertical_m':'.19 + .57 × distancia en planta',
          'area_TIN_m2':round(t0.area,4),'area_local_m2':round(out.area,4),
          'fuera_del_recorte_m2':round(out.difference(abierto).area,8),
          'error_max_reproduccion_m':round(max(error),6),
          'caras':sum(2*len(p['caras'])+2*len(p['extremos']) for p in pz),
          'datos':'LiDAR PNOA 2025, ver abierto.json. Se conserva el punto aislado en la evidencia. Material neutro. No implica identificación de cierre, uso o estado actual.',
          'comprobacion':comparar()}
 for name,d in [('soporte.json',control),('bajos.json',pz)]:
  (ruta/name).write_text(json.dumps(d,ensure_ascii=False,indent=2 if isinstance(d,dict) else None)+'\n')
 print(control)
