"""Mide qué explica la cuña a la izquierda del fotograma C91. Cifras agregadas, sin incorporar cambios."""
from esquina import *
from pathlib import Path
import shapely as sh
import csv
def bandas(q):
    u,d=ejes(q)
    m=(u>=-2)&(u<.3)&(d>=-1.25)&(d<=1.8)
    def grupo(z0,z1):
        a=m&(q[:,2]>=z0)&(q[:,2]<z1)
        r=q[a]
        clases,tot=np.unique(r[:,3].astype(int),return_counts=True)
        def resumen(v):
            return list(map(float,np.round([np.min(v),np.median(v),np.max(v)],4)))if len(v)else[]
        return dict(n=len(r),clases={str(k):int(j)for k,j in zip(clases,tot)},U=resumen(u[a]),D=resumen(d[a]),Z=resumen(r[:,2]))
    return dict(baja=grupo(74.8,76.6),alta=grupo(77.4,78.1),superior=grupo(78.1,79.5))
def validar(s,v,muestras,reserva,sesgo):
    def resultado(puntos):
        e=superficie(s,puntos)-puntos[:,2]
        err=superficie(v,puntos)-puntos[:,2]
        def res(a):
            return dict(min_med_max_m=np.round([min(a),np.median(a),max(a)],6).tolist(),
                        abs_p50_p90_m=np.round(np.percentile(abs(a),[50,90]),6).tolist())
        return dict(n=len(e),cambian=int(np.count_nonzero(abs(e-err)>.0000001)),vigente=res(e),propuesta=res(err))
    r=reserva.copy()
    r[:,2]+=sesgo
    z=resultado(r)
    return dict(ajuste=resultado(muestras),reserva_2018=z)
def huella(s,v,edificio,eje):
    indices=np.argwhere(s!=v)
    p=np.c_[indices[:,1]-305,305-indices[:,0]]*.5
    u,d=ejes(p)
    c=sh.contains_xy(edificio,*p.T)
    cambio=abs(s-v)[tuple(indices.T)]
    xs=[(i-1,j-1)for i,j in indices]
    celdas=set((i+h,j+k)for i,j in xs for h in [0,1]for k in [0,1])
    areas=[]
    for i,j in sorted(celdas):
        for a,b in [([0,1,0],[0,0,1]),([1,1,0],[0,1,1])]:
            y=i+np.array(a);x=j+np.array(b)
            z=s[y,x]-v[y,x]
            if not z.any():continue
            f=sh.Polygon(np.c_[x-305,305-y]*.5)
            areas.append(f)
    region=sh.union_all(areas)
    # Discretización de la parte exterior de cada triángulo, paso centimétrico.
    a,b,cx,dy=region.bounds
    X,Y=np.meshgrid(np.arange(a+.005,cx,.01),np.arange(b+.005,dy,.01))
    validos=sh.contains_xy(region,X,Y)&~sh.contains_xy(edificio,X,Y)
    XY=np.c_[X[validos],Y[validos]]
    h=superficie(s,XY)-superficie(v,XY)
    U,D=ejes(XY)
    z={}
    for distancia in [0,.10,.25,.5,.75,1,1.5]:
        r=h[D>=distancia]
        z[str(distancia)]=dict(muestras=len(r),maximo_m=round(float(r.max(initial=0)),6),area_sobre_20cm_m2=round(np.count_nonzero(r>.2)/1e4,6))
    return dict(nodos=len(p),interiores_0490=int(c.sum()),reduccion_max_interior_m=round(float(cambio[c].max(initial=0)),6),
                reduccion_max_exterior_m=round(float(cambio[~c].max(initial=0)),6),celdas=len(celdas),triangulos=len(areas),
                superficie_total_m2=round(region.area,6),superficie_fuera_0490_m2=round(region.difference(edificio).area,6),
                distancia_eje_OSM_m=round(float(eje.distance(region)),6),por_distancia_fachada_m=z)
