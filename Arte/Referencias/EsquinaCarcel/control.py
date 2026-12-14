"""Verifica el contacto con el suelo y controla la restitución de los dos aleros y el reloj.
Uso con LAZ original de 437-4573. Alternativa local con el NPZ de puntos en metros de Blender.
"""
from pathlib import Path
import math,numpy as np,sys,json
sys.dont_write_bytecode=True
import observacion as O
from observacion import aqui,geom,leer,cara,xyz,D,P,proyectar,piso
sys.path.insert(0,str(aqui.parent/'Trigo7'))
from geometria_control import triangulos, distancia_superficie, corte_vertical
from esquinas import analizar, rayos, cuerpo
def rango(a):return np.percentile(a,[0,50,95,100]).round(5).tolist()
def archivo(r):
    if r.suffix=='.npz':
        q=np.load(r)
        return np.array([q[k]for k in 'xyz']).T
    import laspy
    rec=[]
    with laspy.open(r)as las:
        for b in las.chunk_iterator(200000):
            x=np.asarray(b.x)-437250;y=np.asarray(b.y)-4572050
            dentro=(x>10)&(x<52)&(y>-40)&(y<-16)
            if np.any(dentro):rec.append(np.c_[x[dentro],y[dentro],np.asarray(b.z)[dentro]-900])
    return np.concatenate(rec)
def foto():
    r=O.resolver(omitido=6)
    nombres,a,c,w=map(np.array,zip(*O.lectura()))
    j=np.arange(len(c))!=6
    xp=proyectar(r[:6],a,r[6],[300,150.5])
    dif=np.linalg.norm(xp-c,axis=1)
    variantes=[O.resolver(f,.25,6)for f in [r[6]*.95,r[6]*1.05]]+[r]
    orientaciones=[]
    for titulo,u,v,d in [('bajante alta',428,50,.17),('bajante a media altura',412,159,.17),('bajante al pie',403,238,.17),('panel alto a izquierda',330,272,.08),('panel alto a derecha',351,232,.08),('segundo panel izquierda',357,253,.08),('segundo panel derecha',391,215,.08),('hueco estrecho inferior',369,222,.05),('hueco estrecho superior',376,202,.05),('elemento bajo alero',370,76,.05),('anclaje de luz',307,236,.15),('farol',324,233,.89)]:
        rr=np.array([O.mundo(f,u,v,d)for f in variantes])
        ss=np.array([O.mundo(f,u+i,v+k,d+dA)for f in variantes for i in [-2,2]for k in [-2,2]for dA in [-.025,.025]])
        orientaciones.append(dict(elemento=titulo,u_z_central_m=rr[-1].round(4).tolist(),margen_min_max_por_prueba_m=np.percentile(ss,[0,100],axis=0).round(4).tolist()))
    def pp(a):return proyectar(r[:6],np.array(a),r[6],[300,150.5])
    def cc(cam,a):return proyectar(cam['pose'],np.array(a),cam['focal_px'],[640,480])
    def contraste(u):
        A=[xyz(4,5,u,.165,z)for z in [87.8,82.57,77.82]]
        dr=pp(A)
        # Componente horizontal del error del tubo a media altura en el original de 2016.
        ferr=[]
        for cam in P['variantes']:
            # El conducto cruza aproximadamente x=3380 en y=1640, sobre la franja de sombra.
            p=cc(cam,A)/.32
            ferr.append(float(abs(3380-np.interp(1640,p[:,1],p[:,0]))*.32))
        return dict(u_m=u,distancia_dron_px=np.linalg.norm(dr-np.array([[428,50],[412,159],[403,238]]),axis=1).round(3).tolist(),
            discrepancia_x_en_2016_px1280=np.array(ferr).round(3).tolist())
    W=[33.98,-32.688,85.927]
    dia=np.array([[W[0]+x,W[1],W[2]+z]for x in [-.3,.3]for z in [-.39,.39]])
    dial=pp(dia)
    en16=cc(P['variantes'][1],dia)
    F=xyz(4,5,.190,.874,81.654)
    L=xyz(4,5,.190,.125,81.224)
    calculo=lambda y,z:float(np.round(np.linalg.norm(y-z),4))
    return dict(creditos='Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. El Pregonero, Reloj de Sol. Proyección propia orientativa. Sin imagen incorporada.',
               pose=r[:6].round(10).tolist(),focal_px=float(r[6]),centro_px=[300,150.5],tamano=[600,301],controles=int(j.sum()),
               residuos_px=rango(dif[j]),exclusion=dict(nombre=nombres[6],discrepancia_px=round(float(dif[6]),4),causa='La rasante del ángulo de España está oculta tras el vuelo. El punto aparente es un extremo dudoso.'),
               posiciones=orientaciones,bajante=[contraste(3.127),contraste(6.33)],canto_reloj=dict(centro_xyz_m=W,ancho_alto_aparente_dron_px=np.ptp(dial,axis=0).round(3).tolist(),
                 centro_dron_px=dial.mean(axis=0).round(4).tolist(),desfase_centro_dron_px=calculo(dial.mean(axis=0),[300,130]),
                 centro_2016_px1280=en16.mean(axis=0).round(4).tolist(),desfase_centro_2016_px1280=calculo(en16.mean(axis=0),[1035.5,432.8])),
              control_farol=dict(centro_y_anclaje_dron_desfase_px=np.linalg.norm(pp([F,L])-[[324,233],[307,236]],axis=1).round(4).tolist(),
                       centro_y_anclaje_2016_desfase_px1280=np.linalg.norm(cc(P['variantes'][1],[F,L])-[[1098,594],[1066,614]],axis=1).round(4).tolist()))
