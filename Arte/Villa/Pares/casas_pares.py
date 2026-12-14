"""Cubiertas y paños de Alfonso VI 2, 4 y 6. Vista de trabajo, medidas en metros.
La parte 580 comparte plano y cornisa con la 581. La base INSPIRE,
incluidas las tres aristas cortas, se conserva en cubierta y en el mapa.
"""
from alfonso import *
from cuerpos import cubierta,pared,triangulos,LineString,original
from superficie import separacion,validation
from envolvente import distancia3d
from sectores import anterior
from scipy.optimize import least_squares
from shapely import Point
import itertools
def modelos():
    A2=anillos(579)
    A4=np.vstack([anillos(581)[[5,4,3,2,1]],anillos(580)[[2,1,0]],anillos(581)[[6]]])
    A6=anillos(787)
    return {
     'Dos':([579],A2[[2,1,0,3]],[[-.264,-.027,89.07]],69.95),
     'Cuatro':([580,581],A4,[[.036,-.301,67.62]],69.88),
     'Seis':([787],A6[[4,3,2,1,0,5]],[[.032,-.55,57.83],[-.0147,.51,92.85]],68.82)}
def base_tejado(lote,datos):
    ids,contorno,semilla,zmin=lote
    pol=Polygon(xy(contorno))
    assert pol.exterior.is_ccw and abs(pol.area-sum(huella(i).area for i in ids))<.000003
    def ec(x):
        return x[contains_xy(pol.buffer(-.215,join_style='mitre'),*xy(x).T)&(x[:,3]==6),:3]
    ecos,historicos=map(ec,datos)
    t,k,res=separacion(min(ids),ecos)
    centro=uv(pol.centroid.coords)[0]
    def local(q):return np.c_[q[:,:2]-centro,np.ones(len(q))]
    ini=np.array(semilla);ini[:,2]+=ini[:,:2]@centro
    def z(g,q):return (local(q)@g.reshape(-1,3).T).min(axis=1)
    ajuste=least_squares(lambda g:z(g,ecos[t])-ecos[t,2],ini.ravel(),loss='cauchy',f_scale=.046)
    assert ajuste.success
    g=ajuste.x.reshape(-1,3).copy()
    def f(q):return z(ajuste.x,uv(q))
    lineas=[]
    for j,k0 in itertools.combinations(range(len(g)),2):
        n=g[j]-g[k0]
        u=centro-n[:2]*n[2]/(n[:2]@n[:2])
        r=np.array([-n[1],n[0]])/np.linalg.norm(n[:2])
        lineas.append(LineString(xy([u+50*r,u-50*r])))
    mall=cubierta(pol,f,lineas)
    perfil=contorno.copy()
    # La carpintería cabe en el retranqueo bajo cubierta. El portón nuevo
    # ensaya el plano que admite la lectura de la fotografía. Sin alterar
    # las posiciones de cubierta ni del chaflán en el plano catastral.
    if ids==[787]:
        def sobre(a,b,coord,v):
            x,y=contorno[[a,b]]
            return x+(y-x)*(v-x[coord])/(y[coord]-x[coord])
        perfil[0]=sobre(0,1,0,13.77)
        perfil[5]=sobre(5,4,1,-30.56)
    planta=Polygon(xy(perfil))
    assert planta.difference(pol).area<1e-8
    rebaje=cubierta(planta,f,lineas)
    elem=triangulos(mall,zmin)
    def controlar(q):
        pts=enu(q)
        d=validation(np.array(mall['puntos']),np.array(mall['tri']),pts)
        assert np.max(abs(abs(f(pts)-pts[:,2])-d))<.00003
        a=distancia3d(elem,pts)
        control={}
        for i in ids:
            w=pts[contains_xy(huella(i),*pts[:,:2].T)]
            if not len(w):continue
            if i==579:control[i]=original(w,[i])['capa_villa']
            else:control[i]=stats(anterior(i,w))
        return dict(vertical=stats(d),distancia=stats(a),mayor_punto_enu=pts[d.argmax()].round(4).tolist(),vertical_anterior_por_parte=control)
    g[:,2]-=g[:,:2]@centro
    return dict(partes=ids,area=round(pol.area,5),area_cuerpo=round(planta.area,5),
      poligono_uv=contorno.round(7).tolist(),perfil_uv=perfil.round(7).tolist(),
      base=zmin,planos=g.round(10).tolist(),malla=mall,superior=rebaje,
      n_ajuste=len(t),ajuste=controlar(ecos[t]),calibracion=controlar(ecos[k]),
      reserva=controlar(ecos[res]),contraste2018=controlar(historicos))