def perfiles(s,v):
    rows=[]
    for U in (-1.0,-.45,.00,.25,.5,.75,1.,1.25,1.5,1.75,2.,2.25,2.5,2.75,3.):
        d=np.arange(-.75,2.0001,.05)
        a=xy(U,d)
        h=superficie(s,a)
        k=superficie(v,a)
        for x,y,g,q in zip(d,a,h,k):
            rows.append([round(U,2),round(float(x),2),round(y[0],6),round(y[1],6),round(g,6),round(q,6),round(q-g,6)])
    with (P/'Secciones.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(['u_m','d_m','x_local_m','y_local_m','ensayo_m','variante_m','cambio_m'])
        w.writerows(rows)
def evaluar():
    pplan=A.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json'
    planta=leer(pplan)[490][1]
    perfil=sh.Polygon(planta[0],planta[1:])
    assert np.allclose(planta[0][7],origen)
    pcalle=A/'Calles/Atributos_OSM.json'
    calle=sh.LineString(next(x['xy']for x in leer(pcalle)['vias']if x['id']==35913295))
    suelo=A/'Nube/suelo2025.json';s=np.array(leer(suelo))
    Q=cargar(Path(sys.argv[1]))
    archivo=np.load(sys.argv[2]);R=limitar(np.stack([archivo[k]for k in 'xyzc'],axis=1))
    V,cambios,ajuste,a,b,reserva=calcular(s,R,Q)
    assert cambios==leer(P/'Nodos_prueba.json')['nodos']
    def bloqueados_dato(q):
        # Incluir la resolución de almacenamiento de la cobertura de 2025.
        return dict(revisados=len(q),cambios_superficie=int(np.count_nonzero(superficie(s,q)!=superficie(V,q))))
    def afectacion(q):
        return dict(original=bloqueados_dato(q),redondeo_cm=bloqueados_dato(np.round(q,2)))
    niveles=R[np.isin(R[:,3],[2,12])]
    otros=leer(Ref/'Nodos_prueba.json')['nodos']
    solape=set((i,j)for i,j,_,_ in cambios)&set((i,j)for i,j,_,_ in otros)
    assert not solape
    perfiles(s,V)
    # Comparación del plano inferido desde distintas pasadas y sin datos de apoyo de 2018.
    def estimar(q):
        u,d=ejes(q)
        def error(x):
            return x[0]+x[1]*u+x[2]*d-q[:,2]
        ajuste=least_squares(error,[75.34,.06,-.02],loss='soft_l1',f_scale=.045).x
        return ajuste
    alternativas=[estimar(q)for q in [a,b,np.vstack([a[:,:3],b[:,:3]])]]
    puntos=np.array([[(j-305)*.5,(305-i)*.5]for i,j,_,_ in cambios])
    u,d=ejes(puntos)
    A_3=np.c_[np.ones(len(u)),u,d]@np.array(alternativas).T
    escalas=np.abs(A_3[:,:2]-A_3[:,2:])
    reg=leer(Ref/'Registro.json')
    ficheros=[pplan,pcalle,suelo,Ref/'Registro.json',Ref/'Contraste.json',Ref/'Nodos_prueba.json',G/'Opticas.json',
              P/'esquina.py',P/'contraste.py',P/'Nodos_prueba.json',P/'Secciones.csv']
    doc=dict(credito=reg['credito'],control=reg['control'],vial='© OpenStreetMap contributors, ODbL. Vía 35913295.',
          catastro='Dirección General del Catastro. Municipio 40227, obra derivada sin valor oficial.',
          origen=origen.tolist(),U=t.round(9).tolist(),D=n.round(9).tolist(),
          lectura='Medidas locales en m. Bandas en U de −2,00 a 0,30 y D de −1,25 a 1,80. Se indican mínimo, mediana y máximo.',
          bandas={'2018':bandas(Q),'2025':bandas(R)},hipotesis=ajuste,
          contraste=validar(s,V,np.vstack([a[:,:3],b[:,:3]]),reserva,ajuste['sesgo_m']),
          apoyos_2025=afectacion(niveles),nodos_comunes_con_otra_prueba_0490=len(solape),
          superficie=huella(s,V,perfil,calle),
          diferencia_max_m_al_usar_solo_una_campana={'2018':round(float(escalas[:,0].max()),6),'2025':round(float(escalas[:,1].max()),6)},
          alcance='Estudio independiente. La geometría activa mantiene la transición pendiente al pie de 0490. Faltan puntos de calle junto al muro.',
          sha256={k.relative_to(A.parent).as_posix():firma(k)for k in ficheros})
    escribir(P/'Contraste.json',doc)
    print(doc['superficie'])
    print(doc['contraste'])
if __name__=='__main__':evaluar()
