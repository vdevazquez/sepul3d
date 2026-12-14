"""Revisión de la banda que colinda con la parte 0538 en el testero norte.
Mantiene el cuerpo alto de control como fuente y recorta sólo su coronación.
"""
from pathlib import Path
import numpy as np
from shapely import Polygon
from collections import Counter
import json,sys
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
base=root.parents[2]/'BaseOriginal'/'Base_Sepulveda'
parts=read(base/'Volumenes_Catastro.json')
control=read(root.parent/'Techos'/'envolventes.json')['539']
A,B=np.array(parts[539][1][0][6:8])[::-1]
t=(B-A)/np.linalg.norm(B-A);nr=t[::-1]*[1,-1]
if abs((np.array([41.75,-17.48])-A)@nr)<1:raise RuntimeError('Orientación')
if (np.array([41.75,-17.48])-A)@nr<0:nr*=-1
L=np.linalg.norm(B-A)
raw=np.load(sys.argv[1])
x,y,z,c=[raw[k]for k in 'xyzc']
mask=(x>35)&(x<48)&(y>-9)&(y<3)
x,y,z,c=[a[mask]for a in [x,y,z,c]]
u,d=((np.c_[x,y]-A)@w for w in [t,nr])
hi=(u>1.0)&(u<10.)&(z>94.35)&(z<95.45)&(d>-.3)&(d<1.6)
low=(u>1.0)&(u<10.)&(z>89.6)&(z<90.9)&(d>-.16)&(d<.31)
def stats(a):
    if not len(a):return None
    return dict(n=len(a),min=round(float(min(a)),5),mediana=round(float(np.median(a)),5),max=round(float(max(a)),5))
secciones=[]
for k in range(1,10):
    q=(u>=k)&(u<k+1)
    secciones.append(dict(s=k,d_coincidente_Z_alta_m=stats(d[hi&q]),z_bajo_m=stats(z[low&q])))
print(secciones)
def cutoff(p):return (p[:2]-A)@nr-.45
assert min(d[hi])>.45
assert max(d[low])<.45
assert np.count_nonzero(low)>=5
lo_z=round(float(np.median(z[low])),4)
def tranche(sgn):
    anchors={};points=[];faces=[]
    def get(v):
        p=v.copy()
        if sgn<0:
            s=(p[:2]-A)@t
            p[2]=lo_z+1.102*min(1,max(0,(s-10.13)/.46))
        k=tuple(p.round(6))
        if k not in anchors:
            anchors[k]=len(points)
            points.append(k)
        return anchors[k]
    for tri in control['tri']:
        ring=[np.array(control['puntos'][i])for i in tri]
        out=[]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            u,v=sgn*cutoff(a),sgn*cutoff(b)
            if u>=0:out.append(get(a))
            if u*v<0:out.append(get(a+(b-a)*u/(u-v)))
        for j in range(2,len(out)):faces.append([out[0],out[j-1],out[j]])
    counts=Counter(tuple(sorted((a,b)))for i,j,k in faces for a,b in [(i,j),(j,k),(k,i)])
    contour=[[a,b]for i,j,k in faces for a,b in [(i,j),(j,k),(k,i)]if counts[tuple(sorted((a,b)))]==1]
    check=Counter(a for a,b in contour)
    assert max(counts.values())==2 and max(check.values())==1
    return dict(puntos=points,tri=faces,limite=contour)
def area(data):
    q=np.array(data['puntos'])[data['tri']]
    cross=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2]
    assert np.min(cross)>0
    return np.sum(cross)*.5
high=tranche(1);lower=tranche(-1)
print(A,B,L,lo_z,area(high),area(lower),area(control))
assert abs(area(high)+area(lower)-area(control))<1e-4
out={'vuelo':'LiDAR 2025, clases 5 y 6 en la zona de cubierta, referencias de nivel sin medir la medianera interior.',
    'secciones':secciones,'criterio':'Abscisa desde el vértice 7 hacia el 6 de la parte 0539. Se mide el alcance mínimo de Z local >94,35 m y la mediana de la banda de 89,60 a 90,90 junto al plano del Catastro. La parte baja no se mueve.',
    'alto_d_m':stats(d[hi]),'bajo_Z_m':stats(z[low]),'alto_Z_m':stats(z[hi]),'bajo_d_m':stats(d[low]),
    'retranqueo_m':.45,'area_alta_m2':round(area(high),5),'area_baja_m2':round(area(lower),5),'area_control_m2':round(area(control),5),
    'apoyos_bajos_udzc':np.c_[u[low],d[low],z[low],c[low]].round(4).tolist(),
    'apoyos_altos_udzc':np.c_[u[hi],d[hi],z[hi],c[hi]].round(4).tolist(),
    'limitaciones':'El frente original sigue representando la planta. No se conoce el ángulo real de la caída en la cubierta. La última transición representa el cambio de nivel hasta el fondo de la pieza.'}
(root/'control_retranqueo.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
(root/'quiebro.json').write_text(json.dumps({'alta':high,'baja':lower},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
