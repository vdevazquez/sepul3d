"""Estudio de soporte del follaje observado. Los puntos de arranque interiores y ramificaciones son interpretativos."""
from pathlib import Path
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import nearest_points,unary_union
from scipy.spatial import cKDTree
import sys,json
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
from contraste import M,leer,B,norma
def leer_copas():return json.loads((R/'Ramaje.json').read_text('utf8'))
def save(p,v):(R/p).write_text(json.dumps(v,ensure_ascii=False,indent=1,default=lambda t:t.tolist())+'\n')
def bosque():
    data=leer_copas()
    q=np.asarray(data['copas'])
    z=q[:,2].copy()
    # La unión de las ramillas se sitúa dentro del volumen de brotes.
    orden=q[:,6].astype(int)
    p=q[:,:3].copy();p[:,2]=np.maximum(q[:,4]+.09,q[:,5]-.25)
    anillo=Polygon(leer('Recinto.json')['bolsa_segregada'])
    limites=anillo.buffer(-.51)
    borde=leer('Formas.json')['Cierre']
    pared=Polygon(leer('Recinto.json')['cierre_bruto']).buffer(.023)
    inmuebles=unary_union([Polygon(M.huella(i))for i in [506,507]])
    # Cota del remate más próximo a una muestra de control de cada segmento.
    metros=[];alt=[]
    for i,t in enumerate(borde['tramos']):
        a,b=borde['posiciones'][i:i+2];u,v=borde['alto'][i:i+2]
        metros.extend(np.linspace(a,b,24,endpoint=False))
        alt.extend(np.linspace(u,v,24,endpoint=False))
    cordon=cKDTree(metros);alt=np.asarray(alt)
    def veto(Q):
        xy=Q[:,:,:2].reshape(-1,2)
        z=Q[:,:,2].ravel()
        i=cordon.query(xy)[1]
        q1=contains_xy(pared,*xy.T)&(z<alt[i]+.024)
        q2=contains_xy(inmuebles,*xy.T)
        return (q1|q2).reshape(Q.shape[:2]).any(axis=1)
    origen=[]
    for j in range(5):
        obs=p[orden==j]
        centro=np.median(obs,axis=0)
        ubicar=nearest_points(limites,Point(centro[:2]))[0]
        origen.append([ubicar.x,ubicar.y])
    suelo=M.suelo(origen)
    ramas=[];res=[];conectados=set();saltados=[]
    for j in range(5):
        rng=np.random.default_rng(2025+j)
        eje=np.r_[origen[j],suelo[j]-.024]
        ids=np.flatnonzero(orden==j)
        f=np.quantile(p[ids,2],.80)
        # Una horquilla baja interior por agrupación gráfica. El dato de vuelo no determina número de troncos.
        cabeza=eje+np.r_[rng.uniform(-.135,.135,2),np.clip((f-suelo[j])*.42,.36,1.56)]
        medio=eje*.46+cabeza*.54+np.r_[rng.uniform(-.095,.095,2),0.]
        red=[eje,medio,cabeza];padres=[-1,0,1];pesos=[0,0,0]
        # El sesgo de altura favorece brazos ascendentes. Se penalizan los cruces de pared y fachada.
        ordenados=ids[np.argsort(norma((p[ids]-cabeza)*[1.16,1.16,.83]))]
        for i in ordenados:
            A=p[i];B0=np.asarray(red[1:]);d=norma(B0-A)
            penal=d+np.maximum(0,(B0[:,2]-A[2]-.16))*1.12
            penal+=veto(np.linspace(B0,A,13,axis=1))*100
            indice=int(np.argmin(penal))+1
            if penal[indice-1]>=99:saltados.append(int(i));continue
            red.append(A);padres.append(indice);pesos.append(1)
            conectados.add(int(i))
        for k in range(len(red)-1,0,-1):pesos[padres[k]]+=pesos[k]
        rr=.0133*np.sqrt(np.maximum(1,pesos))
        for k in range(1,len(red)):
            a,b=red[padres[k]],red[k];gr=rr[k];final=min(gr*.83,rr[k]*.56+.004)
            if k<=2:
                gr=gr*(1.16 if k==1 else 1);final=rr[k]*.91
            ramas.append([*np.round(a,4),*np.round(b,4),round(gr,4),round(final,4)])
        res.append(dict(grupo=j,centro_inferido_xyz=eje.round(4),radio_max_m=round(float(rr[1]*1.16),4),celdas=len(ids),asignadas=len(red)-3))
    a=np.asarray(ramas)
    q1=np.linspace(a[:,:3],a[:,3:6],32,axis=1)
    veto_final=veto(q1)
    puntos=q1.reshape(-1,3)
    alturas=puntos[:,2]-M.suelo(puntos[:,:2])
    puente=LineString(M.eje)
    dist_min=min(LineString([a[:2],a[3:5]]).distance(puente)for a in ramas)
    controles=dict(revision='Envolvente basada en retornos. Los pequeños brazos entre celdas y las uniones a la franja interior son de estudio. No expresan especies, número de ejemplares ni emplazamiento de troncos medidos.',
                    campo=['x0','y0','z0','x1','y1','z1','r0','r1'],grupos=res,sin_enlace=saltados,segmentos=len(ramas),cruces_eje_con_tapia_o_edificio=int(veto_final.sum()),distancia_al_eje_m=round(dist_min,4),
                    altura_mas_baja_m=round(np.min(alturas),4),puntos_dentro_tierra_mas_4cm=int((alturas<-.04).sum()))
    assert not veto_final.any(),[(i,list(a[i]))for i in np.flatnonzero(veto_final)]
    print(len(conectados),len(saltados),len(ramas),dist_min,controles['altura_mas_baja_m'])
    return controles,dict(**data,ramas=ramas,sin_enlace=saltados)
if __name__=='__main__':
    a,b=bosque()
    if '--guardar'in sys.argv:
        save('Version/Soportes.json',a);save('Version/Ramaje.json',b)
