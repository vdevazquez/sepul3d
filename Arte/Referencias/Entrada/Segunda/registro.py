"""Compara las dos pasadas de 2018 con el vuelo 2025.
Solo lectura de los archivos de proyecto. Escribe un informe de agregados, sin geometría de producción.
"""
from lectura import *
import shapely as sh
from scipy.spatial import ConvexHull
A=np.array(P[490][1][0][6])
V=leer(raiz.parents[1]/'Calles/Atributos_OSM.json')['vias']
principal=LineString(next(v['xy']for v in V if v['id']==35913295))
ejes=sh.union_all([LineString(v['xy'])for v in V if v['etiquetas'].get('highway')in('primary','secondary','tertiary','residential','pedestrian','service','living_street','unclassified')])
oeste=leer(raiz.parents[1]/'Precision/Fueros/Oeste/Perfil.json')
L=np.array(oeste['calle'])
B=np.array(oeste['exterior'])
Z=np.array(oeste['z_calle'])
R=np.array(oeste['z_remate'])
C=(L+B)/2.
def fechas(q):
    return {'2018-08-15':q[q[:,4]<220.e6],'2018-09-13':q[q[:,4]>220.e6]}
def bloque(xy,dz,tam=3.):
    if not len(dz):return dict(n=0)
    g,i=np.unique(np.floor(xy/tam).astype(int),axis=0,return_inverse=True)
    i=i.ravel()
    ms=np.array([np.median(dz[i==k]) for k in range(len(g))])
    m=np.median(ms)
    rng=np.random.default_rng(490)
    b=np.median(rng.choice(ms,size=(1200,len(ms))),axis=1)
    return dict(n=len(dz),bloques=len(g),mediana_m=red(m),MAD_bloques_m=red(np.median(abs(ms-m))),
        mediana_bootstrap_p025_p975_m=red(np.percentile(b,[2.5,97.5])),
        diferencia_individual_p05_p50_p95_m=percentiles(dz))
def recortar(v):
    d=np.linalg.norm(v[:,:2]-A,axis=1)
    return v[(v[:,3]==2)&(d<78.)]
def pares(q,n,dmax=.30):
    if not len(q) or not len(n):return None
    t=cKDTree(n[:,:2]);d,j=t.query(q[:,:2]);_,k=cKDTree(q[:,:2]).query(n[:,:2])
    m=(k[j]==np.arange(len(j)))&(d<=dmax)
    return q[m],n[j[m]],t
def suelo_robusto(q,n):
    """Se prueba la continuidad local solo con los C2 de 2025, sin recortar por diferencia entre años."""
    v=recortar(q);r=recortar(n)
    a,b,t=pares(v,r)
    dist=np.linalg.norm(a[:,:2]-A,axis=1)
    calle=sh.distance(sh.points(a[:,:2]),ejes)
    fuera=sh.distance(sh.points(a[:,:2]),principal)
    dz=b[:,2]-a[:,2]
    resumen={'todos_70m':bloque(a[dist<70,:2],dz[dist<70])}
    valido=np.zeros(len(a),bool)
    correccion=np.zeros((len(a),3))
    brutos=t.query_ball_point(a[:,:2],1.28)
    for i,ids in enumerate(brutos):
        if len(ids)<8:continue
        xy=r[ids,:2]-a[i,:2]
        # La envolvente convexa debe incluir la muestra antigua. Se excluyen extrapolaciones laterales.
        if np.linalg.matrix_rank(xy)<2 or np.linalg.matrix_rank(xy-xy.mean(axis=0))<2:continue
        if ConvexHull(xy).equations[:,-1].max()>1.e-6:continue
        D=np.c_[np.ones(len(ids)),xy]
        z=r[ids,2]
        f=np.linalg.lstsq(D,z,rcond=None)[0]
        if np.linalg.norm(f[1:])>.25 or np.sqrt(np.mean((D@f-z)**2))>.045:continue
        correccion[i]=[f[0]-a[i,2],*f[1:]]
        valido[i]=True
    ret=[]
    for nombre,mask in [
        ('directos_25m',dist<25),('directos_45m',dist<45),('directos_70m',dist<70),
        ('calzada_25m',(dist<25)&(calle<1.75)),('calzada_45m',(dist<45)&(calle<1.75)),
        ('calzada_70m',(dist<70)&(calle<1.75)),('fueros_70m',(dist<70)&(fuera<2.1)),
        ('sin_fueros_70m',(dist<70)&(calle<1.75)&(fuera>4))]:
        m=valido&mask
        resumen[nombre]=bloque(a[m,:2],correccion[m,0])
        if nombre=='calzada_70m':
            ret=np.column_stack([a[m,:2],correccion[m]])
            if len(ret)>15:
                D=np.c_[np.ones(len(ret)),ret[:,3:]]
                c=least_squares(lambda z:D@z-ret[:,2],[-.08,0.,0.],loss='soft_l1',f_scale=.035)
                resumen['sensibilidad_inclinacion']=dict(z_m=red(c.x[0]),terminos_x_y_m=red(c.x[1:]),condicion=red(np.linalg.cond(D)),
                    uso='Control del efecto del desnivel entre vecinos. No se desplaza la planta.')
                resumen['otras_celdas']={str(l):bloque(ret[:,:2],ret[:,2],l)for l in [2.,4.,6.]}
                resumen['sin_perfil_local']=bloque(a[m,:2],dz[m])
    return resumen,ret
