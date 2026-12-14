"""Ajuste de las cubiertas del giro y del frente sur de Fernán 5, en metros.
Uso: python -B cubiertas.py ARCHIVO.npy [--guardar]. ARCHIVO procede de extraer.py.
Los índices se corresponden con Volumenes_Catastro de la base recibida.
"""
from pathlib import Path
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon
from scipy.spatial import cKDTree,Delaunay
from scipy.optimize import least_squares
from scipy.interpolate import LinearNDInterpolator
import argparse,sys,json,hashlib
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
import medir as M
from extraer import SHA
G=R.parents[1]/'Geometria'
GEOM=R.parents[2]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
partes=(506,507,527,528,529)
def write(path,d):
    Path(path).write_text(json.dumps(d,ensure_ascii=False,indent=1,default=lambda a:a.tolist(),allow_nan=False)+'\n')
def marco(i,j):
    P=M.huella(i)
    A=P[(j+1)%len(P)];B=P[j];d=B-A;L=np.linalg.norm(d)
    t=d/L;n=np.array([t[1],-t[0]])
    return A,t,n,L
def se(i,j,q):
    A,t,n,L=marco(i,j)
    return (q-A)@t,(q-A)@n
def dom(i):
    Q=M.huella(i)
    if i==506:return Q[:11]
    return Q
def datos(v,i):
    q=v[:,:2];x,y,z,c=v[:,:4].T
    P=Polygon(dom(i))
    bruto=contains_xy(P.buffer(-.095),x,y)&(c==6)&(z>(98 if i<=507 else 93))
    primero=bruto&(v[:,6]==1)
    oeste=np.zeros(len(v),bool);solape=oeste.copy()
    if i==506:
        s,e=se(504,2,q)
        oeste=(s>-.04)&(s<9.36)&(e>0)&(e<1.10)
    if i==507:
        s,e=se(507,0,q)
        solape=(s>=0)&(e>-.82)
    if i>=527:
        s,e=se(527,4,q)
        solape=(z>96.7)&(e> -1.20)
    banda=primero&(oeste|solape)
    usar=primero&~banda
    ctrl=dict(n_bruto=int(bruto.sum()),segundo_o_posterior=int((bruto&~primero).sum()),banda_de_contacto=int(banda.sum()),ajuste=int(usar.sum()))
    return usar,bruto,banda,ctrl
def efecto(i,b,q):
    u,v=q.T
    z0=b[0]+b[1]*u+b[2]*v
    z1=b[3]+b[4]*u+b[5]*v
    if i==506:
        z2=b[6]+b[7]*u+b[8]*v
        z1+=b[9]*(u+28)**2+b[10]*(v-16)**2+b[11]*(u+28)*(v-16)
        return np.minimum.reduce([z0,z1,z2])
    if i==507:return np.minimum(z0,z1)
    z2=b[6]+b[7]*u+b[8]*v
    z3=b[9]+b[10]*u+b[11]*v
    return np.minimum(z0,np.maximum(z1,np.minimum(z2,z3)))
def semilla(i):
    if i==506:return [109,-.069,-.335,100.7,.058,.371,96.3,-.286,.065,0,0,0]
    if i==507:return [109,-.069,-.335,91.37,-.457,.071]
    return [102.5,-.343,-.17,88.45,.3978,.1567,103.19,.0264,-.4045,90.36,-.0885,.3735]

class Ajuste:
    def __init__(self,i,q,h):
        self.i=i
        self.b=least_squares(lambda v:efecto(i,v,q)-h,semilla(i),loss='soft_l1',f_scale=.046,max_nfev=550).x
        original=efecto(i,self.b,q)
        self.r=h-original
        self.tree=cKDTree(q)
    def __call__(self,q):
        # Corrección suave de curvatura. Ningún eco puede arrastrar la superficie más de 22 cm.
        d,j=self.tree.query(q,k=11)
        r=self.r[j]
        w=np.exp(-.5*(d/.61)**2)/(1+(r/.235)**4)
        dr=np.sum(np.clip(r,-.22,.22)*w,axis=1)/(.28+w.sum(axis=1))
        return efecto(self.i,self.b,q)+dr
def tri(P,paso=.56):
    # Se respetan las esquinas de cada parte, aun si resultan casi colineales.
    g=Polygon(P)
    assert g.is_valid
    bd=np.concatenate([np.linspace(u,b,num=max(1,int(np.ceil(np.linalg.norm(b-u)/.42))),endpoint=False) for u,b in zip(P,np.roll(P,-1,0))])
    (x,y),(X,Y)=P.min(0),P.max(0)
    a=np.arange(x+.18,X,paso)
    b=np.arange(y+.18,Y,paso*.8660254)
    u,v=np.meshgrid(a,b);u[::2]+=paso/2
    pts=np.column_stack([u.ravel(),v.ravel()])
    pts=pts[contains_xy(g.buffer(-.165),*pts.T)]
    q=np.round(np.vstack([bd,pts]),9)
    t=Delaunay(q)
    f=t.simplices
    k=contains_xy(g,*q[f].mean(axis=1).T)
    Q=q[f]
    A=Q[:,1]-Q[:,0];B=Q[:,2]-Q[:,0]
    area=.5*(A[:,0]*B[:,1]-A[:,1]*B[:,0])
    f=f[k&(area>1e-7)]
    assert abs(area[k&(area>1e-7)].sum()-g.area)<2e-6
    edges=set()
    for face in f:
        for a,b in zip(face,np.roll(face,-1)):
            if (b,a) in edges:edges.remove((b,a))
            else:edges.add((a,b))
    assert len({k for a in edges for k in a})==len(edges)==len(bd)
    assert set(zip(range(len(bd)),np.roll(range(len(bd)),-1))) in (edges,{(b,a)for a,b in edges})
    return q,t,f,np.array(sorted(edges))
