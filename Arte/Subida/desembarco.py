"""Tramo de cambio de pendiente junto a El Salvador.
python desembarco.py nube.npz --guardar [--comparar]
No hay invención de peldaños. La geometría reproduce una tendencia de dos pendientes.
"""
from pathlib import Path
import numpy as np,shapely as sg,sys,math,collections
from scipy.spatial import Delaunay
from medir_desembarco import B,L,U,V,R,read,sha,save,xy,se,antigua,proyectar,nube,fit,muestra,valorar
from pie0530 import nueva
a0=88.5;a1=89.2;b1=91.75;b0=92.5;e1=1.03;e0=1.57
def smooth(v):
 q=np.clip(v,0,1)
 return q*q*(3-2*q)
def peso(s,e):return smooth((s-a0)/(a1-a0))*smooth((b0-s)/(b0-b1))*smooth((e0-abs(e))/(e0-e1))
def region():
 core=sg.Polygon([xy(s,e) for s,e in [(a0,-e0),(b0,-e0),(b0,e0),(a0,e0)]])
 # Cada celda conserva su diagonal. No insertar vértices nuevos en el perímetro de la pieza.
 cells=[];boxes=[]
 for i in range(218,236):
  for j in range(180,198):
   box=sg.box(.5*j-152.5,152.5-.5*i-.5,.5*j-152,152.5-.5*i)
   if core.intersects(box):cells.append([i,j]);boxes.append(box)
 assert abs(sum(core.intersection(t).area for t in boxes)-core.area)<1.e-7
 reg=sg.union_all(boxes);assert not reg.interiors
 return cells,reg
