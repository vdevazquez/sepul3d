"""Frente de la parte 0585. Cubierta parcial y trasdós alto en el contacto de Barbacana."""
from ajustar import *
from scipy.optimize import least_squares
from shapely import contains_xy,Polygon,LineString,Point
from shapely.ops import unary_union
ring=np.array(allparts[585][1][0])
A,B=ring[[5,0]]
T=(B-A)/np.linalg.norm(B-A);N=np.array([T[1],-T[0]])
site=(raw['x']>5)&(raw['x']<16)&(raw['y']>43)&(raw['y']<57)
x,y,z,c=[raw[k][site].astype(float) for k in ('x','y','z','c')]
xy=np.c_[x,y]
u=(xy-A)@T;w=(xy-A)@N
P=Polygon(ring)
inside=contains_xy(P,x,y)
def summary(q):
    return {'n':len(q),'min_p05_p50_p95_max_m':np.percentile(q,[0,5,50,95,100]).round(5).tolist()}
def fit(X,t):return least_squares(lambda p:X@p-t,np.r_[np.median(t),np.zeros(X.shape[1]-1)],loss='cauchy',f_scale=.099).x
def result(X,t):
    coeff=fit(X,t)
    e=[]
    for m in np.array_split(np.argsort(X[:,1]),5):
        h=fit(np.delete(X,m,axis=0),np.delete(t,m))
        e.extend(abs(X[m]@h-t[m]))
    return coeff,{'coeficientes':coeff.round(8).tolist(),'ajuste':summary(abs(X@coeff-t)),'cinco_bandas':summary(e)}
# La primera franja comparte altura aparente con el alero de 0584.
high=inside&(c==6)
sel_h=(u>0)&(u<3.17)&(w>-.52)&(w<1.53)&(z>83.51)&(z<84.61)
sel_l=(u>3.64)&(u<9.21)&(w>-.51)&(w<.96)&(z>77.71)&(z<79.1)
sel_wall=(u>3.36)&(u<9.3)&(w>.62)&(w<1.84)&(z>79.4)&(z<85.57)
sel_shelf=(u>3.36)&(u<9.3)&(w>2.25)&(w<3.5)&(z>85.83)&(z<86.53)&(c==2)
mat=np.c_[np.ones(len(u)),u,w]
H,rh=result(mat[sel_h],z[sel_h])
L,rl=result(mat[sel_l],z[sel_l])
W,rw=result(mat[sel_wall,:2],w[sel_wall])
J,rj=result(mat[sel_shelf,:2],z[sel_shelf])
for line,mask in [(rh,sel_h),(rl,sel_l),(rw,sel_wall),(rj,sel_shelf)]:
    line.update(u_m=summary(u[mask]),w_m=summary(w[mask]),z_local_m=summary(z[mask]),
                clases={int(k):int(sum(mask&(c==k)))for k in np.unique(c[mask])})
print('ALTO',rh,'\nBAJO',rl,'\nTRASDOS',rw,'\nPOSTERIOR',rj)
print('anillo local',np.c_[(ring-A)@T,(ring-A)@N].round(5))
print('apoyos',int(high.sum()),np.percentile(u[high],[0,100]),np.percentile(z[high],[0,100]))
def world(u,w):return tuple(A+T*u+N*w)
def uw(p):
    q=np.array(p)-A;return np.stack([q@T,q@N],axis=-1)
loop=Polygon(np.c_[(ring-A)@T,(ring-A)@N])
edge=round((u[sel_h].max()+u[sel_l].min())/2,3)
back=lambda v:W[0]+W[1]*v
high_mask=Polygon([(-1,-1),(edge,-1),(edge,4),(-1,4)])
rear_mask=Polygon([(-1,back(-1)),(12,back(12)),(12,4),(-1,4)])
front=loop.difference(high_mask)
panels=[('alero',loop.intersection(high_mask),H),('bajo',front.difference(rear_mask),L),('muro',front.intersection(rear_mask),np.r_[J,0])]
assert abs(sum(o.area for _,o,_ in panels)-P.area)<1.e-6
vertices=[];triangles=[];edges=[];shapes=[]
for key,geom,coef in panels:
    verts,t,border=triangulate(geom,1.58)
    top=(np.c_[np.ones(len(verts)),verts]@coef).round(7)
    coords=np.array([world(*v)for v in verts]).round(8)
    points=np.c_[coords,top]
    # El marco u,w invierte la orientación respecto de los ejes mundiales.
    t=t[:,::-1];border=border[:,::-1]
    sub=points[t,:2]
    assert np.all(np.linalg.det(sub[:,1:,:]-sub[:,0:1,:])>0)
    print(key,len(points),len(t),round(float(geom.area),4),top.min(),top.max(),round(float(at(coords).min()),3))
    start=len(vertices)
    vertices.extend(points.tolist());triangles.extend((t+start).tolist());edges.extend((border+start).tolist())
    shapes.append({'id':key,'puntos':points.tolist(),'tri':t.tolist(),'limite':border.tolist(),'superficie_m2':round(float(geom.area),6),
                   'limites_locales':np.array(geom.exterior.coords).round(8).tolist(),'coeficiente':coef.round(8).tolist()})
alltri=np.array(vertices)[np.array(triangles),:2]
union=unary_union([Polygon(t)for t in alltri])
assert union.symmetric_difference(P).area<1.e-5
data={'585':{'puntos':vertices,'tri':triangles,'limite':edges,'panos':shapes,'base':75.245}}
(root/'Remate.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
r={'parte':585,'origen':A.tolist(),'tangente':T.tolist(),'interior':N.tolist(),
   'referencia':'DGC 40227, Barbacana 9 de 14/04/2015. Solo borde izquierdo visible. Fábrica de piedra al fondo y una porción baja revocada con remate de teja. No se pueden contar los vanos de la parte 0585. LiDAR PNOA 13/09/2025 y ortofoto expedita.',
   'convencion':'u medido hacia el sur desde (9,32 55,09) sobre F0585-00-005, w positivo hacia el interior. Planos z=a+bu+cw, paramento w=a+bu y plataforma z=a+bu.',
   'superficie_m2':round(P.area,6),'retornos_en_huella':int(inside.sum()),'clase6_en_huella':int(high.sum()),
   'clase6_u_en_huella':summary(u[high]),'alero':rh,'bajo':rl,'paramento':rw,'plataforma':rj,
   'salto_ensayado_u':edge,'intervalo_sin_seccion_u':[round(float(u[sel_h].max()),5),round(float(u[sel_l].min()),5)],
   'desviacion_planta_m2':float(union.symmetric_difference(P).area),
   'pie_ensayo_local':75.245,'aviso':'Solo 15 retornos de clase 6 dentro de la huella y todos en la franja septentrional. La proyección baja se evalúa con las clases 1, 3 y 4. Faltan sección terrestre, borde de fábrica, juntas y vanos. El corte vertical en la zona de transición conserva una incertidumbre de más de un metro.',
   'credito':read(root/'singulares.json')['credito'],'nube_sha256':hashlib.sha256(cloud.read_bytes()).hexdigest()}
(root/'control_remate.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf-8')