# Índices de arista sobre el contorno antihorario en E,N.
frente={
 'Dos':dict(fachada=[0,1],garaje=[1,2],trasera=[2,3],medianera=[3,0]),
 'Cuatro':dict(fachada=[0,1,2,3],derecha=[3,4,5],patio=[5,6],izquierda=[6,7,8,0]),
 'Seis':dict(rejas=[0,1,2],alto=[2,3],fondo=[3,4],bajo=[4,5],chaflan=[5,0])}
# Plano de fachada, tipo, eje leído, centro, cota, anchura, altura, fondo.
# Se conservan las dimensiones que se pueden justificar por sus proporciones.
ventanas={
 'Dos':[
   ('fachada','arcada',0,48.665,73.04,1.016,1.23,.19),
   ('fachada','arcada',0,50.052,73.104,1.002,1.218,.19),
   ('garaje','madera',1,-31.214,72.746,2.733,2.685,.231)],
 'Cuatro':[
   ('fachada','portal',0,38.388,73.20,1.04,2.181,.218),
   ('fachada','persiana',0,41.527,74.113,.764,1.286,.177),
   ('fachada','persiana',0,43.174,74.101,.888,1.311,.187)],
 'Seis':[
   ('bajo','respiradero',1,-32.783,72.55,.472,.728,.204),
   ('bajo','respiradero',1,-32.664,74.44,.41,.682,.204),
   ('chaflan','porton',0,12.493,70.564,2.835,2.717,.248),
   ('rejas','reja',0,16.978,71.473,1.823,1.626,.15),
   ('rejas','reja',0,19.65,71.464,1.726,1.567,.15),
   ('rejas','reja',0,21.98,71.458,1.747,1.505,.15)]}
def completar(lote,cuerpo):
    q=np.array(cuerpo['perfil_uv'])
    tramos={}
    for n,ids in frente[lote].items():
        pts=xy(q[ids])
        tramos[n]=(pts.round(5).tolist(),[])
    for n,t,ax,u,z,d,h,g in ventanas[lote]:
        a=tramos[n]
        r=uv(a[0])
        if r[-1,ax]<r[0,ax]:r=r[::-1]
        assert r[0,ax]<u<r[-1,ax]
        p=np.array([u,np.interp(u,r[:,ax],r[:,1-ax])])
        s=LineString(a[0]).project(Point(xy(p[::-1] if ax else p)))
        a[1].append([t,round(s,6),z,d,h,g])
    return dict(frentes=tramos,cuerpo=pared(cuerpo['superior'],cuerpo['base'],tramos))
def chimeneas(p):
    lista=[]
    for x,y,z in [(45.04,-28.64,79.18),(41.1,-35.,81.1)]:
        m=p[(abs(p[:,0]-x)<.61)&(abs(p[:,1]-y)<.65)&(abs(p[:,2]-z)<.24),:3]
        assert len(m)>=3
        lista.append(dict(uvz=np.median(m,axis=0).round(3).tolist(),muestras=m.round(4).tolist()))
    return lista
def construir(r):
    datos=fuentes(r)
    bloques={}
    for nombre,grupo in modelos().items():
        b=base_tejado(grupo,datos)
        b.update(completar(nombre,b))
        bloques[nombre]=b
        print(nombre,b['cuerpo']['vanos'],b['reserva']['vertical'],b['contraste2018']['vertical'],b['area'],b['area_cuerpo'])
    meta=dict(origen=[437250,4572050,900],marco={'origen':A.tolist(),'u':U.tolist(),'v':V.tolist()},
        cuerpos=bloques,camaras=leer(fuera/'Camaras.json')['camaras'],chimeneas=chimeneas(datos[0]))
    escribir(fuera/'Casas.json',meta)
if __name__=='__main__':construir(Path(sys.argv[1]))
