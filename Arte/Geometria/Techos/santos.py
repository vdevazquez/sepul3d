"""Contraste de cubierta y rasante junto al Azogue. No se derivan tabicas desde alturas interpoladas."""
from ajustar import *
from shapely import LineString
out={};report={}
def stats(d):
    return {'n':len(d),'mediana_m':round(float(np.median(d)),5),'p95_m':round(float(np.percentile(d,95)),5),'max_m':round(float(max(d)),5)}
def coords(n,j):
    ring=allparts[n][1][0]
    a=np.array(ring[(j+1)%len(ring)]);b=np.array(ring[j])
    T=(b-a)/np.linalg.norm(b-a);N=np.array([T[1],-T[0]])
    return a,b,T,N
for n,limit in [(590,86.4),(583,87.75)]:
    a,b,T,N=coords(n,3)
    p=Polygon(allparts[n][1][0])
    if n==583:
        # Se conserva el cuerpo trasero sin datos suficientes. La sobrecubierta
        # termina al comienzo del tramo de arranque que no recibe ecos directos.
        p=p.intersection(Polygon([a-T*5+N,a+T*17+N,a+T*17-N*2.65,a-T*5-N*2.65]))
        assert p.geom_type=='Polygon'
    raw_pts=q[contains_xy(p.buffer(-.095),q[:,0],q[:,1]),:3]
    retained=(raw_pts[:,2]>limit)&(raw_pts[:,2]<90.7)
    obs=raw_pts[retained]
    v,t,edges=triangulate(p,step=1.28)
    h,r=pred(v,obs)
    z=np.c_[v,h]
    err=[]
    for j in range(5):
        test=np.arange(len(obs))%5==j
        z1,_=pred(v,obs[~test])
        err.extend(validation(np.c_[v,z1],t,obs[test]))
    info=dict(numero=n,area_m2=round(p.area,4),techo_previo_m=vol[n][1],superficie='pieza completa' if n==590 else 'parcial, banda de 2,65 m desde el testero',
              ecos_recinto=len(raw_pts),seleccion_intervalo_z_m=[limit,90.7],ecos_seleccionados=len(obs),
              descartados_por_altura=int((~retained).sum()),distancia_mayor_vertice_a_eco_m=round(float(r.max()),4),
              intervalo_cubierta_local_m=[round(float(h.min()),5),round(float(h.max()),5)],
              residuo_sobre_5_reservas=stats(err),residuo_previo_sobre_seleccion=stats(abs(obs[:,2]-vol[n][1])),
              residuo_sin_filtrar=stats(validation(z,t,raw_pts)))
    floor=vol[n][1]-.12 if n==583 else min(float(at(v).min())-1.,vol[n][0])
    out[n]={'puntos':z.round(6).tolist(),'tri':t.tolist(),'limite':edges.tolist(),'base':round(floor,4)}
    report[n]=info
    print(info)
# Sobre el muro, los puntos de edificio alrededor de z=81,25 son un indicio
# de cota. El paso a clase 2 permite acotar un tramo en planta. No hay retorno
# vertical continuo que fije el frente ni la sección real de la verja.
a,_,_,_=coords(582,2);_,b,_,_=coords(582,1)
T=(b-a)/np.linalg.norm(b-a);N=np.array([T[1],-T[0]])
q0=np.c_[raw['x'],raw['y'],raw['z'],raw['c']]
q0=q0[(q0[:,0]>-14)&(q0[:,0]<-3.5)&(q0[:,1]>72)&(q0[:,1]<82)]
u=(q0[:,:2]-a)@T;v=(q0[:,:2]-a)@N
q1=(u>1.8)&(u<5.4)&(v>.12)&(v<3.1)
m=(q0[:,3]==6)&(q0[:,2]>80.95)&(q0[:,2]<81.57)&q1
z=q0[m,2]
# Altura del borde exterior de la plataforma, con el centro de la franja restringido.
report['muro']={'origen':a.tolist(),'T':T.round(6).tolist(),'N':N.round(6).tolist(),'plataforma_n':int(m.sum()),'plataforma_z_p05_p50_p95_m':np.percentile(z,[5,50,95]).round(3).tolist(),
 'bandas':[]}
for s in np.arange(2,7,.5):
    m0=(u>=s-.25)&(u<s+.25)&(v>=0)&(v<5)
    floor=v[m0&(q0[:,3]==2)]
    obs=v[m0&m]
    report['muro']['bandas'].append(dict(s=float(s),d_max_z_alta=round(float(obs.max()),3) if len(obs) else None,d_min_suelo=round(float(floor.min()),3) if len(floor) else None))
print(report['muro'])
(root/'Santos.json').write_text(json.dumps(out,separators=(',',':')),encoding='utf-8')
(root/'control_santos.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
