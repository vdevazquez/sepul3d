"""Relaciones exteriores observables del frente de Los Fueros. Sin descarga ni copia fotográfica.
La foto V21 de Michael Jean tiene licencia CC BY-SA 3.0. Puntos y rectificación de contraste bajo
la misma licencia. Véase LEEME.md. La foto no contiene una fecha original de toma.
"""
from pathlib import Path
import sys,math
sys.dont_write_bytecode=True
from cubierta import *
from lectura_moviles import proyectar
from scipy.optimize import least_squares
def punto(i,j,z):
    return [*P[i][1][0][j],z]
def centro(i,z):
    return [*Polygon(P[i][1][0]).centroid.coords[0],z]
def pose21():
    puntos=[
      (punto(490,7,89.65),[522,590]),(punto(490,5,89.78),[917,591]),
      (punto(491,2,86.20),[982,631]),(punto(493,3,86.84),[1225,632]),(punto(491,2,77.10),[982,754]),
      (punto(395,1,131.55),[592,66]),(centro(395,133.14),[647,48]),(punto(395,3,131.55),[703,70])]
    def f(x):
        uv=proyectar(x[:6],[p for p,v in puntos],x[6],[1000,666.5])
        return (uv-np.array([v for p,v in puntos])).ravel()
    escala=[100,450,30,.15,.05,.01,5000]
    seed=[110,-450,112,.25,-.06,0.,5700.]
    r=least_squares(f,seed,x_scale=escala)
    r=least_squares(f,r.x,x_scale=escala,loss='soft_l1',f_scale=4.)
    e=r.fun.reshape(-1,2)
    assert r.success
    return dict(pose=r.x[:6].tolist(),focal_px=float(r.x[6]),tamano_px=[2000,1333],
       apoyos_m_px=puntos,error_imagen_por_apoyo_px=red(e),
       error_euclideo_p50_p95_max_px=red(np.percentile(np.linalg.norm(e,axis=1),[50,95,100])),
       supuestos='Óptica ideal y centro de imagen fijo. Ángulo, punto de toma e intrínsecos correlacionados. Control sobre los apoyos del ajuste. No es una medición de precisión.')
def eje(i):
    k={490:[7,6,5],489:[5,4],488:[5,4]}[i]
    xy=np.array(P[i][1][0])[k]
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    def xyz(s,z):
        j=max(0,min(len(u)-2,np.searchsorted(u,s,side='right')-1))
        return [*(xy[j]+(xy[j+1]-xy[j])*(s-u[j])/(u[j+1]-u[j])),z]
    return u,xyz
def localizar(v,i,box):
    # Aproximación de los cuatro límites visibles por rectificación sobre la
    # poligonal catastral. Las jambas y las impostas tienen profundidad.
    us,xyz=eje(i)
    def p(s,z):return proyectar(v['pose'],[xyz(s,z)],v['focal_px'],[1000.,666.5])[0]
    def inv(u,w):return least_squares(lambda q:p(*q)-[u,w],[us[-1]/2,82.]).x
    x,y,X,Y=box
    q=inv(x,(y+Y)/2)[0];Q=inv(X,(y+Y)/2)[0]
    z=inv((x+X)/2,Y)[1];Z=inv((x+X)/2,y)[1]
    return red([q,Q,z,Z])
def leer_huecos():
    v=pose21()
    # Límites de luz aproximados. En los umbrales ocultos Y solo alcanza el último punto visible.
    datos={490:[
      ('bajo',552,725,558,732),('bajo',580,724,588,736),('bajo',616,721,625,734),
      ('porton',669,730,712,766),('bajo',763,719,772,731),('bajo',822,726,831,738),('bajo',880,726,889,738),
      ('medio',557,672,566,685),('medio',618,672,632,700),('balcon',690,673,705,700),
      ('medio',752,673,766,700),('medio',821,673,835,700),('alto',556,624,566,640),
      ('antepecho',619,629,633,654),('balcon',688,621,707,654),('balcon',750,621,768,654),
      ('antepecho',821,629,835,654),('alto',891,619,901,637)],
      488:[('puerta',114,757,125,779),('puerta',130,757,142,779),('balcon',99,706,112,737),('balcon',98,663,111,692)],
      489:[('porton',258,755,293,787),('medio',212,716,221,726),('balcon',271,708,286,738),
           ('alto',212,669,223,682),('balcon',271,670,286,696)]}
    v['lectura']={}
    for i,r in datos.items():
        v['lectura'][i]=[dict(tipo=t,limites_px=b,extremos_u_z_m=localizar(v,i,b))for t,*b in r]
    v['elementos_490']={k:localizar(v,490,b)for k,b in [
        ('moldura media',[784,674,801,700]),('balcon medio',[673,700,723,704]),
        ('balcon alto',[677,654,777,658]),('luz oeste',[653,706,658,715]),('luz este',[906,712,911,722])]}
    return v
if __name__=='__main__':
    v=leer_huecos()
    for i,g in v['lectura'].items():
        print(i)
        for p in g:print(p['tipo'],np.round(p['extremos_u_z_m'],2))
    print(v['elementos_490']);print(v['error_euclideo_p50_p95_max_px'])
    (raiz/'V21.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
