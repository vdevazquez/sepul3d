"""Cosido de la rotura de pendiente de Barbacana al terreno regular. Shapely 2.2 y NumPy."""
import numpy as np,shapely as sg,json,collections,math
from pathlib import Path
src=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text())
r=load(src.parent/'Precision'/'Barbacana'/'roturas.json')
sections=[s for s in r['secciones'] if s['integrar']]
dem=load(src/'suelo2025.json')
origin,along,across=(np.asarray(r[k]) for k in ('O_local','T','N'))
def pos(u,w):return origin+u*along+w*across
def zxy(a):
 x,y=a
 j=2*(152.5+x);i=2*(152.5-y);b,c=int(i),int(j)
 t,u=j-c,i-b;q=dem[b];s=dem[b+1]
 if t+u<=1:return q[c]*(1-u-t)+q[c+1]*t+s[c]*u
 return s[c+1]*(t+u-1)+s[c]*(1-t)+q[c+1]*(1-u)
def pz(q):return [*q,zxy(q)]
assert len(sections)==22
L=np.array([s['pie'] for s in sections]);R=np.array([s['coronacion'] for s in sections])
M=np.array([s['arranque'] for s in sections])
A=np.array([pz(p[:2]-.25*across) for p in L])
B=np.array([pz(pos(s['u'],2.4)) for s in sections])
core=sg.Polygon(np.vstack((A[:,:2],B[::-1,:2]))).buffer(.17,join_style="round")
def xy(i,j):return (j*.5-152.5,152.5-i*.5)
cut=[];boxes=[]
for i in range(195,270):
 for j in range(313,370):
  box=sg.box(*xy(i+1,j),*xy(i,j+1))
  if core.intersects(box):cut.append([i,j]);boxes.append(box)
border=sg.unary_union(boxes)
assert isinstance(border,sg.Polygon) and not border.interiors
assert not border.intersects(sg.Polygon(r['solape_norte']['huella_local']))
rim=border.exterior.coords[:-1]
eps=1e-8
assert all(abs(math.dist(a,b)-.5)<eps for a,b in zip(rim,rim[1:]+rim[:1]))
vertices=[];ids={};triangles=[]
def point(q):
 x,y,z=map(float,q);p=(x,y)
 if p not in ids:
  ids[p]=len(vertices);vertices.append([x,y,z])
 else:assert abs(z-vertices[ids[p]][2])<eps
 return ids[p]
def tri(a,b,c,material):
 v=np.array([vertices[a],vertices[b],vertices[c]])
 n=np.cross(v[1]-v[0],v[2]-v[0])
 assert abs(n[2])>1e-8
 if n[2]<0:b,c=c,b
 triangles.append([a,b,c,material])
for v in rim:point(pz(v))
for row in [A,L,M,R,B]:
 for v in row:point(v)
for line0,line1,material in [(A,L,0),(L,M,1),(M,R,2),(R,B,0)]:
 for i in range(len(line0)-1):
  a,b,c,d=map(point,(line0[i],line0[i+1],line1[i+1],line1[i]))
  tri(a,b,d,material);tri(d,b,c,material)
inner=[tuple(p[:2]) for p in [*A,L[-1],M[-1],R[-1],*B[::-1],R[0],M[0],L[0]]]
geo=sg.Polygon(rim,[inner]);assert geo.is_valid
for t in sg.constrained_delaunay_triangles(geo).geoms:
 tri(*(ids[v] for v in t.exterior.coords[:-1]),0)
sides=collections.Counter()
S=0
for a,b,c,typ in triangles:
 for x,y in [(a,b),(b,c),(c,a)]:sides[tuple(sorted((x,y)))]+=1
 p,q,r0=[np.asarray(vertices[k]) for k in (a,b,c)]
 S+=np.cross(q-p,r0-p)[2]*.5
rim_sides=set(tuple(sorted((ids[a],ids[b]))) for a,b in zip(rim,rim[1:]+rim[:1]))
assert all(n==(1 if s in rim_sides else 2) for s,n in sides.items())
assert rim_sides<=sides.keys()
assert abs(S-len(cut)*.25)<1e-7
separation=sg.LineString([s['eje'][:2] for s in sections]).distance(border)
print("Separación al eje",separation);assert separation>1
metrics={'area_horizontal_m2':float(S),'vertices':len(vertices),'triangulos':len(triangles),'borde_compartido':len(rim),'celdas':len(cut),'minimo_distancia_recorte_eje_m':separation,'minimo_distancia_recorte_0585_m':border.distance(sg.Polygon(r['solape_norte']['huella_local'])),'aristas_libres_interiores':0,'caras_duplicadas':0}
patch={'version':1,'origen':r['origen'],'crs':r['crs'],'celdas':cut,'vertices':vertices,'triangulos':triangles,'materiales':['terreno','pie a arranque estimado','frente alto medido, material desconocido'],'control':metrics,'credito':r['credito']}
# El primer ajuste se conserva en disco. La segunda superficie reutiliza el
# recorte completo y las secciones de base y coronación.
import os,subprocess,sys
import hashlib
estudio=src.parent/'Geometria'/'Barbacana'
entrada=estudio/'Borde_referencia.json'
entrada.write_text(json.dumps(patch,separators=(',',':'),ensure_ascii=False),encoding='utf-8')
subprocess.run([sys.executable,str(estudio/'arranque.py')],check=True,
               env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
control=load(estudio/'control_arranque.json')
datos=(estudio/'Borde_ensayo.json').read_bytes()
assert control['entrada']==hashlib.sha256(entrada.read_bytes()).hexdigest()
assert control['salida']==hashlib.sha256(datos).hexdigest()
g=control['geometria']
assert g['misma_union'] and g['mismas_secciones_pie_y_coronacion'] and g['mismos_triangulos_material_0_y_cotas']
assert json.loads(datos)['celdas']==cut
dest=src/'Borde.json'
dest.with_suffix('.tmp').write_bytes(datos)
dest.with_suffix('.tmp').replace(dest)
print('Calzada y perímetro invariantes',g)
