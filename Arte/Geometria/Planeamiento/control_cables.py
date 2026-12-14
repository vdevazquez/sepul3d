"""Comprueba los cuatro remates en los GLB. Las cotas del cable siguen siendo de ensayo."""
from control_lateral import leer,sha,guardar,glb,geom,out,control29
import numpy as np
from collections import Counter
from scipy.spatial import ConvexHull
from scipy.optimize import linprog

def modelo(archivo):
    return {k.split(' · ')[0]:p[f] for k,p,f,_ in glb(archivo)}
def bolsa(facetas):
    return Counter(tuple(map(tuple,cara))for cara in facetas)

def contacto(A,B):
    # Mayor esfera incluida simultáneamente en dos prismas convexos.
    p=(A[0]+B[0])*.5
    def planos(x):return ConvexHull(np.unique(x-p,axis=0)).equations
    rectas=np.vstack([planos(A),planos(B)])
    r=linprog([0.,0.,0.,-1.],np.c_[rectas[:,:3],np.ones(len(rectas))],-rectas[:,3],
              bounds=[(None,None)]*4,method='highs')
    assert r.success
    return float(r.x[3])
def tabla():
    ref=geom.parent/'Referencias'/'EsquinaCarcel'/'Esquina_clara.glb'
    origen=out/'Castillo29F.glb'
    nuevo=out/'Castillo29G.glb'
    a,b=modelo(origen),modelo(nuevo)
    assert a.keys()==b.keys()
    for k in a:
        if k!='Metal':assert np.array_equal(a[k],b[k]),k
    antes=bolsa(a['Metal'])
    despues=bolsa(b['Metal'])
    assert not antes-despues
    delta=np.array(list((despues-antes).elements()))
    assert len(delta)==72
    total=0;controles=[]
    M,P,Q,R=np.array([[33.98,-32.56],[39.53,-28.32],[47.35,-20.64],[50.69,-11.28]])
    t=(Q-P)/np.linalg.norm(Q-P);n=t[::-1]*[1,-1]
    a30=(P-M)/np.linalg.norm(P-M);n30=a30[::-1]*[1,-1]
    a40=(R-Q)/np.linalg.norm(R-Q);n40=a40[::-1]*[1,-1]
    tubo30=M+6.33*a30+.165*n30;tubo29=Q-.002*a40+.095*n40
    base=modelo(ref)
    def xyz(q):return np.r_[P+q[0]*t+q[1]*n,q[2]]
    for fila in leer(out/'Castillo29G.json')['frente_29']['extremos_cable_ensayo']:
        x,y,h=fila['inicio_uvz_m'];r=fila['radio_m'];lado=int(fila['frente'])
        ini=np.r_[P+x*t+(y-.004)*n,h]
        fin=xyz(fila['fin_uvz_m'])
        eje=tubo30 if lado==30 else tubo29
        radio=.048 if lado==30 else .045
        # Solo el cilindro en este extremo y altura. Sus dos tapas están incluidas.
        m=np.linalg.norm(delta.mean(axis=1)-.5*(ini+fin),axis=1)<.25
        nuevo_tramo=delta[m].reshape((-1,3))
        assert m.sum()==4*fila['lados']-4
        total+=int(m.sum())
        # Busca el cilindro contiguo por su aro terminal. El aro anterior comparte
        # triángulos con este y no pertenece a otros objetos del lote.
        existentes=a['Metal']
        centr=np.linalg.norm(existentes-ini,axis=2)
        cap=np.abs(centr-r)<.00001
        adyacentes=existentes[cap.any(axis=1)].reshape((-1,3))
        assert len(np.unique(adyacentes,axis=0))==2*fila['lados']
        # Caja de fábrica en el GLB del paño. La primitiva clara contiene una sola.
        fondo=(base if lado==30 else b)['Mampostería clara'].reshape((-1,3))
        assert len(np.unique(fondo,axis=0))==8
        encaje=contacto(nuevo_tramo,adyacentes)
        apoyo=contacto(nuevo_tramo,fondo)
        v=fin[:2]-ini[:2]
        q1=np.clip((eje-ini[:2])@v/(v@v),0.,1.)
        holgura=np.linalg.norm(ini[:2]+q1*v-eje)-radio-r-.004
        assert min(encaje,apoyo,holgura)>.0005
        controles.append(dict(frente=lado,z_local_m=h,triangulos=int(m.sum()),extremo_previo_m=ini.tolist(),
             extremo_ajustado_m=fin.tolist(),longitud_añadida_m=float(np.linalg.norm(ini-fin)),
             separacion_al_tubo_previa_m=float(np.linalg.norm(ini[:2]-eje)-radio-r),
             separacion_minima_conservadora_tubo_m=float(holgura),
             radio_comun_con_cable_m=encaje,radio_comun_con_muro_m=apoyo))
    assert total==len(delta)
    report=dict(sha_antes=sha(origen),sha_propuesta=sha(nuevo),sha_encuentro=sha(ref),
        triangulos_antes=sum(map(len,a.values())),añadidos=len(delta),retirados=0,
        controles=controles,metodo='Diferencia entre las mallas F y G. Cada remate penetra unos milímetros en la fábrica y se une al cable. Los dos contactos se prueban mediante la esfera mayor inscrita en cada intersección de prismas convexos. La separación a cada bajante se calcula descontando radios y margen de 4 mm.',
        alcance='Los extremos se observan próximos a las bajantes en la vista de 2025. El recorrido exacto y los herrajes de fijación permanecen sin determinar. Los cuatro apéndices limitan los extremos libres en el estudio.')
    guardar(out/'Control_cables.json',report)
    for result in controles:print(result)
if __name__=='__main__':
    tabla()
    control29('G')