def crear(obs,npz,N=2,radio=.48):
 cells,reg=region();boundary=list(reg.exterior.coords)[:-1]
 assert all(math.isclose(math.dist(a,b),.50) for a,b in zip(boundary,boundary[1:]+boundary[:1]))
 mask=muestra(obs);p=obs[mask];coeff=fit(p,radio);ids={};plane=[];faces=[]
 def insert(q):
  q=tuple(map(int,q))
  if q not in ids:ids[q]=len(plane);plane.append(q)
  return ids[q]
 # Coordenadas enteras en unidades de 0,50 / N m. Mantener el sentido de las dos caras de la celda original.
 edge=set()
 for a,b in zip(boundary,boundary[1:]+boundary[:1]):
  start=np.array(a)*2*N;step=(np.array(b)-np.array(a))*2
  for i in range(1,N):edge.add(tuple(np.rint(start+i*step).astype(int)))
 offsets=np.array([[a,b] for a in range(N+1) for b in range(N+1-a)])
 for i,j in cells:
  corner=np.array([j-305,305-i])*N
  for triangle in [corner+offsets*[1,-1],corner+[N,-N]+offsets*[-1,1]]:
   nodes=np.array([q for q in triangle if tuple(q) not in edge]);idx=np.array([insert(q) for q in nodes])
   if len(nodes)==3:simplices=np.array([[0,1,2]])
   else:simplices=Delaunay(nodes).simplices
   for a,b,c in idx[simplices]:
    A=nodes[np.where(idx==a)[0][0]];X=np.array(plane[b])-A;Y=np.array(plane[c])-A
    dz=X[0]*Y[1]-X[1]*Y[0]
    assert dz!=0
    if dz<0:b,c=c,b
    faces.append([int(a),int(b),int(c),0])
 pts=np.array(plane)/float(2*N);s,e=se(pts).T;z0=antigua(pts)
 weights=peso(s,e);f=proyectar(coeff,s,e,radio);zs=z0+weights*(f-z0)
 vertices=np.column_stack([pts,zs]);edges=collections.Counter()
 for a,b,c,_ in faces:
  for i,j in [(a,b),(b,c),(c,a)]:edges[tuple(sorted((i,j)))]+=1
 def idp(q):return ids[tuple(np.rint(np.array(q)*2*N).astype(int))]
 ref={tuple(sorted((idp(a),idp(b)))) for a,b in zip(boundary,boundary[1:]+boundary[:1])}
 assert all(n==(1 if edge in ref else 2) for edge,n in edges.items()) and ref<=edges.keys()
 assert all(abs(z0[idp(q)]-zs[idp(q)])<1.e-7 for q in boundary)
 tris=vertices[np.array(faces)[:,:3]]
 pols=[sg.Polygon(f[:,:2]) for f in tris]
 assert sg.union_all(pols).symmetric_difference(reg).area<1e-8
 assert abs(sum(t.area for t in pols)-reg.area)<1e-8
 def slopes(v):
  d=v[:,1:]-v[:,:1]
  return np.linalg.solve(d[:,:,:2],d[:,:,2:3])[:,:,0]
 tilt=np.linalg.norm(slopes(tris),axis=1)
 altered=abs(zs-z0)>1e-7
 assert min(weights)>=0 and max(weights)<=1
 patch=dict(celdas=cells,vertices=vertices.tolist(),triangulos=faces)
 err=antigua(p[:,:2])-p[:,2];result=nueva(p[:,:2],patch,np.float32)-p[:,2]
 body=sg.contains_xy(reg,*obs[:,:2].T)
 r=obs[body]
 fix=nueva(r[:,:2],patch,np.float32);init=antigua(r[:,:2]);delta=fix-init
 view=se(r[:,:2])
 profile=[]
 for E in [-1.25,-1.,-.75,-.5,0,.5,.75,1,1.25]:
  S=np.linspace(88.25,92.825,916)
  q=B+(S[:,None]-L)*U+E*V
  prev=antigua(q);cur=nueva(q,patch,np.float32)
  assert np.max(abs(prev[-1]-cur[-1]))<1.e-4
  def v(z):
   g=np.diff(z)/np.diff(S)
   return dict(pendiente_min_max=np.quantile(g,[0,1]).round(6).tolist(),cambio_max_en_5cm_m=round(float(np.max(abs(z[10:]-z[:-10]))),6),descenso_acumulado_m=round(float(np.sum(np.maximum(0,-np.diff(z)))),7))
  profile.append(dict(E_m=E,previo=v(prev),propuesta=v(cur),diferencia_min_max_m=np.quantile(cur-prev,[0,1]).round(6).tolist()))
 d=dict(via_osm=292662915,origen_local=[437250,4572050,900],codigo_crs='EPSG:25830',longitud_eje_m=round(L,6),nube_sha256=sha(npz),medicion_sha256=sha(R/'medicion_desembarco.json'),pendientes=coeff.round(8).tolist(),radio_m=radio,mezcla=dict(S_m=[a0,a1,b1,b0],E_m=[e1,e0]),celdas=len(cells),area_m2=round(reg.area,5),lados_perimetro=len(boundary),vertices=len(vertices),triangulos=len(faces),subdivisiones_por_lado=N,limites=list(reg.bounds),nodos_corregidos=int(altered.sum()),distancia_extremo_eje_m=round(reg.distance(sg.Point(B)),5),altura_extremo_antes_despues_m=[round(float(t),7) for t in [antigua(B.reshape(1,2))[0],nueva(B.reshape(1,2),patch)[0]]],pendiente_maxima=round(float(max(tilt)),6),diferencia_rasante_nodos_m=np.quantile(zs-z0,[0,1]).round(7).tolist(),contraste_toda_ventana=dict(previo=valorar(err),ensayo=valorar(result)),contraste_recorte=dict(previo=valorar(init-r[:,2]),ensayo=valorar(fix-r[:,2]),puntos_con_cambio_mayor_1mm=int(np.sum(abs(delta)>.001)),mayor_empeoramiento_m=round(float(np.max(abs(fix-r[:,2])-abs(init-r[:,2]))),6)),perfiles=profile,lectura='Se han subdividido las caras del terreno regular dentro de celdas que cortan la zona de control. Mezcla suave hacia la superficie compartida en los cuatro bordes. Los ecos de suelo se usan como observaciones y no como vértices. Este ajuste de rasante no asigna peldaños, descansos ni cambios de material.',credito=read(R/'control_escalera.json')['credito'])
 return patch,d
if __name__=='__main__':
 obs=nube(sys.argv[1]);q,d=crear(obs,sys.argv[1])
 for f in ['limites','triangulos','nodos_corregidos','diferencia_rasante_nodos_m','contraste_toda_ventana','contraste_recorte','pendiente_maxima']:print(f,d[f])
 print(d['perfiles'][4])
 if '--comparar' in sys.argv:
  variantes={n:(d.copy() if n==2 else crear(obs,sys.argv[1],n)[1]) for n in (1,2,3,4)}
  save('variantes_desembarco.json',variantes)
 if '--guardar' in sys.argv:
  save('Desembarco.json',q);d['malla_sha256']=sha(R/'Desembarco.json');save('control_desembarco.json',d)
