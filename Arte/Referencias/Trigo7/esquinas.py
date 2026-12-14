"""Verifica los encuentros en ángulos distintos de observación exterior."""
import sys
sys.dont_write_bytecode=True
from contacto import *
def cuerpo(i):
    P=np.asarray(V[i][1][0])
    z0,z1=leer(geom/'volumenes.json')[i]
    z0=min(z0,leer(geom/'apoyos_2025.json').get(str(i),z0))
    tri=[]
    for p,q in zip(P,np.roll(P,-1,axis=0)):
        tri.extend([[(*p,z0),(*q,z0),(*p,z1)],[(*q,z0),(*q,z1),(*p,z1)]])
    return np.array(tri)
def rayos(t,p,q,r,tope):
    def normal(v):
        return np.r_[v[1],-v[0]]/np.linalg.norm(v)
    n1,n2=normal(q-p),normal(r-q)
    h0=piso(*q)-.033
    # Cinco vistas próximas a la bisectriz, sin forzar rayos tangentes al edificio.
    lec=[]
    near=(np.min(t[:,:,:2]-q,axis=1)<1.36).all(axis=1)&(np.max(t[:,:,:2]-q,axis=1)>-1.36).all(axis=1)
    sub=t[near]
    x,h=np.meshgrid(np.linspace(-.073,.073,17),np.linspace(h0,tope,61))
    test=np.c_[x.ravel(),h.ravel()]
    for m in [.31,.395,.5,.605,.69]:
        n=n1*(1-m)+m*n2
        n/=np.linalg.norm(n)
        d=np.r_[-n[1],n[0]]
        v=sub[:,:,:2]-q
        t1=np.stack([v@d,sub[:,:,2],v@n],axis=-1)
        z=corte_vertical(t1,test)
        invalido=~np.isfinite(z)|(z<-.78)
        lec.append(dict(azimut_exterior_grados=valor(np.degrees(np.arctan2(n[0],n[1]))%360),
                  sin_frente=int(invalido.sum()),n=len(test),min_max_m=limites(z[~invalido])))
    return dict(posicion_xy_m=q.tolist(),z_prueba_m=[valor(h0),tope],control=lec)
def verificar():
    t0,_=triangulos('Esquina25')
    t1,_=triangulos(geom/'Planeamiento/Control/Carcel.glb')
    t2,_=triangulos(geom/'Planeamiento/Control/Castillo.glb')
    t,sha=triangulos(aqui/'Encuentro_Trigo7.glb')
    u=np.array(V[542][1][0])
    v=np.array(V[747][1][0]);w=np.array(V[748][1][0])
    t7=np.concatenate([t[t[:,:,0].mean(axis=1)<42],cuerpo(542),t1,t2])
    t8=np.concatenate([t[t[:,:,0].mean(axis=1)>=42],t0])
    r=dict(Carcel=rayos(t7,u[32],u[31],u[30],87.61),Castillo=rayos(t7,u[31],u[30],u[29],87.28),
        Trigo_8=rayos(t8,v[2],v[1],v[0],85.17),quiebro_747_748=rayos(t8,v[1],v[0],w[8],85.17),
        extremo_748=rayos(t8,w[0],w[8],w[7],85.17))
    d=dict(sha256=sha,metodo='Cinco azimuts exteriores por encuentro. Malla de 17 por 61 rayos horizontales paralelos en ±73 mm y desde 33 mm bajo la cota del vértice hasta la cornisa. Se considera fallo la ausencia de contacto hasta 78 cm detrás del vértice. Se emplean los paños, las masas efectivas y los otros alzados de contacto. Es una prueba local. No evalúa cielo a través de aleros ni el interior.',esquinas=r,
      rayos=sum(q['n']for a in r.values()for q in a['control']),sin_frente=sum(q['sin_frente']for a in r.values()for q in a['control']))
    (aqui/'Esquinas.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for k,f in r.items():print(k,[x['sin_frente']for x in f['control']])
    print('Total y sin frente',d['rayos'],d['sin_frente'])
if __name__=='__main__':verificar()
