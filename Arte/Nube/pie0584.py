"""Resuelve la transición entre dos alturas de la parte 0584, sin mover nodos.
Uso: python Arte/Nube/pie0584.py /ruta/nube.npz. Requiere NumPy, Shapely y SciPy.
"""
from pathlib import Path
import numpy as np,sys,json,collections,math
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from shapely import contains_xy,Polygon,union_all
R=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8'))
d=read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
dem=np.array(read(R/'suelo2025.json'))
puntos=np.load(sys.argv[1])
c=puntos['c']==2
obs=np.column_stack([puntos[k][c] for k in ('x','y','z')]).astype(float)
O,F=np.array(d[584][1][0])[[-1,0]]
D=F-O;L=np.linalg.norm(D);D/=L;N=np.array([-D[1],D[0]])
S=(obs[:,:2]-O)@D;W=(obs[:,:2]-O)@N
calle=(W>-.15)&(W<3.6)&(S>-1.2)&(S<L+1.2)&(obs[:,2]>75)&(obs[:,2]<77.2)
def cota(t):
 mask=calle&(np.abs(S-t)<2.5)
 X=np.c_[np.ones(mask.sum()),S[mask]-t,W[mask]]
 z=obs[mask,2]
 assert len(X)>=28
 fit=least_squares(lambda a:X@a-z,[76.1,0.,0.],loss='cauchy',f_scale=.075)
 assert fit.success
 return float(fit.x[0]),len(X)
def xyz(u):
 i,j=divmod(u,611)
 return np.array([j*.5-152.5,152.5-i*.5,dem[i,j]])
def grilla(i,j):
 a=i*611+j;b=a+611
 return ((a,b,a+1),(b,b+1,a+1))
def signed(p):return float((p[:2]-O)@N)
def orden(a,b):return (min(a,b),max(a,b))
def uvw(p):return (p[:2]-O)@D,signed(p),p[2]
def zona():
 # Solo se subdividen aristas con salto hacia la ladera alta. El pie de la
 # transición queda 15 mm dentro de la envolvente en planta de la fachada.
 acciones={};nudos=[]
 for i in range(168,200):
  for j in range(305,329):
   for t in grilla(i,j):
    for x,y in zip(t,t[1:]+t[:1]):
     if orden(x,y) in acciones:continue
     a,b=xyz(x),xyz(y)
     if signed(a)>signed(b):x,y,a,b=y,x,b,a
     u,w0,h=uvw(a);v,w1,z=uvw(b)
     if not(w0<-.023 and w1>=-.015 and h>z+2.5):continue
     t=(-.015-w0)/(w1-w0);p=a+t*(b-a);s=(p[:2]-O)@D
     if not(.03<s<L-.03):continue
     g,n=cota(s)
     if p[2]<g+.066:continue
     # Conservar el lado alto con la interpolación actual y el lado de calle
     # con el plano de los retornos bajos. La unión abrupta queda en el muro.
     r=a+max(t*.43,t-.155/(w1-w0))*(b-a)
     nudos.append([float(s),float(p[2]),g,n])
     p[2]=g
     acciones[orden(x,y)]=[r,p] if x<y else [p,r]
 return acciones,nudos
acciones,nudos=zona()
assert len(acciones)==14
vertices=[];ids={};tri=[];celdas=[]
def punto(p):
 k=tuple(p)
 if k not in ids:ids[k]=len(vertices);vertices.append([float(x) for x in k])
 return ids[k]
def add(a,b,c):
 n=np.cross(b-a,c-a)[2]
 assert abs(n)>1.e-9
 if n<0:b,c=c,b
 tri.append([punto(a),punto(b),punto(c),0])
def par(x,y):
 r=acciones[orden(x,y)]
 return r if x<y else r[::-1]
def piezas(t):
 a,b,c=t
 edges=[(x,y) for x,y in zip(t,t[1:]+t[:1]) if orden(x,y) in acciones]
 if not edges:
  add(*[xyz(x) for x in t])
 elif len(edges)==1:
  a,b=edges[0]
  q=xyz(next(x for x in t if x not in (a,b)))
  r=[xyz(a),*par(a,b),xyz(b)]
  for i in range(3):add(q,r[i],r[i+1])
 else:
  assert len(edges)==2
  a=next(iter(set(edges[0])&set(edges[1])))
  b,c=[x for x in t if x!=a]
  u=[xyz(a),*par(a,b),xyz(b)];v=[xyz(a),*par(a,c),xyz(c)]
  add(u[0],u[1],v[1])
  for i in (1,2):
   add(u[i],u[i+1],v[i]);add(v[i],u[i+1],v[i+1])
for i in range(168,200):
 for j in range(305,329):
  tt=grilla(i,j)
  if any(orden(x,y) in acciones for t in tt for x,y in zip(t,t[1:]+t[:1])):
   celdas.append([i,j]);piezas(tt[0]);piezas(tt[1])
V=np.array(vertices)
caras=V[np.array(tri)[:,:3]]
superficies=[Polygon(t[:,:2]) for t in caras]
union=union_all(superficies)
assert abs(union.area-len(celdas)*.25)<1.e-7 and abs(sum(p.area for p in superficies)-union.area)<1.e-7
cnt=collections.Counter()
for a,b,c,_ in tri:
 for e in ((a,b),(b,c),(c,a)):cnt[orden(*e)]+=1
