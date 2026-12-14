"""Encuentro de la entrada occidental con la calzada más baja de La Picota.
No se da por hecho que la clase 4 sea un murete. Se utiliza únicamente en
esta franja, donde también aparece en la vista occidental de consulta.
La cota de los dos pavimentos se obtiene de la clase 2 del vuelo de 2025.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from datos import *
from scipy.spatial import Delaunay
from scipy.optimize import least_squares
from relieve import evaluar,L
from envolvente import distancia3d
from shapely import LineString
x0,y0,x1,y1=252.5,-46.25,265.,-37.5
paso=1.25
aqui=casa/'SanBartolome'
def seleccion(muestras):
    q=leer_muestras(muestras)
    suelo=q[q['clase']==2]
    vivo=suelo[np.maximum(abs(suelo['E']),abs(suelo['N']))>(L-9)*1000]
    control=np.random.default_rng(140409).random(len(vivo))<.1
    m=(vivo['E']>(x0-4)*1000)&(vivo['E']<(x1+4)*1000)&(vivo['N']>(y0-4)*1000)&(vivo['N']<(y1+4)*1000)
    a=np.column_stack([vivo[k][m] for k in ('E','N','Z')])*.001
    u=q[(q['E']>255770)&(q['E']<263530)&(q['N']>-43000)&(q['N']<-40300)&np.isin(q['clase'],[3,4,6])]
    p=np.column_stack([u[k] for k in ('E','N','Z')])*.001
    return a,control[m],p
def estimar(p):
    # Se usan dos tramos unidos. La coronación primero es casi horizontal,
    # después baja con la rampa. Los extremos se conservan como estimados.
    x,y,z=p.T
    r=263.84-x
    m=(abs(y+42.825-.248*r)<.459)&(abs(z-85.30+.386*np.maximum(0,r-4.1))<.232)
    def ymedio(c,t):return c[0]+c[1]*t+c[2]*np.maximum(0,t-3.75)
    def tapa(c,t):return c[3]+c[4]*t+c[5]*np.maximum(0,t-c[6])
    baja=np.array([-42.77,.16,-.02,85.252,-.049,-.55,3.8])
    alta=np.array([-42.60,.23,.15,85.42,.012,-.22,4.41])
    prior=np.array([-42.70,.199,.083,85.35,-.021,-.328,4.09])
    def error(c):
        return np.r_[(ymedio(c,r[m])-y[m])/.171,(tapa(c,r[m])-z[m])/.075,(c-prior)/(alta-baja)*2.1]
    c=least_squares(error,prior,bounds=(baja,alta),loss='soft_l1').x
    distancias=[0, .712, 1.809, 3.75, c[6],5.232,6.574,7.785]
    linea=np.array([[263.84-s,ymedio(c,s),tapa(c,s)]for s in distancias])
    informe=dict(parapeto_m=linea.round(4).tolist(),espesor_estimado=.413,
        ajuste_en_soportes_y_m=stats(abs(ymedio(c,r[m])-y[m])),ajuste_en_soportes_z_m=stats(abs(tapa(c,r[m])-z[m])),
        apoyos_enu=p[m].round(3).tolist(),entorno=len(p),
        aviso='Selección manual de la franja visible, con ajuste robusto y apoyo limitado. Los retornos no identifican por sí mismos un muro ni son una validación independiente. Altura y anchura de la albardilla sin medición directa.')
    return c,linea,informe
def reconstruir(g,base,c):
    def desviacion(xy):
        x,y=xy[:,:2].T;r=263.84-x
        return y-c[0]-c[1]*r-c[2]*np.maximum(0,r-3.75)
    puntos=[]
    for x in np.arange(x0,x1+.01,paso):
        for y in np.arange(y0,y1+.01,paso):
            if x in (x0,x1) or y in (y0,y1):puntos.append((x,y))
    n=len(puntos)
    centro=[]
    for x in np.arange(253.125,264.5,.5):
        for y in np.arange(y0+.625,y1-.406,.5):centro.append([x,y])
    centro=np.array(centro)
    puntos+=centro[(abs(desviacion(centro))>.344)|(centro[:,0]<254.125)].tolist()
    for x in np.arange(254.125,264.75,.5):
        y=-desviacion(np.array([[x,0.]]))[0]
        a=.151 if x>255.8 else .209
        puntos.extend(((x,y-a),(x,y+a)))
    xy=np.array(puntos)
    error=desviacion(base)
    di=desviacion(xy)
    z0=evaluar(g,xy)
    z=z0.copy()
    for s in (-1,1):
        grupo=base[(s*error>.099)]
        i=np.flatnonzero((s*di>0)&(np.arange(len(di))>=n))
        d,j=cKDTree(grupo[:,:2]).query(xy[i],11)
        cercanos=grupo[j]
        dx=cercanos[:,:,:2]-xy[i,None,:]
        w=1/(.172+d*d)
        A=np.concatenate([np.ones((*dx.shape[:2],1)),dx],axis=-1)
        w0=w.copy()
        for u in range(3):
            T=A.transpose(0,2,1)*w[:,None]
            co=np.linalg.solve(T@A+np.diag([0,.237,.237]),T@cercanos[:,:,2:])
            e=(A@co)[:,:,0]-cercanos[:,:,2]
            w=w0/np.sqrt(1+(e/.065)**2)
        q=co[:,0,0]
        trans=np.clip((xy[i,0]-253.55)/2.1,0,1)*np.clip((264.59-xy[i,0])/.702,0,1)
        trans*=np.clip((2.58-abs(di[i]))/1.26,0,1)
        z[i]=z0[i]+trans*(q-z0[i])
    pts=np.c_[xy,z].round(5)
    red=Delaunay(pts[:,:2])
    tri=red.simplices
    assert len(tri)==2*len(pts)-2-n
    return pts,tri,red
def medir(directorio,a,c,prueba):
    g=np.load(directorio/'Cotas.npy')*.01
    u,t,red=reconstruir(g,a,c)
    x,y=prueba[:,:2].T
    q=prueba[(x>x0)&(x<x1)&(y>y0)&(y<y1)]
    f=red.find_simplex(q[:,:2])
    assert (f>=0).all()
    peso=(red.transform[f,:2]@(q[:,:2]-red.transform[f,2])[:,:,None])[:,:,0]
    dz=(np.c_[peso,1-peso.sum(axis=1)]*u[t[f],2]).sum(axis=1)-q[:,2]
    antes=evaluar(g,q[:,:2])-q[:,2]
    d=distancia3d(u[t],q)
    p=dict(anterior_m=stats(abs(antes)),con_dos_niveles_m=stats(abs(dz)),distancia_3d_m=stats(d),
      mayores_de_15cm=[int((abs(m)>.15).sum())for m in [antes,dz,d]])
    return p,dict(x0=x0,x1=x1,y0=y0,y1=y1,puntos=u.tolist(),tri=t.tolist())
def ejecutar(ruta,origen,final,out):
    out.mkdir(exist_ok=True,parents=True)
    a,k,p=seleccion(ruta)
    c,eje,inf=estimar(p)
    inf['control'],_=medir(origen,a[~k],c,a[k])
    inf['pendiente']='Albardilla, ancho de vuelo, desnivel a los pies, final del muro y encuentro con la fachada. Contraste con otra toma y levantamiento.'
    print(inf['control'],eje.round(3),flush=True)
    _,m=medir(final,a,c,a)
    escribir(out/'Parapeto.json',inf)
    (out/'Picota.json').write_text(json.dumps(m,separators=(',',':'))+'\n',encoding='utf-8')
    franja=LineString(eje[:,:2]).buffer(.2065,cap_style='flat',join_style='mitre')
    escribir(out/'Limites.json',[dict(puntos=np.round(np.array(franja.exterior.coords)[:-1],5).tolist(),alto=2.3,Zsuperior=float(round(eje[:,2].max(),4)))])
if __name__=='__main__':ejecutar(*map(Path,sys.argv[1:5]))
