"""Estudio curvo con protección del paso y de los planos.
La nube certifica volúmenes del follaje. La unión a tierra es una interpretación.
"""
from ramas import *
from shapely import distance,points
def preparacion():
    bordo=leer('Formas.json')['Cierre']
    banda=leer('Recinto.json')
    patio=Polygon(banda['bolsa_segregada'])
    tapia=Polygon(banda['cierre_bruto']).buffer(.023)
    bu=unary_union([Polygon(M.huella(i))for i in [506,507]]).buffer(.04)
    xy=[];z=[]
    for i in range(len(bordo['tramos'])):
        xy.extend(np.linspace(*bordo['posiciones'][i:i+2],56,endpoint=False))
        z.extend(np.linspace(*bordo['alto'][i:i+2],56,endpoint=False))
    ck=cKDTree(xy);z=np.array(z)
    def veto(p):
        a=p[...,:2].reshape(-1,2)
        b=p[...,2].ravel()
        i=ck.query(a)[1]
        muro=contains_xy(tapia,*a.T)&(b<z[i]+.031)
        casa=contains_xy(bu,*a.T)
        return (muro|casa).reshape(p.shape[:-1])
    # Máscara a 3 cm de distancias. El extremo de cada lámina queda dentro de una circunferencia.
    m,n=np.meshgrid(np.arange(-36.36,-13.5,.03),np.arange(19.2,29.8,.03))
    g=np.column_stack((m.ravel(),n.ravel()))
    cubre=contains_xy(tapia,*g.T)
    ext=~contains_xy(patio,*g.T)&~cubre
    edificio=contains_xy(bu,*g.T)
    limite=M.suelo(g)+np.where(ext,2.095,.26)
    limite[cubre]=z[ck.query(g[cubre])[1]]+.042
    limite[edificio]=999
    cp=cKDTree(g)
    def libre(p):
        res=[]
        for x,y,z0,r,b,h,grupo,n in p:
            ix=np.array(cp.query_ball_point([x,y],1.3))
            dis=norma(g[ix]-[x,y])
            opciones=[]
            for minimo in np.linspace(b,max(b,h-.206),9):
                peligro=limite[ix]>minimo
                radio=min(1.235,x+35.229,dis[peligro].min(initial=1.30)-.026)
                calidad=min(radio,.816)*min(.85,h-minimo)**.43
                opciones.append((calidad,radio,minimo))
            _,a,best=max(opciones,key=lambda v:v[0])
            assert a>.035,(x,y,a)
            res.append([round(a,4),round(best,4)])
        return np.asarray(res)
    return patio,libre,veto
