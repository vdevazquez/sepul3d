"""Verifica el parche de la Barbacana tal como se exportó al juego."""
from contraste import D, O, T, N, L, u, w, z, c, xy, ficha, terreno, leer, guardar, dist_3d, resumen, dem, sha
import hashlib, json
from collections import Counter
import numpy as np
from shapely import Polygon, LineString, union_all
BPATH=D.parents[1]/'Nube'/'Borde.json'
B=leer(BPATH)
V=np.asarray(B['vertices'])
I=np.asarray(B['triangulos'])
P=V[I[:,:3]]
UV=np.stack(((V[:,:2]-O)@T,(V[:,:2]-O)@N,V[:,2]),axis=1)
R=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
ANGULOS=np.degrees(np.arccos(R[:,2]/np.linalg.norm(R,axis=1)))
def altura(coords,dev_mat=False):
    """Altura por triángulos, local XYZ. Orden de material -1 fuera del recorte."""
    coords=np.array(coords)
    dim=coords.shape[:-1]
    vec=coords.reshape(-1,2)
    salida=terreno(vec)
    tipo=np.full(len(vec),-1,dtype=int)
    indices=np.full(len(vec),-1,dtype=int)
    # Consulta por caja de cada cara en ejes u,w mediante una malla ordenada.
    orden=np.argsort(vec[:,0])
    valores=vec[orden,0]
    for k,(a,b,d) in enumerate(P):
        x1,y1=P[k,:,:2].min(0)-1e-8
        x2,y2=P[k,:,:2].max(0)+1e-8
        ids=orden[np.searchsorted(valores,x1):np.searchsorted(valores,x2,side='right')]
        ids=ids[(vec[ids,1]>=y1)&(vec[ids,1]<=y2)]
        if len(ids)==0: continue
        uv=(vec[ids]-a[:2])@np.linalg.inv(np.array([b[:2]-a[:2],d[:2]-a[:2]]))
        t=ids[(uv.min(1)>=-1e-8)&(uv.sum(1)<=1+1e-8)]
        if len(t)==0:continue
        salida[t]=a[2]-(vec[t]-a[:2])@R[k,:2]/R[k,2]
        tipo[t]=I[k,3]
        indices[t]=k
    if dev_mat:return salida.reshape(dim),tipo.reshape(dim),indices.reshape(dim)
    return salida.reshape(dim)
def banda(U,W):
    return O+U[...,None]*T+W[...,None]*N
def re(v):return round(float(v),4)
def localiza(U,W,H):
    idx=np.unravel_index(H.argmax(),H.shape)
    return dict(u=re(U[idx]),w=re(W[idx]),valor=re(H[idx]))
def barrido(ua,ub):
    U,W=np.meshgrid(np.linspace(ua,ub,int(round((ub-ua)/.05))+1),np.linspace(-3.0,2.50,551),indexing='ij')
    xyz=banda(U,W)
    Z,mat,indices=altura(xyz,True)
    base=terreno(xyz.reshape(-1,2)).reshape(U.shape)
    out={}
    for etiqueta,H in [('malla_regular',base),('malla_integrada',Z)]:
        # Retroceso acumulado desde el máximo anterior al avanzar desde la calle.
        caida=np.maximum.accumulate(H,axis=1)-H
        # Primer paso ascendente por la cota 983,20. Posición transversal esperada del plano.
        i=(H>=83.2).argmax(1)
        assert np.all(i>0)
        j=np.arange(len(U))
        t=(83.2-H[j,i-1])/(H[j,i]-H[j,i-1])
        w_cruce=W[j,i-1]+t*.01
        ideal=.0783307-.005156*(U[:,0]-11.25)
        diferencia=w_cruce-ideal
        idx=np.argmax(abs(diferencia))
        out[etiqueta]=dict(perfiles=len(U),descenso_maximo=localiza(U,W,caida),
            perfiles_con_descenso_sobre_015=int(sum(caida.max(1)>.15)),
            perfiles_con_descenso_sobre_05=int(sum(caida.max(1)>.5)),
            offset_del_plano_cota_98320_m=resumen(diferencia),
            u_mayor_discrepancia=re(U[idx,0]),w_mayor_discrepancia=re(w_cruce[idx]))
    # Solo intersecciones dentro del parche. Se separan las partes de malla
    # exterior que permanecen a la vista en la transición a la parte catastral.
    controles={}
    for h in (80.60,83.20,85.60):
        i=(Z>=h).argmax(1)
        j=np.arange(len(U))
        t=(h-Z[j,i-1])/(Z[j,i]-Z[j,i-1])
        w_cruce=W[j,i-1]+t*.01
        valido=(indices[j,i]>=0)&(indices[j,i-1]>=0)
        ref=.0783307-.005156*(U[:,0]-11.25)+.0006192*(h-83.2)
        d=np.abs(w_cruce-ref)[valido]
        controles[f'{h+900:.2f}']=dict(perfiles=int(valido.sum()),
            desvio_maximo_m=re(max(d)),u_peor_m=re(U[:,0][valido][np.argmax(d)]),
            cambio_maximo_entre_cortes_m=re(max(abs(np.diff(w_cruce[valido])))))
    out['solo_intersecciones_dentro_del_parche']=controles
    return out
