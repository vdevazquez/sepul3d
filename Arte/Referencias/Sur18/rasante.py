"""Ventana de ensayo del umbral de España 18. Conserva los bordes de cada triángulo de la rejilla.
La abertura a la plaza, sus pilares y la rasante bajo la calle quedan fuera de la zona de ajuste.
"""
from medir import *
from base import recorte
from scipy.spatial import Delaunay
from collections import Counter
import shapely as sh
import argparse
e=leer(D/'Escaparate.json')
u0=e['centro_u_m'];w=e['ancho_m'];h=e['alto_m'];z0=e['z_local_m'];d0=e['frente_v_m']
a,b=u0-w*.5,u0+w*.5
sensor=np.array(e['camara_medida'])
# Límite entre las lajas y el remate inferior claro. Las alturas dependen de la escala del ensayo.
marcas=np.array([[40,623],[100,631],[150,634],[225,639],[320,646],[400,652],[480,658],[555,665]])
apoyos=resolver(marcas,sensor)*h+[u0,d0,z0]
coef=np.polyfit(apoyos[:,0]-u0,apoyos[:,2],1)
def pie(u):return np.polyval(coef,np.clip(u,a,b)-u0)
def lajas():
    # Cuerdas visibles de seis piedras. Se comparan sobre un plano que sigue la recta del umbral.
    medidas=np.array([[[119,649],[181,654]],[[185,663],[246,671]],
        [[282,670],[347,675]],[[374,678],[481,688]],[[75,680],[115,669]],[[118,681],[159,684]]])
    muestra=np.vstack([medidas.reshape(-1,2),[[0,710],[599,710]]])
    inter=resolver(muestra,sensor)*h+[u0,d0,z0]
    o=np.array([u0,d0,z0])+sensor[:3]*h
    rayo=inter-o
    t=(pie(o[0])-o[2])/(rayo[:,2]-coef[0]*rayo[:,0])
    q=o+rayo*t[:,None]
    md=q[:-2].reshape(-1,2,3)
    return dict(pares_px=medidas.tolist(),pares_uvz_m=res(md),longitudes_m=res(np.linalg.norm(md[:,1]-md[:,0],axis=1)),
        alcance_borde_inferior_desde_marco_m=res(q[-2:,1]-d0),
        limite='Cuerdas aparentes dentro de piedras irregulares. Pendiente transversal, remate y superficie efectiva por verificar. No se asigna esta lectura al firme de la calzada.')
def suave(t):
    k=np.clip(t,0.,1.)
    return k*k*(3-2*k)
def zprev(u,v):
    return suelo(*xy(np.stack(np.broadcast_arrays(u,v),axis=-1)).T)
def propuesta(u,v):
    plano=pie(u)
    retorno=zprev(u,1.16)
    meta=plano+(retorno-plano)*np.clip((v-d0)/(1.16-d0),0.,1.)
    antes=zprev(u,v)
    k=suave((u-4.19)/(a-4.19))*suave((9.37-u)/(9.37-b))
    k*=suave((v+.7)/.685)*suave((1.24-v)/.18)
    return antes+np.maximum(0.,meta-antes)*k
def celdas():
    roi=sh.Polygon(xy([[4.19,-.7],[9.37,-.7],[9.37,1.24],[4.19,1.24]]))
    x0,y0,x1,y1=roi.bounds
    out=[]
    for i in range(int((152.5-y1)*2),int((152.5-y0)*2)+1):
        for j in range(int((152.5+x0)*2),int((152.5+x1)*2)+1):
            x,y=j*.5-152.5,152.5-i*.5
            if roi.intersects(sh.box(x,y-.5,x+.5,y)):out.append([i,j])
    return out
def orden(f):return [int(i)for i in f]
def borde_tri(faces):
    C=Counter(tuple(sorted((a,b)))for i,j,k in faces for a,b in [(i,j),(j,k),(k,i)])
    assert set(C.values())<={1,2}
    return {e for e,v in C.items()if v==1}
