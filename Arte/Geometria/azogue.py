"""Solamente para el laboratorio de colisión, en metros locales. No representa la puerta."""
import json, math, sys
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parent
base=(Path(sys.argv[1]) if len(sys.argv)>1 else root.parents[1]/'BaseOriginal')/'Base_Sepulveda'
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def save(name,v): (root/(name+".json")).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
p=load(base/'Volumenes_Catastro.json')[591][1][0]
if sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))<0: p.reverse()
a,b=next(r[2][1:3] for r in load(base/'Calles_OSM.json') if r[-1]=='31729919')
amin,amax=load(root/'volumenes.json')[591]
W=2.1
h=80.48
L=math.dist(a,b)
def offset(P): return -1.13+((P[1]-a[1])*(b[0]-a[0])-(P[0]-a[0])*(b[1]-a[1]))/L
def edges(r): return zip(r,r[1:]+r[:1])
def clip(r,t,sign):
    out=[]
    for A,B in edges(r):
        da,db=(offset(A)-t)*sign,(offset(B)-t)*sign
        if da>=0:out.append(A)
        if da*db<0:out.append([round(x+(y-x)*da/(da-db),6) for x,y in zip(A,B)])
    return out
tri=[]
feet=[clip(p,W/2,1),clip(p,-W/2,-1)]
cen=clip(clip(p,W/2,-1),-W/2,1)
def oriented_area(r):
    return sum(a*d-b*c for (a,b),(c,d) in edges(r))*.5
control=[]
def cap(r,z,dir):
    # La esquina norte de 0591 es cóncava. Se rota la raíz del abanico
    # hasta que cada triángulo tenga área positiva en planta.
    for j in range(len(r)):
        v=r[j:]+r[:j]
        facets=[[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)]
        areas=[oriented_area(q)for q in facets]
        if min(areas)>1e-10:break
    else:raise ValueError('La tapa requiere una triangulación no radial')
    diff=abs(sum(abs(q)for q in areas)-oriented_area(r))
    assert diff<1e-9
    control.append(dict(z=z,normal=dir,origen=v[0],triangulos=len(facets),diferencia_area_m2=round(diff,10),minima_area_m2=round(min(areas),8)))
    for face in facets:
        tri.append([[*q,z]for q in face[::dir]])
def wall(a,b,z0,z1):
    tri.extend([[[*a,z0],[*b,z0],[*b,z1]],[[*a,z0],[*b,z1],[*a,z1]]])
for r in feet+[cen]:
    cap(r,amax,1)
    cap(r,h if r is cen else amin,-1)
    for A,B in edges(r):
        internal=abs(offset(A)-offset(B))<1e-5 and abs(abs(offset(A))-W/2)<1e-5
        if not internal: wall(A,B,h,amax)
        if r is not cen:wall(A,B,amin,h)
pair=Counter((tuple(a),tuple(b)) for t in tri for a,b in edges(t))
assert all(n==1 and pair[b,a]==1 for (a,b),n in pair.items())
assert abs(sum(oriented_area(t)for t in feet+[cen])-oriented_area(p))<.00001
save('control_tapas',dict(tapas=control,caras=len(tri),aristas_pareadas=len(pair)//2))
save('azogue_tri',tri)
save('azogue_pies',feet)
save('azogue_col',[list(e) for r in feet for e in edges(r)])
print("Vano técnico independiente, solo laboratorio. Ancho",W,"m. Z",h,"m. Triángulos",len(tri),"apoyos",feet)
