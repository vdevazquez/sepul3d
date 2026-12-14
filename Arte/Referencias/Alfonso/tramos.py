"""Cotejo abierto de la señal relativa de superficies conocidas y controvertidas de las dos campañas.
Cada pasada se compara por separado. No se asigna material a partir de una intensidad.
"""
from base import *
from collections import Counter
from scipy.interpolate import UnivariateSpline
from scipy.spatial import cKDTree
import csv
A0=P/'Arte'
def corte(args):
    import laspy
    grupos=[]
    for k,path in enumerate(args):
        proc=leer(A0/'Precision/Teselas_2025.json')[0]['sha256'] if k==0 else '459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900'
        assert sha(path)==proc
        qs=[]
        with laspy.open(path)as z:
            for r0 in z.chunk_iterator(500000):
                x,y=np.asarray(r0.x)-437250,np.asarray(r0.y)-4572050
                corte=(x>-12)&(x<102)&(y>(-46 if not k else -49.99))&(y<87)&~np.asarray(r0.withheld,dtype=bool)
                if not sum(corte):continue
                x,y=x[corte],y[corte]
                z=np.asarray(r0.z)[corte]-900
                qs.append(np.column_stack([x,y,z,np.asarray(r0.classification)[corte],np.asarray(r0.gps_time)[corte],
                    np.asarray(r0.intensity)[corte],np.asarray(r0.point_source_id)[corte],z-suelo(x,y)]))
        grupos.append(np.vstack(qs))
    return grupos
def via(id):
    return np.array(next(a['xy'] for a in leer(A0/'Calles/Atributos_OSM.json')['vias']if a['id']==id))
def ejes(id=32451172):
    X=via(id)
    S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]
    u=np.arange(0,S[-1],.02)
    curva=[UnivariateSpline(S,y,s=.12,k=3) for y in X.T]
    x0=np.array([p(u)for p in curva]).T
    d=np.array([p.derivative()(u)for p in curva]).T
    d=d/np.linalg.norm(d,axis=1)[:,None];n=np.stack([-d[:,1],d[:,0]],1)
    k=cKDTree(x0)
    def proj(p):
        i=k.query(p)[1]
        a=p-x0[i]
        return u[i]+np.sum(a*d[i],axis=1),np.sum(a*n[i],axis=1)
    return proj
def muestra(g):
    if not len(g):return dict(n=0)
    e=g[:,5];d=g[:,7]
    return dict(n=len(g),p10_p50_p90_signal=res(np.quantile(e,[.1,.5,.9])),p10_p50_p90_z_m=res(np.quantile(d,[.1,.5,.9])),
        pasadas={str(int(k)):v for k,v in Counter(g[:,6]).items()})
def clases(g25,g18):
    zonas=leer(A0/'Geometria/firmes.json')+[leer(A0/'Calzada/BA01.json'),leer(A0/'Calzada/BA02.json')]
    pol={a['id']:Polygon(a['puntos'])for a in zonas}
    proj=ejes();otro=ejes(32451179)
    out=dict()
    for fecha,h,cl,umbral in [('2025-09-13',g25,[2],.09),('2018-08-15',g18[g18[:,4]<220e6],[2,11],.28),('2018-09-13',g18[g18[:,4]>220e6],[2,11],.28)]:
        g=h[(np.isin(h[:,3],cl))&(abs(h[:,7])<umbral)]
        r={k:sh.contains_xy(p,*g[:,:2].T)for k,p in pol.items()}
        u,v=proj(g[:,:2])
        # Tramos centrales del adoquín reconocido en la vista histórica y de la calzada a comprobar.
        sec={}
        for k0,k1 in ((11,26),(26,43),(43,54),(54,75),(75,82),(82,92)):
            m=(u>=k0)&(u<k1)
            bord=np.logical_or.reduce([r[j]for j in ['B01','B03','B04','B08','BA02']])
            eje=g[r['BA01']&m]
            lados=g[bord&m]
            ss=[muestra(eje),muestra(lados)]
            if len(eje)>2 and len(lados)>2:
                ss.append(dict(dz_eje_menos_lados=ronda(np.median(eje[:,7])-np.median(lados[:,7])),fraccion_retorno=ronda(np.median(eje[:,5])/np.median(lados[:,5]))))
            sec[f'{k0}-{k1}']=ss
        u,v=otro(g[:,:2])
        trans={f'{a}-{b}':muestra(g[(u>=a)&(u<b)&(abs(v)<2.)])for a,b in [(0,6),(6,15),(15,24),(24,36),(36,52)]}
        out[fecha]=dict(corte_m=umbral,clases=cl,zonas={k:muestra(g[m0])for k,m0 in r.items()},
            BA_eje_y_banda_por_s=sec,Alfonso_centro_por_s=trans)
    return out
ronda=r
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('Uso: python tramos.py 437_4573.laz 436_4574.laz comprobacion.json')
    q=clases(*corte(sys.argv[1:3]));guardar(sys.argv[3],q)
