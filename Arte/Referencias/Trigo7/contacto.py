"""Comprueba la continuidad proyectada de las paredes y la relación zócalo–suelo."""
import sys
sys.dont_write_bytecode=True
from medir import *
from geometria_control import corte_vertical
from shapely import Polygon,unary_union
def valor(x):return round(float(x),6)
def limites(x):return [valor(f(x))for f in [np.min,np.max]]
def analizar(tr,a,b,z0,altura,actividad):
    w=float(np.linalg.norm(b-a));t=(b-a)/w;n=np.r_[t[1],-t[0]]
    def transformar(p):
        return np.stack([(p[...,:2]-a)@t,p[...,2],(p[...,:2]-a)@n],axis=-1)
    f=transformar(tr)
    # Detección de huecos por proyección de las caras opacas grandes de la pared.
    m1,m2,m3=f[...,:2].transpose(1,0,2);x=m2-m1;y=m3-m1
    areas=abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])*.5
    exterior=(np.max(f[:,:,2],axis=1)>.021)&(np.min(f[:,:,2],axis=1)>.02)
    caras=unary_union([Polygon(p) for p in f[exterior&(areas>.18),:,:2]])
    base=Polygon([(.018,z0+.01),(w-.018,z0+.01),*altura])
    omision=base.difference(caras)
    assert omision.area<.001
    # Efecto del desnivel a menos de 5 cm de la cara, a paso de 2 cm.
    u=np.linspace(.018,w-.018,int(np.ceil(w/.02))+1)
    v=actividad
    xy=a+u[:,None]*t+v*n
    z=piso(*xy.T)
    bajo=z-z0
    assert min(bajo)>.02
    # Franja vertical de control bajo el inicio de la fachada y en sus huecos.
    q=[]
    for h in [-.05,.05,.27,.87,1.51,2.1]:
        dz=z+h
        v0=corte_vertical(f,np.c_[u,dz])
        assert np.isfinite(v0).all() and np.min(v0)>.02
        q.append(dict(sobre_suelo_m=h,rayos=len(u),min_max_vuelo_visible_m=limites(v0)))
    # Cota libre de los elementos que sobresalen más de 25 cm del frente de DGC.
    vert=tr.reshape((-1,3))
    sup=transformar(vert)
    d=sup[:,2]>.25
    holgura=vert[d,2]-piso(*vert[d,:2].T)
    assert min(holgura)>2.
    return dict(area_proyectada_m2=valor(base.area),area_sin_forma_opaca_m2=valor(omision.area),
       abscisa_ensayada_m=limites(u),altura_suelo_m=limites(z),profundidad_zocalo_bajo_suelo_m=limites(bajo),
       vuelo_control_m=v,rasante_y_control=q,minimo_vertices_mas_de_025_m_de_vuelo_m=valor(min(holgura)))
def calcular():
    pieza,huella=triangulos(aqui/'Encuentro_Trigo7.glb')
    portal,h2=triangulos(aqui/'Portal_Trigo7.glb')
    f7=pieza[pieza[:,:,0].mean(axis=1)<42]
    f8=pieza[pieza[:,:,0].mean(axis=1)>=42]
    a,b=segmento(542,30)
    c,d=segmento(747,0)[0],segmento(748,8)[1]
    tapa7=[(np.linalg.norm(b-a)-.018,87.24),(5.102,87.74),(.018,87.74)]
    tapa8=[(np.linalg.norm(d-c)-.018,85.18),(.018,85.18)]
    T7=analizar(f7,a,b,76.875,tapa7,.041)
    T8=analizar(f8,c,d,73.595,tapa8,.049)
    alt=analizar(np.concatenate([f7,portal]),a,b,76.875,tapa7,.041)
    # Umbral hipotético nominal. Los extremos de su ancho ven terrenos diferentes.
    t=(b-a)/np.linalg.norm(b-a)
    n=np.r_[t[1],-t[0]]
    izq,der=5.444-.541,5.444+.541
    s=np.linspace(izq,der,57);ext=a+s[:,None]*t+.126*n
    umbral=portal[np.isclose(portal[:,:,2].max(axis=1),piso(*(a+5.444*t+.11*n))+.091,atol=.00002,rtol=0)]
    assert len(umbral)>0
    h=piso(*ext.T)
    z=np.max(umbral[:,:,2])
    alt.update(n_puntos_umbral=len(h),z_umbral_m=valor(z),rasante_umbral_extremos_m=[valor(h[0]),valor(h[-1])],
             altura_libre_umbral_en_todo_su_ancho_m=limites(z-h))
    return dict(sha256=huella,sha256_hipotesis=h2,T7=T7,T8=T8,T7_con_hipotesis=alt,
        procedimiento='Se prueban la cubierta visual del rectángulo de fachada hasta el arranque de cornisa, las bases y seis cortes con rayos normales a pared. Se omiten 18 mm en extremos y remates altos. El test no modela la transparencia del vidrio, un interior ni el paso del jugador a un local. El umbral es auxiliar. Sus cotas de los lados cambian con la rasante.')
if __name__=='__main__':
    d=calcular()
    (aqui/'Contacto.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k in ('T7','T8','T7_con_hipotesis'):
        print(k,d[k]['area_sin_forma_opaca_m2'],d[k]['profundidad_zocalo_bajo_suelo_m'],d[k].get('altura_libre_umbral_en_todo_su_ancho_m'))
