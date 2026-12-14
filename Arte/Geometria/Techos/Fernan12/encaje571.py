"""Comprobación de los apoyos, vuelos y cambios de clasificación sin modificar las cotas."""
from lectura571 import *
from scipy.spatial import cKDTree
from PIL import Image
def muestra_3d(p,techo):
    # Interpolación baricéntrica sobre las caras conservadas en JSON.
    # Los puntos no cubiertos quedan sin número en la matriz de control.
    xyz=np.array(techo['puntos'])
    z=np.full(len(p),np.nan)
    for r in np.array(techo['tri']):
        tri=xyz[r]
        xy=tri[:,:2]
        f=(p[:,0]>=xy[:,0].min()-.00001)&(p[:,0]<=xy[:,0].max()+.00001)&(p[:,1]>=xy[:,1].min()-.00001)&(p[:,1]<=xy[:,1].max()+.00001)
        if not f.any():continue
        idx=np.flatnonzero(f)
        uv=(p[f]-xy[0])@np.linalg.inv(xy[1:]-xy[0])
        w=np.c_[1-uv.sum(1),uv]
        ok=(w.min(1)>=-.00001)
        z[idx[ok]]=w[ok]@tri[:,2]
    return z
def encuentro(archivo):
    m=leer(archivo)
    techo=m['techo'];ancho=testero.ancho
    alto_viga=94.565
    esp=m['grosor_corona_m']
    u=np.linspace(-.16,ancho+.16,595)
    v=np.linspace(-.015,.422,90)
    U,D=np.meshgrid(u,v,indexing='ij')
    xy=np.array(testero.a)+U[...,None]*testero.t+D[...,None]*testero.n
    z=muestra_3d(xy.reshape(-1,2),techo).reshape(U.shape)
    toca=(z-esp<alto_viga)&(z>=alto_viga)
    ocupada=toca.any(axis=1)
    n=np.isfinite(z)
    margen=z-alto_viga
    ret=dict(viga_global=dict(muestras=len(u)*len(v),ancho_en_perfil_m=float(ancho+.32),
                 z_contacto_deseada_m=alto_viga,exteriores_sin_cubierta=int((~n[:,-1]).sum()),
                 muestras_sin_cubierta=int((~n).sum()),columnas_sin_apoyo=int((~ocupada).sum()),
                 viga_sobre_techo=int((n&(margen<0)).sum()),reserva_vertical_borde_m=q(margen[n[:,-1],-1]),
                 profundidad_apoyo_m=q(np.sum(toca,axis=1)*(v[-1]-v[0])/len(v))))
    # Nueve ménsulas de la hipótesis de testero. Se comprueba el contacto nominal con la viga.
    vol=[]
    for k in range(9):
        s=.08+(ancho-.16)*k/8
        f=np.abs(u-s)<.057
        ok=toca[f,:]
        prof=np.sum(ok,axis=1)*(v[-1]-v[0])/len(v)
        vol.append({'orden':k+1,'centro_u':round(float(s),5),'apoyo_vertical_en_viga_m':.012,
                    'profundidad_min_m':round(float(prof.min()),5),'columnas_sin_contacto':int((~ok.any(axis=1)).sum())})
    ret['cabios']=vol
    return ret
def descartar(x):
    altura=x[:,2]
    return (altura>elev_inf)&(altura<elev_sup)
def distancia(pts,region):
    return sh.distance(sh.points(pts[:,:2]),region.boundary)
def ecos_bajos(actual,comparada):
    altos,bajos,total=seleccionar(actual)
    otros,_,_=seleccionar(comparada)
    b=distancia(bajos,pol)
    vec=cKDTree(altos[:,:2])
    otro=cKDTree(otros[:,:2])
    ds,js=vec.query(bajos[:,:2]);dt,jt=otro.query(bajos[:,:2])
    salida=[]
    for limite in (.25,.5,.9,1.2):
        salida.append(dict(radio_m=limite,alto_en_misma_campana=int((ds<limite).sum()),alto_en_otra=int((dt<limite).sum())))
    return dict(n=int(len(bajos)),cotas_m=q(bajos[:,2]),distancia_al_borde_m=q(b),
                vecino_alto_misma_dist_m=q(ds),vecino_alto_otra_dist_m=q(dt),distancia_a_punto_alto=salida,
                desnivel_misma_m=q(altos[js,2]-bajos[:,2]),desnivel_otra_m=q(otros[jt,2]-bajos[:,2]),
                clases=dict(C2=int((bajos[:,3]==2).sum()),C6=int((bajos[:,3]==6).sum())))