def malla(n=4):
    # Subdivisiones binarias. Mayor detalle solo junto al contacto con la carpintería.
    assert n in (2,4)
    zonas=celdas()
    vs=[];indices={};base=[]
    def vert(x,y):
        if (x,y)not in indices:
            indices[(x,y)]=len(vs)
            vs.append([x,y])
        return indices[(x,y)]
    for i,j in zonas:
        x,y=j*.5-152.5,152.5-i*.5
        p,q,r1,s=vert(x,y),vert(x,y-.5),vert(x+.5,y),vert(x+.5,y-.5)
        base.extend([[p,q,r1],[q,s,r1]])
    anterior=borde_tri(base)
    refinada=[]
    for rama in base:
        sub=list(rama)
        for t in range(n+1):
            for l in range(n-t+1):
                m=n-l-t
                if max(l,m,t)==n:continue
                activo=[v for v,j in zip(rama,[l,m,t])if j>0]
                if tuple(sorted(activo))in anterior:continue
                xy0=(np.array([l,m,t])@np.array([vs[j]for j in rama]))/n
                u,v=uv(xy0)
                if n==4 and not ((xy0*4)%1==0).all() and (abs(v-d0)>.18 or u<a-.20 or u>b+.20):continue
                if u<3.96 or u>9.58 or v<-.79 or v>1.36:continue
                sub.append(vert(*xy0))
        mesh=Delaunay(np.asarray(vs)[sub])
        refinada.extend(np.array(sub)[mesh.simplices])
    g=np.array(vs);z=propuesta(*uv(g).T);h0=suelo(*g.T)
    z=np.round(z,6).astype(np.float32).astype(float)
    borde=borde_tri(refinada)
    assert borde==anterior
    contorno=sorted(set(v for f in borde for v in f))
    assert np.max(abs(z[contorno]-h0[contorno]))<.000005
    # Se conserva el soporte original en el perímetro. Las juntas de la rejilla son comunes.
    valores=np.c_[g,z]
    tri=np.asarray(refinada)
    e=valores[tri[:,1:]]-valores[tri[:,:1]]
    ns=np.cross(e[:,0],e[:,1])
    assert ns[:,2].min()>1e-8
    assert abs(np.sum(ns[:,2])*.5-len(zonas)*.25)<1e-8
    return dict(celdas=zonas,vertices=valores.round(8).tolist(),triangulos=np.c_[tri,np.zeros(len(tri),int)].tolist())
class Lector:
    def __init__(self,lote):
        self.v=np.array(lote['vertices']).astype(np.float32).astype(float)
        self.t=np.array(lote['triangulos'])[:,:3]
        self.bins={}
        for i,k in enumerate(self.t):
            x,y=self.v[k,:2].mean(axis=0)
            self.bins.setdefault((int((152.5-y)*2),int((152.5+x)*2)),[]).append(i)
    def __call__(self,p):
        p=np.reshape(np.asarray(p),(-1,2))
        z=suelo(*p.T);r=np.column_stack(((152.5-p[:,1])*2,(152.5+p[:,0])*2)).astype(int)
        for (i,j),f in self.bins.items():
            mask=(r[:,0]==i)&(r[:,1]==j)
            if not np.any(mask):continue
            u=self.v[self.t[f]]
            origen=u[:,0]
            dif=u[:,1:]-origen[:,None,:]
            v=np.einsum('fij,nfi->nfj',np.linalg.inv(dif[:,:,:2]),p[mask,None,:]-origen[None,:,:2])
            dentro=(v.min(axis=2)>-1.e-7)&(v.sum(axis=2)<1.0000001)
            assert dentro.any(axis=1).all()
            cnt=np.arange(len(v));id=dentro.argmax(axis=1)
            z[mask]=origen[id,2]+np.sum(dif[id,:,2]*v[cnt,id],axis=1)
        return z
