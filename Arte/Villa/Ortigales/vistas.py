"""Restitución indicativa de dos vistas públicas del exterior.
Referencias DGC de consulta, sin reproducción de fotos ni descarga al visitar.
Las incertidumbres en píxeles sirven solo como pesos de ajuste. Las posiciones
de huecos no alcanzan la condición de un levantamiento de calle.
"""
from medidas import *
from scipy.optimize import least_squares
def camara(x,mundo):
    p=x[:3];r,h,g=x[3:6];f=x[6]
    u=np.array([-np.sin(r),-np.cos(r),0])
    v=np.array([np.sin(h)*np.cos(r),-np.sin(h)*np.sin(r),np.cos(h)])
    n=np.array([-np.cos(h)*np.cos(r),np.cos(h)*np.sin(r),np.sin(h)])
    rot=np.array([u*np.cos(g)+v*np.sin(g),v*np.cos(g)-u*np.sin(g),n])
    pt=(np.array(mundo)-p)@rot.T
    z=pt[:,:2]/pt[:,2:3]
    if len(x)>7:z*=1+x[7]*np.sum(z**2,axis=1)[:,None]
    return np.array([400,225])+z*[f,-f]
def rayo(x,ix,iy):
    p=x[:3];r,h,g=x[3:6];f=x[6]
    u=np.array([-np.sin(r),-np.cos(r),0])
    v=np.array([np.sin(h)*np.cos(r),-np.sin(h)*np.sin(r),np.cos(h)])
    n=np.array([-np.cos(h)*np.cos(r),np.cos(h)*np.sin(r),np.sin(h)])
    rot=np.array([u*np.cos(g)+v*np.sin(g),v*np.cos(g)-u*np.sin(g),n])
    pt=(np.array([ix,iy])-[400,225])/[f,-f]
    d=pt.copy()
    for _ in range(10):d=pt/(1+x[7]*np.dot(d,d))
    return np.r_[d,1.]@rot
def proyectar(x,p,a,b):
    # Intersección con el plano de paramento, a y b son los extremos 2D
    o=x[:3];v=rayo(x,*p);a=np.array(a);ab=np.array(b)-a
    t=np.linalg.solve(np.array([v[:2],-ab]).T,a-o[:2])
    return np.r_[t[1],o+v*t[0]]
def ajustar(guia,aprox,tes,inc):
    img=np.stack([q[0]for q in guia])
    ob=np.stack([q[1]for q in guia])
    std=np.array([q[2]for q in guia])
    def dif(x):return np.r_[((camara(x,ob)-img)/std).ravel(),(x-tes)/inc]
    r=least_squares(dif,aprox,loss='soft_l1',f_scale=1.35)
    dp=camara(r.x,ob)-img
    return r.x,dp
# x,y (px) sobre imagen de 800x450. Origen superior izquierdo.
# Se omite la cabeza de la chimenea cortada en el extremo de la foto.
g1=[
 ([429,63],[50.84,-6.85,80.36],[6,5]),
 ([560,114],[39.48,-6.72,79.98],[7,4]),
 ([22,6],[62.53,-4.93,79.75],[8,7]),
 ([201,87],[62.55,-10.51,77.72],[6,6]),
 ([526,145],[50.79,-10.57,77.72],[5,4]),
 ([638,170],[38.94,-10.60,77.19],[6,5]),
 ([343,296],[59.29,-10.42,74.05],[6,5]),
 ([465,276],[54.34,-10.46,74.06],[6,6]),
 ([668,221],[35.46,-11.03,74.73],[4,4]),
 ([725,217],[17.78,-11.05,74.85],[5,5]),
 ([650,166],[23.69,-7.3,77.74],[4,4]),
 ([690,180],[11.68,-7.07,77.42],[5,6])]
a1=[67.8,-18.48,76.04,.65,-.064,.006,600.,.01]

g2=[
 ([441,33],[81.66,4.88,78.83],[6,4]),
 ([575,65],[86.88,.55,77.1],[6,5]),
 ([570,312],[86.85,.58,70.82],[8,8]),
 ([444,310],[86.52,3.80,70.85],[34,6]),
 ([659,77],[62.42,-4.92,79.75],[5,4]),
 ([689,66],[62.06,-6.69,80.34],[6,5]),
 ([752,111],[62.51,-10.52,77.72],[6,4]),
 ([600,115],[66.62,-1.78,77.08],[8,11])]