assert all(v in (1,2) for v in cnt.values())
for (a,b),n in cnt.items():
 if n==1:
  assert abs(np.linalg.norm(V[a,:2]-V[b,:2])-.5)<1.e-9
  assert abs(2*V[a,0]-round(2*V[a,0]))<1e-8
  assert abs(2*V[a,1]-round(2*V[a,1]))<1e-8
def z_anterior(p):
 f=2*(152.5-p[:,1]);l=2*(p[:,0]+152.5);i=f.astype(int);j=l.astype(int);u=f-i;r=l-j;g=dem
 return np.where(u+r<=1,g[i,j]*(1-u-r)+g[i,j+1]*r+g[i+1,j]*u,g[i+1,j+1]*(u+r-1)+g[i,j+1]*(1-u)+g[i+1,j]*(1-r))
def z_nuevo(p):
 out=z_anterior(p);m=np.zeros(len(p),bool)
 for a,b,c in caras:
  u,v=((p-a[:2])@np.linalg.inv(np.array([b[:2]-a[:2],c[:2]-a[:2]]))).T
  k=(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.00000001)
  out[k]=a[2]+(b[2]-a[2])*u[k]+(c[2]-a[2])*v[k];m|=k
 return out
pt=obs[contains_xy(union.buffer(.00001),*obs[:,:2].T)]
orig=z_anterior(pt[:,:2]);after=z_nuevo(pt[:,:2])
idx=np.abs(orig-after)>.00001
print('observaciones',len(pt),'alteradas',idx.sum())
assert not idx.any(), 'El pie altera un retorno del vuelo'
def stats(r):
 if not len(r):return None
 return {k:float(round(v,5)) for k,v in zip(('mediana','p95','maximo'),np.percentile(abs(r),[50,95,100]))}
controles=[]
for d in (0,.03,.1,.2,.3,.5,.75,1,1.5):
 s=np.linspace(.075,L-.04,1500);p=O+s[:,None]*D+d*N
 a,b=z_anterior(p),z_nuevo(p)
 q={'separacion_m':d,'z_minmax_antes':np.round([a.min(),a.max()],4).tolist(),'z_minmax_despues':np.round([b.min(),b.max()],4).tolist(),'longitud_sobre_76_5_m':round(float(np.sum(b>76.5)*L/len(b)),5),'variacion_max_cm_en_1cm':round(float(np.max(abs(np.diff(b))/np.diff(s))),5)}
 controles.append(q)
 m=(s>=2.8)&(s<=6.5)
 q['puertas_2_8_a_6_5_m']=dict(anterior=np.round([a[m].min(),a[m].max()],5).tolist(),actual=np.round([b[m].min(),b[m].max()],5).tolist())
 if d<=.3:assert b[m].max()<76.42
 if d>=.75:assert np.max(abs(a-b))<1.e-6
 print(q['separacion_m'],q['puertas_2_8_a_6_5_m'])
assert np.max(abs(z_nuevo(V[:,:2])-V[:,2]))<.0005
for i,j in celdas:
 for t in grilla(i,j):
  for key in t:
   assert tuple(xyz(key)) in ids
# Control predictivo en la banda de calzada contigua. No hay ecos dentro del empalme.
ii=np.flatnonzero(calle)
reserva=ii[np.random.default_rng(584).permutation(len(ii))[::5]]
val=[]
for i in reserva:
 mask=calle&(np.abs(S-S[i])<2.5)
 mask[reserva]=False
 if sum(mask)<14:continue
 X=np.c_[np.ones(mask.sum()),S[mask]-S[i],W[mask]-W[i]]
 fit=least_squares(lambda a:X@a-obs[mask,2],[76.1,0.,0.],loss='cauchy',f_scale=.075)
 val.append(fit.x[0]-obs[i,2])
malla={'celdas':celdas,'vertices':vertices,'triangulos':tri}
resumen=dict(criterio='Frente 0584. Subdivisión de aristas con salto alto en planta privada. Se interpola el pie con clase 2 baja de la propia calle, se deja 0,015 m hacia dentro y se une al nivel superior sin cambiar nodos existentes.',extremos=[O.tolist(),F.tolist()],area_m2=union.area,n_celdas=len(celdas),n_triangulos=len(tri),n_vertices=len(vertices),n_aristas_modificadas=len(acciones),filas='abscisa, cota en la arista anterior, estimación a pie de fachada y número de retornos de calle en el ajuste',ajustes=sorted(nudos),ecos=len(pt),alterados=int(idx.sum()),n_apoyos_calle=int(calle.sum()),reserva_franja_calle=len(val),errores_reserva_calle_m=stats(np.array(val)),residuos_antes_m=stats(orig-pt[:,2]),residuos_despues_m=stats(after-pt[:,2]),controles=controles)
def save(p,data): (R/p).write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
if '--guardar' in sys.argv:
 save('Pie0584.json',malla);save('control_0584.json',resumen)