def suelo():
    # Zona exterior a las edificaciones vecinas, sin atribuir el resto de la nube a calle o jardín.
    edificios=[Polygon(p[0],p[1:])for _,p in cat if abs(p[0][0][0]+33)<55 and abs(p[0][0][1]-81)<55]
    exclusion=unary_union([sh.make_valid(a) for a in edificios]).buffer(.40)
    n=n18[np.isin(n18[:,3],[2,11])&~sh.contains_xy(exclusion,n18[:,0],n18[:,1])]
    q0=n25[(n25[:,3]==2)&~sh.contains_xy(exclusion,n25[:,0],n25[:,1])]
    if min(len(n),len(q0))<8:return {}
    vec25=cKDTree(q0[:,:2])
    d,ix=vec25.query(n[:,:2])
    _,rev=cKDTree(n[:,:2]).query(q0[:,:2])
    ids=np.flatnonzero((d<.30)&(rev[ix]==np.arange(len(n))))
    datos={'2018-08-15':[],'2018-09-13':[]}
    for j in ids:
        nb=vec25.query_ball_point(n[j,:2],1.18)
        if len(nb)<8:continue
        v=q0[nb];m=np.c_[np.ones(len(v)),v[:,:2]-n[j,:2]]
        r=np.linalg.lstsq(m,v[:,2],rcond=None)[0]
        err=np.abs(m@r-v[:,2])
        if np.linalg.norm(r[1:])>.52 or np.median(err)>.052 or np.quantile(err,.9)>.119:continue
        k='2018-09-13' if n[j,4]>220e6 else '2018-08-15'
        datos[k].append(float(r[0]-n[j,2]))
    return {k:dict(n=len(v),z_2025_menos_2018_q_m=q(v)) for k,v in datos.items()}
def ortofoto(path):
    # Se leen estadísticas de la cubierta, sin crear imágenes ni calcos.
    jgw=path.with_suffix('.jgw')
    if not jgw.is_file():return {'disponible':False}
    a,d,b,e,c,f=np.loadtxt(jgw);im=np.asarray(Image.open(path))
    if im.ndim!=3:return {'disponible':False}
    i=np.array([[a,b],[d,e]])
    px=np.array([437250,4572050])+V-[c,f]
    pix=px@np.linalg.inv(i).T
    x0,y0=np.floor(pix.min(0)-2).astype(int)
    x1,y1=np.ceil(pix.max(0)+3).astype(int)
    xx,yy=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1))
    if xx.min()<0 or yy.min()<0 or xx.max()>=im.shape[1] or yy.max()>=im.shape[0]:return {'disponible':False}
    coords=(np.c_[xx.ravel(),yy.ravel()]@i.T+[c-437250,f-4572050])
    colores=im[yy.ravel(),xx.ravel(),:3].astype(float)
    datos=[]
    for distancia in [1.15,1.75]:
        m=sh.contains_xy(pol.buffer(-distancia),coords[:,0],coords[:,1])
        rgb=colores[m];luz=rgb@[.2126,.7152,.0722]
        datos.append(dict(banda_interna_m=distancia,cuenta=len(rgb),orden_mediana_8b=np.median(rgb,axis=0).round(1).tolist(),
                          porcentaje_R_mayor_B=round(float(100*(rgb[:,0]>rgb[:,2]).mean()),2),
                          perc_05_50_95_luz_aparente=np.quantile(luz,[.05,.5,.95]).round(1).tolist()))
    return dict(disponible=True,sha256=hash_fichero(path),muestra=datos)
def cierre():
    med={}
    for variante in ['A','B']:
        s=here/('Malla571_'+variante+'.json')
        med[variante]=encuentro(s)
    med['muestras_2018_bajas']=ecos_bajos(n18,n25)
    med['muestras_2025_bajas']=ecos_bajos(n25,n18)
    med['control_suelo_z']=suelo()
    med['orto_2023']=ortofoto(g.parent/'Referencias/IGN/PNOA_2023_07_25cm.jpg')
    med['orto_2025']=ortofoto(g.parent/'Subida/PNOA_expedita_2025.jpg')
    med['criterio']='Sin cambiar cotas ni interpretar la banda inferior. El ajuste del suelo compara vecinos mutuos a menos de 30 cm con una recta local en dos dimensiones dentro de 1,18 m, ocho retornos o más, pendiente máxima 52 % y residuos mediano/P90 de 5,2/11,9 cm. El control del alero se hace frente a las dimensiones del testero en estudio de Fernán González 12.'
    med['advertencia']='Las medianas RGB dependen de iluminación, distorsión por relieve y compresión de ortofotos. No son la reflectancia física ni prueba de la composición material. El test se limita al área central para reducir la contaminación por sombras y bordes.'
    guardar('Encuentro571.json',med)
    for k,v in med.items():print(k,v if k not in ('A','B')else v['viga_global'])
if __name__=='__main__':cierre()