a2=[100.,1.15,73.94,.11,-.03,.0,628.,.01]
j1=g1+[([30,63],[62.30,-4.995,78.7],[3.,3.])]
j2=g2+[([658,95],[62.3,-4.995,78.7],[2.5,2.5]),
     ([579,298],[86.88,.58,71.17],[8,6])]

k,dp=ajustar(j1,a1,a1,[2.8,1.8,.33,.13,.06,.015,95.,.09])
k2,dp2=ajustar(j2,a2,a2,[3.,2.8,.5,.18,.12,.02,118.,.12])
def cruce(x,y,p,q):
 v=rayo(x,*p);w=rayo(y,*q)
 a,b=np.linalg.lstsq(np.c_[v,-w],y[:3]-x[:3],rcond=None)[0]
 A1=x[:3]+v*a;A2=y[:3]+w*b
 return (A1+A2)*.5,np.linalg.norm(A1-A2)

fuentes={
    'Alfonso':('DGC Edificios 40227, enlace de Plaza de Ortigales 4 y Alfonso VI 5 a 23','1fa7f6a43bb20716bc1424830195d6c8d663a004768eed265850d1d0fd16563f'),
    'Vado':('DGC Edificios 40227, enlace de Alfonso VI 3. Vista desde el entorno del Vado','d69d6b60aba94dc6032897201a58684de6e38df454d6ccaf65ff8752bc81a3ae')}
def resolver(x,n,t,dp):
    # Expresar los vectores unitarios otra vez en ENU.
    p=x[:3];r,h,g=x[3:6];f=x[6]
    u=np.array([-np.sin(r),-np.cos(r),0])
    v=np.array([np.sin(h)*np.cos(r),-np.sin(h)*np.sin(r),np.cos(h)])
    def eje(q):return [*(q[:2]@M),q[2]]
    derecha=eje(u*np.cos(g)+v*np.sin(g))
    arriba=eje(v*np.cos(g)-u*np.sin(g))
    frente=eje(np.array([-np.cos(h)*np.cos(r),np.cos(h)*np.sin(r),np.sin(h)]))
    assert np.dot(np.cross(derecha,frente),arriba)>.9999999
    errores=np.linalg.norm(dp,axis=1)
    return dict(consulta=fuentes[n][0],consultado='14/12/2026',fecha_de_toma='sin determinar',sha256_referencia=fuentes[n][1],
        lienzo_px=[800,450],ojo=enu(p).tolist(),focal_px=f,radial_k1=x[7],derecha=derecha,arriba=arriba,frente=frente,ajuste_local=x.tolist(),
        rms_radial_px=float(np.sqrt(np.mean(errores**2))),error_radial_px=stats(errores),
        guias_px_uvz_peso=t,desajuste_px=dp.round(3).tolist(),
        correccion='El ajuste usa distorsión radial. Las cámaras de juego y Blender son rectilíneas.')
def comprobar():
    # Ventana inferior del testero. No se usa entre las guías.
    a,b=cruce(k,k2,[32,336],[650,187])
    t=marco(837,1)
    from shapely import Point,LineString
    c=Point(a[:2]).distance(LineString(t))
    # Únicamente para comprobar identidad, el hueco queda tapado en parte por el antepecho y la pasarela.
    doble=dict(lecturas_px=[[32,336],[650,187]],xyz_local=enu(a).round(5).tolist(),uvz=a.round(5).tolist(),
        distancia_entre_rayos_m=round(b,5),distancia_al_plano_del_testero_m=round(c,5))
    return dict(estado='Ajuste fotográfico provisional. El hueco bajo la saetera se reserva para comparar ambas vistas.',
        camaras={'Alfonso':resolver(k,'Alfonso',j1,dp),'Vado':resolver(k2,'Vado',j2,dp2)},ventana_no_usada=doble)
if __name__=='__main__':
    d=comprobar()
    escribir(aqui/'Camaras.json',d)
    for n,x in d['camaras'].items():print(n,x['rms_radial_px'],x['error_radial_px'])
    print(d['ventana_no_usada'])