def stats(r):
    if not len(r):return {'n':0}
    assert np.isfinite(r).all()
    return dict(**M.estadistica(r),mayor_30_cm=int(np.sum(abs(r)>.3)))
def origen(v):
    x,y,z,c=v[:,:4].T;q=v[:,:2]
    base=Polygon(M.huella(506)); g=Polygon(dom(506))
    b=contains_xy(base,x,y)&(c==2); terraza=b&~contains_xy(g,x,y)
    # El apoyo bajo no se convierte en paso. Se conserva la parte en las colisiones.
    Q=M.huella(506)[[0,10,11,12]]
    return dict(cota_local_min_mediana_max_m=np.quantile(z[terraza],[0,.5,1.]).round(4),area_separada_m2=round(base.area-g.area,5),
                ecos_suelo_en_0506=int(b.sum()),ecos_suelo_en_franja=int(terraza.sum()),ecos_suelo_en_resto=int((b&~terraza).sum()),
                vertices_xy=Q,pendiente='Contacto exacto con la esquina oeste y naturaleza pública o privada del suelo. Se mantiene la colisión catastral completa.')
def calcular(v):
    xy=v[:,:2];z=v[:,2]
    ctrl=dict(fecha='2026-12-14',vuelo='LiDAR PNOA 2025, 13 de septiembre, pasada 7531',laz_sha256=SHA,
              base_sha256=hashlib.sha256(GEOM.read_bytes()).hexdigest(),
              origen_E_N_Z_m=[437250,4572050,900],credito=M.leer(R.parent/'control.json')['credito'],
              metodo='Primeros retornos clase 6 dentro de la huella con 9,5 cm de margen. Ajuste robusto soft_l1 al intercambio entre faldones y corrección local acotada a 22 cm. Reserva aleatoria del 20 % después de la lectura preliminar del vuelo. Se mide el error de la malla triangular y se muestra también el de todos los ecos sin filtrar por retorno ni solape.',
              bandas={'506':'Desde 98 m locales. Reserva de 1,10 m hacia 0506 desde la medianera con 0504 donde se superponen las dos cubiertas. Se ensaya el retranqueo de la esquina NO sin abrir paso.',
                      '507':'Desde 98 m locales. Franja de 82 cm a lo largo del encuentro sur con 0506, donde se detecta el faldón contiguo a mayor cota.',
                      '527a529':'Desde 93 m locales. Se separan los ecos por encima de 96,70 m hasta 1,20 m de la divisoria de 0530.'},
              esquina_NO_0506=origen(v))
    out={};datos_entrada={};ajustes={}
    for i in partes:datos_entrada[i]=datos(v,i)
    for ids in ((506,),(507,),(527,528,529)):
        i=ids[0]
        all_mask=np.logical_or.reduce([datos_entrada[j][0]for j in ids])
        test=np.random.default_rng(i).random(len(v))<.2
        # La partición se hace por pulso de primer retorno. Se expone un segundo control espacial.
        usar=all_mask&~test
        grupos=(np.floor((xy[:,0]+.5)/1.30).astype(int)+3*np.floor((xy[:,1]-.5)/1.30).astype(int))%5
        fit=Ajuste(i,xy[all_mask],z[all_mask]);fitv=Ajuste(i,xy[usar],z[usar]);ajustes[i]=fit
        por_area=[Ajuste(i,xy[k],z[k]) for g in range(5) if (k:=all_mask&(grupos!=g)).any()]
        assert len(por_area)==5
        for j in ids:
            ok,bruto,solape,d=datos_entrada[j]
            qp,t,faces,edges=tri(dom(j))
            h=fit(qp)
            out[str(j)]=dict(puntos=np.column_stack([qp,h]).round(6),tri=faces,limite=edges)
            def comparacion(m,b):
                return LinearNDInterpolator(t,m(qp))(xy[b])-z[b]
            reserve=ok&test
            e=stats(comparacion(fitv,reserve));comp=stats(comparacion(fit,ok))
            total=stats(comparacion(fit,bruto));dif=stats(comparacion(fit,solape))
            rb=[comparacion(p,ok&(grupos==g))for g,p in enumerate(por_area)]
            d.update(reserva_20_pct=e,reserva_espacial_5_grupos=stats(np.concatenate(rb)),residuo_ajuste=comp,
                     residuo_sin_separar_solapes_ni_retornos=total,solo_contacto_vecino=dif,
                     area_cubierta_m2=round(Polygon(dom(j)).area,5),xy_nodos=len(qp),xy_triangulos=len(faces),
                     altura_malla_min_max_m=np.round([h.min(),h.max()],4),coeficientes=fit.b.round(8))
            ctrl[str(j)]=d
            print(j,d['n_bruto'],d['ajuste'],'reserva',e,'espacial',d['reserva_espacial_5_grupos'],'bruto',total)
    return out,ctrl,ajustes
def main():
    p=argparse.ArgumentParser()
    p.add_argument('nube',type=Path);p.add_argument('--guardar',action='store_true')
    a=p.parse_args()
    v=np.load(a.nube)
    assert v.shape==(55239,13) and set(v[:,8])=={7531}
    out,ctrl,_=calcular(v)
    print(ctrl['esquina_NO_0506'])
    if a.guardar:
        write(R/'Formas.json',out);write(R/'Ajuste.json',ctrl)
if __name__=='__main__':main()
