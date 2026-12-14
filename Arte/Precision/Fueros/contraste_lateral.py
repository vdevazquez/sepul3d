"""La salida hacia el Trigo. Estudio óptico, radiométrico y altimétrico del hueco al sur de LF01."""
from paño import *
lf=leer(D/'LF01.json')
t1=next(t for t in leer(G/'firmes.json')if t['id']=='T01')
q=np.array(lf['puntos'])
j=q[:,0].argmax()
sur=q[:j+1];norte=q[j+1:][::-1]
assert (np.diff(sur[:,0])>0).all()and(np.diff(norte[:,0])>0).all()
lfp=sh.Polygon(q);tp=sh.Polygon(t1['puntos'])
d=y-np.interp(x,sur[:,0],sur[:,1]);dm=y-np.interp(x,L[:,0],L[:,1])
apoyo=(abs(z-rasante)<.275)&(c<=4)&(c>=1)&(dm>.10)
calzada=y-np.interp(x,norte[:,0],norte[:,1])
def datos(g):
    if not g.any():return {}
    return {'n':int(g.sum()),'elevacion':stats(z[g]),'intensidad':stats(intensidad[g]),'rgb_lidar':stats(np.mean(eco[g,11:14],axis=1)/256.),'orto':stats(np.mean(muestrear(eco[g,:2]),axis=1))}
def bloques(a,b):
    g=(x>=a)&(x<b)&apoyo
    return {'x':[a,b],'zona_sur':datos(g&(d<-.235)&(d>-2.25)),'LF01':datos(g&(d>.14)&(calzada<-.14)),'calzada':datos(g&(calzada>.28)&(calzada<1.71))}
def escalon(a,b):
    g=(x>=a)&(x<b)&apoyo&(c==2)&(abs(d)<.975)
    # Ajuste local a ambos lados, con la misma pendiente longitudinal.
    N=np.c_[np.ones(g.sum()),x[g]-(a+b)/2,d[g],1.*(d[g]>0)]
    u=d[g]
    h=z[g]
    T=np.linalg.lstsq(N,h,rcond=None)[0]
    for _ in range(4):
        w=1./np.sqrt(1.+((N@T-h)/.028)**2)
        T=np.linalg.lstsq(N*w[:,None],h*w,rcond=None)[0]
    return {'x':[a,b],'n0':int(sum(u<0)),'n1':int(sum(u>0)),'desnivel':red(T[3]),'residuo':stats(h-N@T)}
def objetos():
    # Cotas, alcance, patrón de intensidad y forma de la agrupación levantada.
    p=(x>=10)&(x<=14.7)&(y>=-53.5)&(y<=-50.65)&(z>78.56)&(z<79.05)&(c>=3)&(c<=5)
    X,Y=x[p],y[p]
    a=sh.minimum_rotated_rectangle(sh.MultiPoint(np.c_[X,Y]))
    return dict(n=len(X),xy=np.round(sh.get_coordinates(a)[:4],3).tolist(),z=stats(z[p]),sobre_firme=stats(z[p]-tri(eco[p,:2],dem)))
if __name__=='__main__':
    q0=lfp.intersection(tp)
    enlace=dict(LF01=sur[-1].tolist(),T01=t1['puntos'][-1],longitud=red(math.dist(sur[-1],t1['puntos'][-1])),area_solapada=red(q0.area),borde_T01=red(math.dist(t1['puntos'][0],t1['puntos'][-1])))
    bloques1=[bloques(a,b)for a,b in [(3.,6.),(6.,9.),(9.,12.),(12.,15.),(15.,18.),(18.,21.),(21.,24.),(24.,25.75)]]
    saltos=[escalon(a,a+3.)for a in range(5,24,3)]
    out=dict(limite_visual=enlace,sur_6_a_20=bloques(6.,20.),bloques=bloques1,escalon_aparente=saltos,volumen=objetos())
    guardar(D/'Lateral.json',out)
    for parte in bloques1:
        print(parte['x'],[(k,v['n'],v['intensidad']['mediana'],v['orto']['mediana'])for k,v in parte.items()if k!='x'and v])
    print([(p['n0'],p['n1'],p['desnivel'])for p in saltos],enlace,objetos())
