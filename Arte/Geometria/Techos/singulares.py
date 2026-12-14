"""Restricciones de altura en modelos singulares. Entrada NPZ generada por Arte/Nube/recortar.py."""
from ajustar import *
from scipy.optimize import least_squares
from shapely import MultiPoint,union_all
X,Y,Z=q[:,:3].T
def shape(i):
    rings=allparts[i][1]
    return Polygon(rings[0],rings[1:])
def stats(z):
    return {'n':len(z),'mediana':round(float(np.median(z)),4),'p95':round(float(np.percentile(z,95)),4),'p98':round(float(np.percentile(z,98)),4),'max':round(float(z.max()),4)}
def where(p):
    return contains_xy(p,X,Y)
def coords(P,Q):
    W=math.dist(P,Q)
    T=(Q-P)/W;N=np.array([T[1],-T[0]])
    return (q[:,:2]-P)@T,(q[:,:2]-P)@N,T,N
def fitted(source,residual,start):
    result=least_squares(residual,start,loss='soft_l1',f_scale=.048)
    assert result.success
    return {'ajuste':result.x.round(5).tolist(),'residuo_absoluto_m':stats(abs(result.fun)),'z_observada_m':stats(source)}
A,B=np.array([1.21,71.82]),np.array([2.81,76.04])
u,v,T,N=coords(A,B)
m=where(shape(591).buffer(-.18))&(Z>87)
x,y,z=u[m],-v[m],Z[m]
gate=fitted(z,lambda v:np.minimum(v[0]+v[1]*x+v[2]*y,v[3]+v[4]*x+v[5]*y)-z,[87.8,0,.4,90,0,-.4])
gate['coordenadas']='x de (1.21,71.82) hacia (2.81,76.04), y hacia el museo perpendicular. z = min(a+b·x+c·y,d+e·x+f·y).'
P,Q=np.array([47.35,-20.64]),np.array([50.69,-11.28])
u,v,T,N=coords(P,Q)
m=(u>0)&(u<9.94)&(v> -3.4)&(v<.22)&(Z>87.8)&(Z<89.6)
x,y,z=u[m],v[m],Z[m]
castle=fitted(z,lambda v:v[0]+v[1]*x+v[2]*y-z,[87.95,0,-.38])
castle['coordenadas']='x desde (47.35,−20.64) hacia (50.69,−11.28), y positivo hacia la plaza. z = a+b·x+c·y en faldón frontal bajo.'
castle['rasante_plaza_m']=at(np.vstack([P+(Q-P)*f+N*.4 for f in np.arange(0,1.1,.1)])).round(3).tolist()
castle['torres']=[]
for lo,hi in [(38,56),(19,38),(10,18)]:
    a=np.array(allparts[539][1][0][lo:hi])
    cen=np.linalg.lstsq(np.c_[2*a,np.ones(len(a))],(a*a).sum(axis=1),rcond=None)[0][:2]
    rad=np.linalg.norm(a-cen,axis=1).mean()
    filter0=(np.linalg.norm(q[:,:2]-cen,axis=1)<rad)&(Z>90)&(Z<99)
    castle['torres'].append({'centro':cen.round(4).tolist(),'radio':round(float(rad),4),'z_90a99_m':stats(Z[filter0])})
m=(Z>99)&(u>0)&(u<4)&(v<-3)&(v>-8)
castle['espadana']={'centro_superior_xy_m':np.array([np.median(u[m]),np.median(v[m])]).round(3).tolist(),'z_m':stats(Z[m])}
# El polígono 539 incluye varios cuerpos. Limitar la reconstrucción alta a los
# proyectados sobre su huella y con apoyo próximo de clase 6 sobre cota 94.
mask=where(shape(539).buffer(-.12))&(Z>94)&(Z<99)&(v<-7.37)
sel=q[mask]
support=MultiPoint(sel[:,:2]).buffer(.91,quad_segs=3).simplify(.24)
zone=Polygon([P+T*x+N*y for x,y in [(-20,-7.3),(15,-7.3),(15,-35),(-20,-35)]])
part=shape(539).intersection(support).intersection(zone)
if part.geom_type=='MultiPolygon':part=max(part.geoms,key=lambda p:p.area)
# Límite del paño elevado, sin nuevos patios ni anexos fuera del contorno.
print("interiores reales",len(part.interiors),len(shape(539).interiors))
assert part.difference(shape(539)).area<1e-4 and part.is_valid
def top_mesh(footprint,samples,step=1.38):
    pts,t,edges=triangulate(footprint,step)
    z,d=pred(pts,samples)
    inside=contains_xy(footprint,*samples[:,:2].T)
    err=validation(np.c_[pts,z],t,samples[inside])
    jump=float(np.max(np.ptp(z[t],axis=1)))
    assert jump<3
    return {'puntos':np.c_[pts,z].round(5).tolist(),'tri':t.tolist(),'limite':edges.tolist()},dict(area_m2=round(footprint.area,3),triangulos_superiores=len(t),desnivel_local_maximo_m=round(jump,3),
        distancia_ecos_m=stats(d),z_observada_m=stats(samples[:,2]),residuo_absoluto_ajuste_m=stats(err))
shell,castle['cuerpo_posterior']=top_mesh(part,sel,1.7)
norte=union_all([shape(i) for i in [817,819]])
mask=where(norte.buffer(-.14))&(Z>91.5)
print('excluidos norte por cota baja',int((where(norte.buffer(-.14))&(Z<=91.5)).sum()))
north,nstat=top_mesh(norte,q[mask],1.22)
nstat['excluidos_bajo_91_5_m']=int((where(norte.buffer(-.14))&(Z<=91.5)).sum())
credit='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. Dirección General del Catastro, 40227, producto derivado sin carácter oficial.'
report={'nube_sha256':hashlib.sha256(cloud.read_bytes()).hexdigest(),'credito':credit,'vuelo':'2025-09-13',
    'alcance':'Clase 6. Residuos del ajuste interno en cubierta, no precisión de fachada. Cotas locales en metros, sumar 900 para altitud.',
    'Azogue':gate,'Castillo':castle,'Norte':nstat}
print(json.dumps(report,ensure_ascii=False,indent=2))
(root/'singulares.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(root/'envolventes.json').write_text(json.dumps({'539':shell,'817_819':north},separators=(',',':')),encoding='utf-8')