def control_alto(q,n):
    # La coronación no entra en el cálculo de registro. Banda central de 40 cm, clases compatibles.
    # 2018 clasificó como edificio o puente. En 2025 el sistema las marcó como vegetación.
    def muestra(v,clases,dx=.2):
        x=v[:,0]
        y0=np.interp(x,*C.T);z0=np.interp(x,C[:,0],R)
        mask=(x>-65)&(x<-25)&(abs(v[:,1]-y0)<dx)&np.isin(v[:,3],clases)
        return v[mask],z0[mask]
    x,h=muestra(q,[6,17]);y,g=muestra(n,[3,4,5])
    keep=abs(h-x[:,2])<.35
    foot={'banda_2018':dict(n=len(x),cerca=int(sum(keep))), 'banda_2025':dict(n=len(y),cerca=int(sum(abs(g-y[:,2])<.35)))}
    foot['coronacion_2025_menos_2018']=bloque(x[keep,:2],h[keep]-x[keep,2])
    a,b,t=pares(x[keep],y[abs(g-y[:,2])<.35],.38)
    # Se elimina solo la parte de pendiente longitudinal entre los dos impactos con la coronación 2025.
    dz=(b[:,2]-np.interp(b[:,0],C[:,0],R))-(a[:,2]-np.interp(a[:,0],C[:,0],R))
    foot['muestras_mutuas_coronacion']=bloque(a[:,:2],dz)
    return foot
def control_3d(tri,m):
    # El término de inclinación es una prueba de sesgo XY. Los quiebros se alejan al menos 4 cm.
    observaciones=[]
    for xyz in tri:
        poli=Polygon(xyz[:,:2]).buffer(-.04)
        v=m[contains_xy(poli,*m[:,:2].T)]
        if len(v)<3:continue
        b=np.linalg.solve(np.c_[xyz[:,:2],np.ones(3)],xyz[:,2])
        dz=np.c_[v[:,:2],np.ones(len(v))]@b-v[:,2]
        observaciones.extend([[1.,-b[0],-b[1],z]for z in dz])
    obs=np.array(observaciones)
    D=obs[:,:3]
    c=least_squares(lambda b:D@b-obs[:,3],[-.08,0.,0.],loss='soft_l1',f_scale=.045)
    return dict(n=len(D),termino_z_dx_dy_m=red(c.x),residuo=balance(D@c.x-obs[:,3]),
        residuo_solo_z=balance(np.median(obs[:,3])-obs[:,3]),condicion=red(np.linalg.cond(D)))
def cubiertas(q):
    out={}
    for k,c in leer(raiz/'Cubiertas.json')['partes'].items():
        i=int(k);p=Polygon(P[i][1][0])
        m=q[(q[:,3]==6)&contains_xy(p.buffer(-.7),*q[:,:2].T)]
        z=corte_vertical(np.asarray(c['puntos'])[c['tri']],m[:,:2])
        out[k]=bloque(m[:,:2],z-m[:,2])
        out[k]['prueba_3d']=control_3d(np.asarray(c['puntos'])[c['tri']],m)
    return out
def cruce(pts):
    a,k=pts
    d,j=cKDTree(k[:,:2]).query(a[:,:2])
    _,i=cKDTree(a[:,:2]).query(k[:,:2])
    m=(d<1.25)&(i[j]==np.arange(len(j)))
    return bloque(a[m,:2],a[m,2]-k[j[m],2])
def registrar(q,n):
    ref=leer(carpeta/'Contraste.json')
    sal=dict(credito=ref['credito'],control=ref['control'],sentido='Z 2025 menos Z 2018 en metros. Origen en el quiebro F0490-00-006 con F0490-00-005.',
        registro='Vecinos C2 mutuos a 30 cm en XY. Mínimo ocho C2 de 2025 dentro de 1,28 m. Control interior, plano local de pendiente máxima 25 % y RMS de 45 mm. Mediana de medianas por celdas de 3 m.',
        vias='© colaboradores de OpenStreetMap, ODbL 1.0. Bandas a 1,75 m de ejes de vías, salvo Fueros a 2,10 m. No interpreta sus bordes exactos.',
        error='El remuestreo por bloques cuantifica dispersión interna. No cubre cambios del firme, error absoluto, correlación entre celdas ni identificación de objetos.',
        fechas={})
    controles=[]
    for fecha_q,v in fechas(q).items():
        suelo,t=suelo_robusto(v,n)
        if len(t):controles.append(t)
        altos=cubiertas(v)
        delta=np.median([r['prueba_3d']['termino_z_dx_dy_m'][1:]for r in altos.values()],axis=0)
        h=v.copy()
        h[:,:2]+=delta
        alt,_=suelo_robusto(h,n)
        sal['fechas'][fecha_q]=dict(suelo=suelo,pretil=control_alto(v,datos()),cubiertas=altos,
            hipotesis_3d=dict(criterio='Las diferencias Z sobre cada faldón se explican con un desplazamiento XYZ único por casa. Contraste de sensibilidad sin desplazar la referencia oficial.',
                mediana_3_casas_dx_dy_m=red(delta),
                suelo={k:alt[k]for k in ['calzada_25m','calzada_45m','calzada_70m','directos_45m']},
                pretil=control_alto(h,datos())))
    sal['septiembre_menos_agosto_por_control_comun']=cruce(controles)
    return sal
def leerq(args):
    if len(args)!=2:raise SystemExit('Uso: python registro.py ruta_a_436-4572.laz ruta_a_436-4574.laz')
    return np.vstack([cargar(Path(a),f)[0]for a,f in zip(args,['4572','4574'])])
if __name__=='__main__':
    v=registrar(leerq(sys.argv[1:]),n25())
    (carpeta/'Registro.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    for f,j in v['fechas'].items():
        print(f,j['suelo']['calzada_70m'])