def anterior(k,ext='glb'):
    archivo=k+'.'+ext
    nombre=k+'_ensayo.'+ext
    if k=='Encuentro':
        archivo=aqui/'Anterior'/archivo;nombre=aqui.parent/nombre
    else:
        archivo=geom/'Planeamiento/Control'/archivo;nombre=geom/nombre
    return archivo if archivo.exists()else nombre
def geometricos(nube,cubierta=False,detalle=False,laterales='C'):
    a=O.alero(nube)
    t0,h0=triangulos(anterior('Encuentro'))
    ca,hca=triangulos(anterior('Carcel'))
    cast,h1=triangulos(anterior('Castillo'))
    if cubierta:
        nombre='Esquina_clara' if laterales=='F'else('Esquina_caliza' if detalle else 'Esquina_cubierta')
        ca2,hca2=triangulos(geom/('Planeamiento/Carcel31'+laterales+'.glb'))
        v,hv=triangulos(aqui/(nombre+'.glb'))
        torre='D'if laterales=='E'else laterales
        alt,ha=triangulos(geom/('Planeamiento/Castillo29'+torre+'.glb'))
        hashes={'Encuentro':h0,'Carcel':hca,'Castillo':h1,nombre:hv,'Castillo29'+torre:ha,'Carcel31'+laterales:hca2}
    else:
        v,hv=triangulos(aqui/'Esquina_actual.glb')
        alt,ha=triangulos(geom/'Planeamiento/Castillo29.glb')
        ca2=ca
        hashes=dict(Encuentro=h0,Carcel=hca,Castillo=h1,Esquina_actual=hv,Castillo29=ha)
    assert all(np.isfinite(u).all() for u in [t0,cast,alt,v])
    frente8=lambda a:(np.mean(a[:,:,0],axis=1)>42)&(np.mean(a[:,:,2],axis=1)<86.)
    test=lambda a:a[frente8(a)]
    # La teja de C queda agrupada en otro orden de primitivas. Comparar todas
    # las coordenadas y la orientación de todas las caras sin exigir ese orden.
    from collections import Counter
    def caras(t):
        return Counter(tuple(g.ravel())for g in test(t))
    assert caras(t0)==caras(v), 'Cambió el testero de Trigo 8.'
    areas=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)*.5
    assert min(areas)>1e-10
    A,B=D[4:6]
    brazo=v[~frente8(v)]
    A1=analizar(brazo,A,B,76.875,[(np.linalg.norm(B-A)-.018,87.66),(.018,87.66)],.041)
    juntas=np.concatenate([cuerpo(542),ca2,brazo,alt])
    R1=rayos(juntas,D[3],A,B,87.667)
    R2=rayos(juntas,A,B,D[8],87.680)
    assert max([sum(t['sin_frente']for t in a['control'])for a in [R1,R2]])==0
    f=lambda p:np.asarray(p).round(5).tolist()
    dist=[]
    for m,(i,k)in enumerate([(4,5),(5,8)]):
        Q=np.array([xyz(i,k,*q)for q in a['observacion'][m]['ecos_u_v_z_m']])
        for nom,g,h in [('actual',t0,cast),('variante',v,alt)]:
            p=np.concatenate([g,h,ca if nom=='actual' else ca2])
            # Selección por cubo de interés con un metro de margen, suficiente para los puntos de alero.
            q=p[(p.max(axis=1)>Q.min(axis=0)-1).all(axis=1)&(p.min(axis=1)<Q.max(axis=0)+1).all(axis=1)]
            err=distancia_superficie(q,Q)
            assert max(err)<1.
            high=corte_vertical(q,Q[:,:2])
            dist.append(dict(arista='F0542-00-0'+str(30-m),variante=nom,n=len(Q),distancia_3d_m=rango(err),sin_rayo=int(np.sum(~np.isfinite(high))),error_vertical_m=rango(abs(high-Q[:,2])[np.isfinite(high)])))
    def canal(p,n):
        return np.r_[p+n*.18,87.80]
    A=cara(5,8)
    punto=canal(B,A[2])
    contacto=[]
    for tr in [brazo,alt]:
        vec=tr.reshape((-1,3))
        d=np.linalg.norm(vec-punto,axis=1)
        close=vec[d<.061]
        contacto.append(dict(vertices=int(len(close)),d_minima_al_eje_m=round(float(min(d)),5)))
    # El eje de la aguja está en centro de la sección. Verificarlo en la malla exportada.
    g=math.atan(math.tan(math.radians(.749107))*math.sin(math.radians(41.297188)))
    def punta(s):
        v=.128+s*math.cos(math.radians(49))
        return np.array([33.98-v*math.sin(g),-32.56-v*math.cos(g),85.927+.285-s*math.sin(math.radians(49))])
    ex=punta(0.);ap=punta(.4)
    d=np.linalg.norm(brazo.reshape((-1,3))-ap,axis=1)
    assert np.min(d)<.0017
    return dict(sha256=hashes,triangulos=[len(t0),len(v)],triangulos_testero_8_sin_cambios=len(test(v)),
                alero=a,distancias_alero=dist,franja_inferior=A1,encuentros=[R1,R2],junta_canalon=dict(xyz_m=f(punto),control=contacto),
                aguja=dict(arranque_xyz_m=f(ex),punta_xyz_m=f(ap),longitud_m=round(float(np.linalg.norm(ap-ex)),5),saliente_desde_cara_m=round(float(np.linalg.norm((ap-ex)[:2])),5),desnivel_m=round(float(ex[-1]-ap[-1]),5),distancia_vertice_a_punta_m=round(float(min(d)),6)))
if __name__=='__main__':
    d=dict(convencion='Usar lecturas de mínimo, mediana, percentil 95 y máximo para los estadísticos de cuatro valores. Los márgenes de los puntos son barridos de ±2 px, ±5 % de focal y ±25 mm de profundidad, sin significado probabilístico.',foto=foto(),geometria=geometricos(archivo(Path(sys.argv[1]))))
    (aqui/'Control.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(d['foto']['residuos_px'],d['foto']['bajante'])
    print(d['geometria']['distancias_alero'])
