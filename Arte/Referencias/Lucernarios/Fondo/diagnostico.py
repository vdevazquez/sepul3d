"""Control de apoyo de los paños con la trama 2025 y el MDT05."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from planos import *
from shapely import Point
sys.path[:0]=[str(base.parents[1]),str(base.parents[2]/'Geometria')]
from geometria_control import corte_vertical
from terreno import terrain
from recortes import apoyos_vigentes
def soporte():
    v,t,*_=terrain()
    v=v.astype(float)
    # Rectángulo de lectura con margen exterior para pasadas en OSM.
    a=v[t[:,0],:2]
    sel=(a[:,0]>-140)&(a[:,0]<170)&(a[:,1]>-220)&(a[:,1]<-25)
    return v[t[sel]]
def contorno(p,step=.07):
    dist=np.linspace(0,p.length,int(np.ceil(p.length/step)),endpoint=False)
    return np.array([p.boundary.interpolate(d).coords[0] for d in dist])
def planos(r):
    return np.array([r['ajuste']['planos'][k]['abc_xyz'] for k in r['ajuste']['envolvente']])
def prediccion(L,xy):
    return np.min(np.c_[xy,np.ones(len(xy))]@L.T,axis=1)
def resumen(d,ids):
    ter=soporte()
    T=cKDTree(d[:,:2])
    ps=[Polygon(pol[0],pol[1:]) for n,pol in P]
    registros={q['id']:q for q in leer(base/'Planos.json')}
    datos={}
    for i in ids:
        r=registros[i];pol=ps[i]
        a=contorno(pol,.08)
        z=corte_vertical(ter,a)
        assert np.isfinite(z).all()
        L=planos(r)
        g=prediccion(L,a)
        v0=vol[i][0];v1=vol[i][1]
        base_ant=min(v0,apoyos_vigentes().get(str(i),v0))
        solapes=[];contactos=[]
        for j,p in enumerate(ps):
            if i==j:continue
            if not pol.intersects(p):continue
            geom=pol.intersection(p)
            if geom.area>1e-4:solapes.append([j,round(geom.area,4)])
            if geom.length>.01:contactos.append([j,round(geom.length,3)])
        datos[str(i)]=dict(base_anterior_m=base_ant,techo_anterior_m=v1,
                          suelo_perimetro_min_max_m=red([z.min(),z.max()]),alero_min_max_m=red([g.min(),g.max()]),
                          altura_libre_min_max_m=red([(g-z).min(),(g-z).max()]),
                          area_comun_m2=solapes,lados_comunes_m=contactos)
        # Reserva de la pasada 7521 y ecos de la periferia, no usados para elegir planos.
        m=d[T.query_ball_point(pol.centroid.coords[0],35)]
        y=contains_xy(pol.buffer(-.4),*m[:,:2].T)
        edge=~y&contains_xy(pol.buffer(-.15),*m[:,:2].T)
        def error(q):
            if not len(q):return dict(n=0)
            e=q[:,2]-prediccion(L,q[:,:2])
            return dict(n=int(len(q)),fuente=np.unique(q[:,5]).astype(int).tolist(),sesgo_mediano_m=red(np.median(e)),
                        error_abs_p50_p95_max_m=red(np.percentile(abs(e),[50,95,100])),a_20cm=red(np.mean(abs(e)<=.2)),
                        inferiores_en_mas_de_1m=int(np.count_nonzero(e< -1)),superiores_en_mas_de_1m=int(np.count_nonzero(e>1)))
        df=datos[str(i)]
        df['ajuste_y_reserva_juntos']=error(m[y&(m[:,3]==6)])
        df['pasada_superpuesta']=error(m[y&(m[:,3]==12)])
        df['bordes_clase_6']=error(m[edge&(m[:,3]==6)])
        df['otras_clases']=error(m[y&(m[:,3]!=6)&(m[:,3]!=12)])
        best=m[y&(m[:,3]==6)&(abs(m[:,2]-prediccion(L,m[:,:2]))<=.15)]
        df['distancia_al_eco_mas_cercano_en_perimetro_p50_p95_max_m']=red(np.percentile(cKDTree(best[:,:2]).query(a)[0],[50,95,100]))
        print(i,df['suelo_perimetro_min_max_m'],df['alero_min_max_m'],df['altura_libre_min_max_m'],
               df['area_comun_m2'],df['lados_comunes_m'],df['distancia_al_eco_mas_cercano_en_perimetro_p50_p95_max_m'])
    return datos
if __name__=='__main__':
    q=resumen(np.load(sys.argv[1],allow_pickle=False),[280,442,444,479,480,487,702,703,705,726,727,731,732,733,744,779,781])
    (base/'Apoyos.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