def topologia():
    assert len(set(map(tuple,np.sort(I[:,:3],axis=1))))==len(I)
    assert np.all(R[:,2]>0)
    areas=R[:,2].sum()*.5
    assert np.isclose(areas,.25*len(B['celdas']),rtol=0,atol=1e-6)
    lados=Counter(tuple(sorted((a,b))) for i,j,k,m in I for a,b in [(i,j),(j,k),(k,i)])
    aislados=[p for p,v in lados.items() if v==1]
    assert set(lados.values())=={1,2}
    bordes=np.array(aislados)
    rim=V[np.unique(bordes)]
    delta=terreno(rim[:,:2])-rim[:,2]
    assert np.max(abs(delta))<1e-6
    assert np.allclose(np.linalg.norm(V[bordes[:,0],:2]-V[bordes[:,1],:2],axis=1),.5)
    huella=union_all([Polygon(t[:,:2]) for t in P])
    assert np.isclose(huella.area,areas,rtol=0,atol=1e-6)
    assert huella.geom_type=='Polygon' and not huella.interiors
    assert np.isclose(huella.length,.5*len(aislados))
    eje=LineString([q['eje'][:2] for q in L])
    cat=leer(D.parents[2]/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json')
    solape=[i for i,(_,a) in enumerate(cat) if huella.intersects(Polygon(a[0],a[1:]))]
    assert not solape
    steep=(I[:,3]==0)&(ANGULOS>45)
    compactos=UV[I[:,:3],0]
    interior=(compactos.min(1)>=.49)&(compactos.max(1)<=21.51)
    return dict(area=re(areas),triangulos=len(P),vertices=len(V),aristas_exteriores=len(aislados),
        bordes_internos_libres=0,delta_maximo_borde_m=re(np.max(abs(delta))),
        distancia_eje_m=re(eje.distance(huella)),cruces_catastro=solape,
        caras_terreno_sobre_45_grados=int(steep.sum()),
        caras_terreno_sobre_45_grados_dentro_tramo=int((steep&interior).sum()),
        ids_terreno_sobre_45_grados=np.flatnonzero(steep).tolist())
def comparar():
    x,y=np.meshgrid(np.arange(4,33.01,.5),np.arange(58,17.99,-.5))
    p=np.stack((x,y,terreno(np.stack((x.ravel(),y.ravel()),axis=1)).reshape(x.shape)),axis=-1)
    a,b,c0,d=p[:-1,:-1],p[:-1,1:],p[1:,:-1],p[1:,1:]
    m0=np.concatenate([np.stack((a,c0,b),axis=2),np.stack((b,c0,d),axis=2)]).reshape(-1,3,3)
    filas=np.rint((152.5-a[:,:,1])*2).astype(int).ravel()
    cols=np.rint((152.5+a[:,:,0])*2).astype(int).ravel()
    cortadas=set(map(tuple,B['celdas']))
    mantener=np.array([q not in cortadas for q in zip(filas,cols)])
    assert sum(~mantener)==len(cortadas)
    m1=np.concatenate((m0[np.tile(mantener,2)],P))
    pts=np.column_stack([xy,z])
    tramo=(u>=.50)&(u<=21.50)
    grupos={
        'frente':tramo&(abs(w)<1.50)&(z>=80.40)&(z<85.80),
        'suelo_de_calle':tramo&(w<0)&(z<76.60)&(c==2),
        'plano_alto':tramo&(w>.85)&(w<=3)&(z>85.80)&(z<86.40),
        'contacto_inferior_clases_1_y_2':tramo&(w> -1.60)&(w<.35)&(z>=76.60)&(z<80.40)&np.isin(c,[1,2]),
        'extremos_frente':(((u>=0)&(u<.50))|((u>21.5)&(u<=22.5)))&(abs(w)<1.5)&(z>=80.40)&(z<85.80),
    }
    out={}
    for key,sel in grupos.items():
        d0=dist_3d(pts[sel],m0)
        d1=dist_3d(pts[sel],m1)
        out[key]=dict(malla_regular=resumen(d0),malla_integrada=resumen(d1),
            mejora_sobre_010_m=int(sum(d1<d0-.10)),empeora_sobre_010_m=int(sum(d1>d0+.10)))
    return out
if __name__=='__main__':
    out=dict(sha256_suelo2025=sha,sha256_borde=hashlib.sha256(BPATH.read_bytes()).hexdigest(),
        topologia=topologia(),
        interior=barrido(.5,21.5),
        extremo_sur=barrido(-.35,.45),
        extremo_norte=barrido(21.55,22.30))
    print(json.dumps(out,ensure_ascii=False),flush=True)
    out['comparacion_3d']=comparar()
    guardar('Validacion_integracion.json',out)
    print(json.dumps(out['comparacion_3d'],ensure_ascii=False))
