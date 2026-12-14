"""Verificación vectorial independiente de contactos, a partir de glTF y Borde.json.
El mínimo de la diferencia de planos afines de cada par se alcanza en un vértice
del recorte. Se evalúan además rayos en el centro de cada cara inferior del glTF.
"""
from pathlib import Path
import numpy as np,sys
from shapely import Polygon,STRtree,union_all,Point,get_coordinates
d=Path(__file__).resolve().parent
g=d.parents[1];arte=g.parent
sys.path.insert(0,str(g))
from Presencia.ensayo import leer,guardar,lote,sha
mer=arte/'Precision/Paso591/Merlones/Merlones_ensayo.glb'
bor=arte/'Nube/Borde.json'
corte=arte/'Precision/Barbacana/roturas.json'
def parte(t):
    return np.cross(t[:,1,:]-t[:,0,:],t[:,2,:]-t[:,0,:])[:,2]
def proyectar(t):
    return [Polygon(v[:,:2]) for v in t]
def planos(t):
    m=t.copy();m[:,:,2]=1
    return np.linalg.solve(m,t[:,:,2,None]).reshape(-1,3)
def extremo(t,T,indice,superficies,plan):
    P=proyectar(t);H=planos(t)
    res=[];comprobaciones=[];A=0.;n=0
    for i,p in enumerate(P):
        q=p.centroid;V=np.array([q.x,q.y,1])
        vistos=[]
        for j in indice.query(p,predicate='intersects'):
            solape=p.intersection(superficies[j])
            if solape.area<1.e-13:continue
            pts=get_coordinates(solape)
            A+=solape.area;n+=1
            dz=plan[j]-H[i]
            z=pts@dz[:2]+dz[2]
            res+=z.tolist()
            if solape.buffer(.0000001).covers(q):vistos.append(round(float(dz@V),6))
        assert len(set(vistos))==1,(i,vistos)
        comprobaciones.extend(vistos[:1])
    B=union_all(P)
    assert abs(B.area-A)<.00002,(A,B.area)
    return B,dict(caras_glb=len(P),pares=n,area_m2=round(A,6),vertices_recortados=len(res),
                malla_m=[round(min(res),6),round(max(res),6)],rayos=len(comprobaciones),
                rayos_m=[min(comprobaciones),max(comprobaciones)])
def main():
    t=np.concatenate([t for t,j in lote(mer,[],False)])
    dz=parte(t)
    borde=leer(bor)
    V=np.array(borde['vertices']);T=V[np.array(borde['triangulos'])[:,:3]]
    T=T[parte(T)>1.e-8]
    superficies=proyectar(T);index=STRtree(superficies)
    plan=planos(T)
    planta,apoyo=extremo(t[dz<-.000001],T,index,superficies,plan)
    techo,vuelo=extremo(t[dz>.000001],T,index,superficies,plan)
    local=leer(corte)
    contorno=Polygon(local['solape_norte']['huella_local'])
    hueco=contorno.distance(planta)
    assert apoyo['malla_m'][0]>0 and vuelo['malla_m'][1]<-.1 and hueco>1
    assert planta.symmetric_difference(techo).area<.00003
    print('Apoyo',apoyo,'vuelo',vuelo,'separación',hueco)
    mallas={}
    for n in ('Barbacana','Remate'):
        arch=d.parent/'Nueve'/(n+'_estudio.glb')
        if not arch.is_file():continue
        p=np.concatenate([k for k,j in lote(arch,[],False)])
        testigo={}
        if n=='Remate':
            q=leer(d.parent/'Nueve/Junta.json')
            v=np.asarray(q['puntos'])
            A=np.array(q['espacio']['O'])
            N=np.r_[q['espacio']['N'],0.]
            T=np.array(q['espacio']['T'])
            exterior=np.concatenate([v-q['salida_m']*N,v+q['entrada_m']*N])
            mascara=np.zeros(len(p),dtype=bool)
            candidatos=np.where(np.max((p[:,:,:2]-A)@T,axis=1)<22.58)[0]
            e=np.min(np.linalg.norm(p[candidatos].reshape(-1,3)[:,None]-exterior[None,:],axis=2),axis=1).reshape(-1,3).max(1)
            mascara[candidatos[e<.00001]]=True
            vecinos=p[mascara]
            residuo=e[e<.00001].max()
            assert len(vecinos)==2*(len(exterior)-2)
            junta=min(planta.distance(Polygon(k[:,:2]).convex_hull)for k in vecinos)
            intrusion=union_all([Polygon(k[:,:2]).convex_hull for k in vecinos]).intersection(planta).area
            delta_u=((vecinos[:,:,:2]-A)@T).min()-((t[:,:,:2]-A)@T).max()
            print('junta',junta,intrusion,delta_u)
            assert intrusion==0 and delta_u>.0001
            testigo=dict(distancia_a_revestimiento_m=round(junta,7),interseccion_XY_con_revestimiento_m2=round(intrusion,10),
                        holgura_u_con_revestimiento_m=round(delta_u,7),
                        caras_de_revestimiento=len(vecinos),desviacion_maxima_m=round(float(residuo),8))
            p=p[~mascara]
        V=p.reshape(-1,3)
        desde=np.array([planta.distance(Point(x,y))for x,y in V[:,:2][::5]])
        xmin,ymin,xmax,ymax=planta.buffer(min(desde)+.05).bounds
        p=p[(p[:,:,0].min(1)<xmax)&(p[:,:,0].max(1)>xmin)&(p[:,:,1].min(1)<ymax)&(p[:,:,1].max(1)>ymin)]
        distancia=min(planta.distance(Polygon(k[:,:2]).convex_hull)for k in p)
        mallas[n]=dict(sha256=sha(arch),distancia_cuerpo_en_planta_m=round(distancia,6),**testigo)
        assert distancia>1.
    informe=dict(unidades='m, ENU local. Signo de diferencia igual a terreno menos pieza.',
      fuentes={k.name:sha(k)for k in (mer,bor,corte)},
      fundamento='Extremos de las diferencias de altura en vértices de intersección de los triángulos proyectados. Control adicional en sus centroides. La exactitud de contacto interno no certifica la posición real de la fábrica.',
      triangulos=len(t),apoyo=apoyo,techo=vuelo,distancia_0585_en_planta_m=round(hueco,6),mallas_de_estudio=mallas)
    guardar(d/'Union.json',informe)
if __name__=='__main__':main()