def control(m,datos):
    ev=Lector(m)
    original=np.c_[ev.v[:,:2],suelo(*ev.v[:,:2].T)]
    tri=ev.t
    delta=ev.v[:,2]-original[:,2]
    mov=abs(delta)>.00001
    u,v=uv(ev.v[mov]).T
    t=ev.v[tri]
    def gradientes(g):
        vec=g[tri[:,1:]]-g[tri[:,:1]]
        norm=np.cross(vec[:,0],vec[:,1])
        return np.linalg.norm(norm[:,:2],axis=1)/norm[:,2]
    h,k=uv(t[:,:,:2].mean(axis=1)).T
    visible=(k>d0)&(k<1.24)&(h>a)&(h<b)
    transito=(k>.22)&(k<1.24)&(h>a)&(h<b)
    galeria=(k>.22)&(k<1.24)&(h>4.1)&(h<9.5)
    ga,gb=gradientes(original),gradientes(ev.v)
    huella=ev.v[tri]
    du,dv=uv(ev.v).T
    paso=(du>a)&(du<b)&(dv>.22)&(dv<1.24)
    area=.5*np.abs(np.cross((huella[:,1]-huella[:,0]),huella[:,2]-huella[:,0])[:,2])
    niveles=[]
    for nombre,muestra in [('foto',apoyos),('linea',np.c_[np.linspace(a,b,151),np.full(151,d0),pie(np.linspace(a,b,151))])]:
        z=muestra[:,2]
        puntos=xy(muestra)
        niveles.append(dict(nombre=nombre,antes_m=resumen(z-suelo(*puntos.T)),ensayo_m=resumen(z-ev(puntos))))
    c2=datos[datos[:,3]==2]
    uc,vc=uv(c2).T
    dentro=(uc>=a)&(uc<=b)&(vc>=0.)
    cercanos=(uc>4.15)&(uc<9.5)&(vc>0)&(vc<3.6)
    deltaC2=ev(c2[:,:2])-suelo(*c2[:,:2].T)
    deltaP=[np.max(abs(ev(xy(p))-suelo(*xy(p).T)))for p in pilares]
    assert np.all(abs(deltaC2)<.00001)
    assert min(delta)>-.00001
    assert max(deltaP)<.00001
    return dict(
        descripcion='Ventana de interpolación sobre la malla de 50 cm. Misma diagonal por triángulo. Sin cambiar la rasante de las muestras de suelo ni el pie de los apoyos. Cota absoluta del remate sujeta a campo.',
        huella_malla_base=sha(P/'Arte/Nube/suelo2025.json'),huella_apertura=sha(D/'Escaparate.json'),
        celdas=len(m['celdas']),vertices=len(ev.v),triangulos=len(ev.t),area_planta_m2=r(area.sum()),
        marcas_lajas_px=marcas.tolist(),apoyos_uvz_m=res(apoyos),pendiente_por_ciento=r(coef[0]*100),lajas=lajas(),
        z_centro_ajustada_m=r(coef[1]),relacion_al_umbral_m=res([z0-pie(a),z0-pie(b)]),
        error_recta_m=resumen(abs(pie(apoyos[:,0])-apoyos[:,2])),
        seccion=niveles,primer_clase2_desde_frente_m=r(vc[dentro].min()),n_cercanos=int(cercanos.sum()),
        espesor_libre_de_clase2_m=r(vc[cercanos].min()),variacion_clase2_max_mm=r(np.max(abs(deltaC2))*1000),
        variacion_pilares_max_mm=res(np.array(deltaP)*1000),cambio_cota_m=resumen(delta[mov]),
        cambio_cota_en_paso_m=resumen(delta[paso]),
        limites_cambio_uv_m=res([[u.min(),u.max()],[v.min(),v.max()]]),
        area_intervenida_planta_m2=r(area[mov[tri].any(axis=1)].sum()),
        pendientes={nombre:dict(antes=resumen(ga[region]*100),ensayo=resumen(gb[region]*100))
            for nombre,region in [('visible',visible),('pie',transito),('galeria',galeria)]})
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--salida',type=Path,default=D)
    opt=args.parse_args()
    puntos=recorte((77,87,-50.5,-43.0))
    m=malla()
    out=control(m,puntos)
    guardar(opt.salida/'Pie0762.json',m)
    guardar(opt.salida/'Cotas.json',out)
    print(out['seccion'],out['cambio_cota_m'],out['pendientes']['pie'])