def sentido(a):return a/np.maximum(norma(a)[...,None],1.e-6)
def arboles():
    data=leer_copas();q=np.asarray(data['copas'])
    patio,libre,veto=preparacion()
    control=libre(q);orden=q[:,6].astype(int)
    p=q[:,:3].copy();p[:,2]=np.maximum(control[:,1]+.06,q[:,5]-.22)
    origen=np.asarray([a['centro_inferido_xyz']for a in leer('Copas/Version/Soportes.json')['grupos']])
    salida=[];objetos=[];faltan=[];certificados=[]
    for j in range(5):
        rng=np.random.default_rng(2025+j)
        eje=origen[j];ids=np.flatnonzero(orden==j)
        f=np.quantile(p[ids,2],.80)
        # Eje en arco corto hasta la mitad de la distribución alta. Los extremos no se desplazan.
        alzada=(f-eje[2])*.63
        cabeza=eje.copy();cabeza[2]+=alzada
        altas=p[ids][p[ids,2]>eje[2]+alzada]
        cabeza[:2]+=(np.median(altas[:,:2],axis=0)-eje[:2])*.44
        ladeo=rng.uniform(-.255,.255,2)
        m=max(3,int(np.ceil(alzada/.56)))
        red=[eje];padres=[-1];peso=[0]
        for k in range(1,m+1):
            t=k/m
            vertice=eje*(1.-t)+t*cabeza+np.r_[np.sin(t*np.pi)*ladeo+rng.uniform(-.041,.041,2),0.]
            red.append(vertice);padres.append(k-1);peso.append(0)
        # El coste combina distancia y cambio de tangente. La horquilla nueva parte de un tramo recto.
        ordenados=ids[np.argsort(norma((p[ids]-cabeza)*[1.16,1.16,.83]))]
        for i in ordenados:
            A=p[i];U=np.asarray(red);B0=U[1:]
            d=norma(B0-A)
            cos=np.sum(sentido(A-B0)*sentido(B0-U[padres[1:]]),axis=1)
            penal=d+np.maximum(0,(B0[:,2]-A[2]-.16))*1.18
            penal+=np.maximum(0,.64-cos)**1.4*.94
            penal+=np.maximum(0,d-.93)*.4
            penal+=veto(np.linspace(B0,A,21,axis=1)).any(axis=1)*100
            indice=int(np.argmin(penal))+1
            if penal[indice-1]>=99:faltan.append(int(i));continue
            red.append(A);padres.append(indice);peso.append(1)
            certificados.append(int(i))
        for k in range(len(red)-1,0,-1):peso[padres[k]]+=peso[k]
        red=np.asarray(red);peso=np.asarray(peso);padres=np.asarray(padres)
        rr=.0112*np.sqrt(np.maximum(1,peso))
        for k in range(1,len(red)):
            if not peso[k]:continue
            i=padres[k];a,b=red[i],red[k]
            gr=rr[k];final=min(gr*.88,gr*.74+.002)
            if k<=m:gr*=1.24 if k==1 else 1.07;final=rr[k]*.94
            largo=norma(b-a);u=sentido(b-a)
            avance=sentido(a-red[padres[i]]) if i>0 else np.array([0.,0.,1.])
            hijos=np.flatnonzero((padres==k)&(peso>0))
            frente=sentido(red[hijos[np.argmax(peso[hijos])]]-b)if len(hijos)else u
            n=1 if gr<.018 or largo<.36 else(2 if gr<.042 else 3)
            a1=a+sentido(avance*.61+u*.58)*largo*.37
            a2=b-sentido(frente*.51+u*.74)*largo*.31
            t=np.linspace(0,1,n+1)[:,None]
            camino=a*(1-t)**3+3*a1*(1-t)**2*t+3*a2*(1-t)*t*t+b*t**3
            if veto(camino).any():camino=np.linspace(a,b,n+1)
            for s in range(n):
                b1=camino[s];b2=camino[s+1]
                radio=gr+(final-gr)*s/n;ultimo=gr+(final-gr)*(s+1)/n
                salida.append([*np.round(b1,4),*np.round(b2,4),round(radio,4),round(ultimo,4)])
        objetos.append(dict(grupo=j,centro_inferido_xyz=eje,radio_max_m=round(float(rr[1]*1.24),4),celdas=len(ids),asignadas=len(red)-1-m))
    a=np.asarray(salida)
    control_eje=np.linspace(a[:,:3],a[:,3:6],32,axis=1)
    cruces=veto(control_eje).any(axis=1)
    assert not cruces.any(),[(i,list(a[i]))for i in np.flatnonzero(cruces)]
    assert len(certificados)+len(faltan)==len(q)
    print('Apoyos, ramas, exclusiones',len(certificados),len(salida),faltan)
    print('Radios seguros',np.quantile(control[:,0],[0,.05,.5,.95,1]),'fracción de límites inferiores elevados',np.mean(control[:,1]>q[:,4]))
    stats=dict(grupos=objetos,segmentos=len(salida),sin_enlace=faltan,conectados=len(certificados),cruces_eje_con_tapia_o_edificio=int(cruces.sum()),
          radios_libres_m=np.quantile(control[:,0],[0,.05,.5,.95,1]).round(4),celdas_con_ajuste_inferior=int((control[:,1]>q[:,4]).sum()),
          metodo='Comprobar el contorno de vegetación a 3 cm. Para cada apoyo, elegir radio y altura mínima con holgura respecto a la cubierta y el remate de la tapia, despejando la calle. Las cinco agrupaciones conservan la envolvente de la nube. El armazón y sus puntos de arranque son interpretativos.')
    return stats,dict(**data,ramas=salida,sin_enlace=faltan,resguardo=control)
if __name__=='__main__':
    a,b=arboles()
    if '--guardar'in sys.argv:
        save('Curva/Soportes.json',a);save('Curva/Ramaje.json',b)
