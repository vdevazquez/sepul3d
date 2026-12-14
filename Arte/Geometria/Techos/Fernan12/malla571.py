"""Exporta dos ensayos de geometría sobre las huellas y evalúa las diferencias.
Escribe ambas variantes en este directorio, sin modificar el montaje."""
from lectura571 import *
from scipy.spatial import cKDTree
from scipy.interpolate import LinearNDInterpolator
import collections,math
def alero(v=.425,d=.310,o=.278):
    # Paño del testero con reserva mínima para el cuerpo que apoya los canecillos.
    # El borde lateral se detiene antes del inmueble contiguo. No se desplaza la calle.
    sur=recta(testero,v,oriente,d)
    return Polygon([*V[:5],oriente.p(oriente.ancho,d),sur,recta(testero,v,poniente,o),poniente.p(0.,o)])
def alcance(lim):
    legal=[]
    for i,(_,p)in enumerate(cat):
        if i==571:continue
        if abs(p[0][0][0]+33)>85 or abs(p[0][0][1]-81)>85:continue
        f=Polygon(p[0],p[1:])
        if not f.is_valid:f=sh.make_valid(f)
        dist=lim.distance(f)
        if dist<2.1:
            legal.append({'id':i,'dist_m':round(dist,6),'solape_m2':round(lim.intersection(f).area,9)})
    return legal
def pasos_observados(lim):
    # Sensibilidad en la banda pertinente. Los ecos más allá del modelo se conservan como indicio.
    results={}
    for fecha,h in [('2018',n18),('2025',n25)]:
        results[fecha]={}
        for nombre,f in [('testero',testero),('lateral',oriente),('poniente',poniente)]:
            u,v=f.proyectar(h).T
            m=(u>.10)&(u<f.ancho-.10)&(v>0)&(v<1.25)&(h[:,2]>elev_inf)&(h[:,2]<elev_sup)
            dist=sh.distance(sh.points(h[m,:2]),lim)
            results[fecha][nombre]=dict(n=int(m.sum()),d_exterior=q(v[m]),n_fuera=int((dist>.001).sum()),exceso_m=q(dist[dist>.001]))
    return results
def nodos_techo(exterior,model):
    # Un triangulado sirve para el cuerpo y la cubierta. Se fuerzan por subdivisión
    # todos los segmentos en ambos contornos. Cada coordenada XY tiene un índice.
    puntos=[]
    ids={}
    tramos=set()
    anchos=set()
    def guardar_pt(q):
        k=tuple(np.round(q,8))
        if k not in ids:ids[k]=len(puntos);puntos.append(k)
        return ids[k]
    def segmento(i,j):
        if i!=j:tramos.add(tuple(sorted((i,j))))
    lines=unary_union([pol.boundary,exterior.boundary])
    for f in sh.get_parts(lines):
        path=np.asarray(f.coords)
        for a,b in zip(path,path[1:]):
            L=float(np.linalg.norm(b-a))
            if L<.0000001:continue
            n=max(1,math.ceil(L/.64))
            # Unir también las intersecciones de las líneas de cumbrera.
            ts=np.linspace(0,1,n+1).tolist()
            vals=oriente.diseno(np.array([a,b]))@model.planos.T
            for i,j in ((0,1),(1,2),(2,0)):
                e=vals[:,i]-vals[:,j]
                if e[0]*e[1]>=0:continue
                s=e[0]/(e[0]-e[1])
                z=(1-s)*vals[0]+s*vals[1]
                if z[i]-z.min()>.01:continue
                if min(abs(t-s)for t in ts)*L>.12:ts.append(s)
            V1=[guardar_pt((1-s)*a+s*b)for s in sorted(ts)]
            for i,j in zip(V1,V1[1:]):segmento(i,j)
    def en_superficie(c,radio=.16):
        if sh.contains_xy(exterior,c[0],c[1]) and min(np.linalg.norm(np.array(puntos)-c,axis=1))>=radio:
            guardar_pt(c)
    def charnela(i,j):
        A=model.planos[i]-model.planos[j]
        n=np.linalg.norm(A[1:])
        p=-A[0]*A[1:]/n**2
        t=np.array([A[2],-A[1]])/n
        for b in np.arange(-26.,26.,.47):
            uv=p+b*t
            d=model.planos@np.array([1.,*uv])
            if d[i]-d.min()>.013:continue
            en_superficie(oriente.p(*uv),.147)
    for i,j in ((0,1),(1,2),(2,0)):charnela(i,j)
    for f in (testero,oriente,poniente):
        for y in [-.38,-.88,-1.35]:
            for x in np.arange(.16,f.ancho,.51):en_superficie(f.p(x,y),.229)
    for j,v in enumerate(np.arange(-8,1,.645)):
        for u in np.arange(-1+j%2*.361,16,.722):
            en_superficie(oriente.p(u,v),.286)
    for it in range(15):
        pts=np.array(puntos)
        delaunay=Delaunay(pts)
        caras=delaunay.simplices
        lados=set(tuple(sorted((int(i),int(j)))) for tri in caras for i,j in zip(tri,np.roll(tri,-1)))
        faltan=tramos-lados
        if not faltan:break
        for i,j in sorted(faltan):
            assert np.linalg.norm(pts[i]-pts[j])>.00001
            k=guardar_pt((pts[i]+pts[j])*.5)
            tramos.remove((i,j));segmento(i,k);segmento(k,j)
    else:raise ValueError('Un contorno no se ha podido embutir')
    # Las líneas rectas densificadas se guardan con ocho decimales. Descartar
    # las facetas de área menor de 0,05 mm² producidas por sus redondeos.
    ar=pts[caras];delta=ar[:,1:]-ar[:,:1];caras=caras[np.linalg.det(delta)>1.e-7]
    c=pts[caras].mean(1)
    techo=sh.contains_xy(exterior,c[:,0],c[:,1])
    muro=sh.contains_xy(pol,c[:,0],c[:,1])
    if (muro&~techo).any():raise ValueError('El borde del techo deja la pared abierta')
    return pts,caras[techo],caras[muro],delaunay
def capa(xy,tri,z,forma):
    # Cada lado interior tiene dos recorridos opuestos. Los libres se extruyen.
    usados,rev=np.unique(tri.ravel(),return_inverse=True)
    cc=rev.reshape((-1,3))
    xyz=np.c_[xy[usados],z[usados]]
    vertices=xyz[cc]
    n=np.cross(vertices[:,1]-vertices[:,0],vertices[:,2]-vertices[:,0])
    assert (n[:,2]>1.e-8).all(),n[:,2].min()
    area=n[:,2].sum()*.5
    assert abs(area-forma.area)<1.e-6,(area,forma.area)
    incidencias=Counter(tuple(sorted((i,j)))for t in cc for i,j in zip(t,np.roll(t,-1)))
    borde=np.array([(i,j)for t in cc for i,j in zip(t,np.roll(t,-1))if incidencias[tuple(sorted((i,j)))]==1])
    assert max(incidencias.values())==2
    assert len(np.unique(borde[:,0]))==len(borde)
    assert (np.sort(borde[:,0])==np.sort(borde[:,1])).all()
    assert len(xyz)-len(incidencias)+len(cc)==1
    perimetro=np.linalg.norm(xyz[borde[:,0],:2]-xyz[borde[:,1],:2],axis=1).sum()
    assert abs(forma.length-perimetro)<2.e-6,(perimetro,forma.length)
    control=dict(n_vertices=len(xyz),n_caras=len(cc),n_perimetro=len(borde),
                 area_m2=round(float(area),7),perimetro_m=round(float(perimetro),7),
                 delta_area=round(float(area-forma.area),10),delta_perimetro=round(float(perimetro-forma.length),10),
                 cotas=q(xyz[:,2]),caras_m2_min=round(float(n[:,2].min()/2),8),
                 inclinacion_max_deg=round(float(np.degrees(np.arccos((n[:,2]/np.linalg.norm(n,axis=1)).min()))),4))
    return dict(puntos=xyz.round(7).tolist(),tri=cc.tolist(),limite=borde.tolist(),control=control)
def evaluar_malla(delaunay,z,limite,h):
    f=sh.contains_xy(limite,h[:,0],h[:,1])
    dentro=h[f]
    upper=(dentro[:,2]>elev_inf)&(dentro[:,2]<elev_sup)
    obs=dentro[upper]
    pred=LinearNDInterpolator(delaunay,z)(obs[:,:2])
    assert np.isfinite(pred).all()
    inner=sh.contains_xy(pol.buffer(-.33),obs[:,0],obs[:,1])
    dif=pred-obs[:,2]
    return dict(reserva_previa=round(float(v0[1]),5),n_total=len(dentro),n_validos=len(obs),
                z_descartadas_m=np.round(dentro[~upper,2],4).tolist(),clases_descartadas=[int(u)for u in dentro[~upper,3]],
                Q_error_m=q(dif),Q_error_abs_m=q(abs(dif)),Q_error_abs_interiores_m=q(abs(dif[inner])),
                Q_error_abs_borde_m=q(abs(dif[~inner])),Q_error_abs_previo_m=q(abs(v0[1]-obs[:,2])))
def comparar_malla(delaunay,xy,lim):
    out={}
    for modo in ('orden','tesela','transversal'):
        m=reservas(n25,modo)
        err=[[],[]];inner=[[],[]];ext=[[],[]];frente=[[],[]];flanco=[[],[]]
        for j in range(5):
            h=n25[m==j]
            f=sh.contains_xy(lim,h[:,0],h[:,1])&(h[:,2]>elev_inf)&(h[:,2]<elev_sup)
            prueba=h[f]
            zona=sh.contains_xy(pol.buffer(-.33),prueba[:,0],prueba[:,1])
            modelo=Tejado(n25[m!=j])
            v=testero.exterior(prueba)>-.32
            v2=(oriente.exterior(prueba)>-.32)&(oriente.proyectar(prueba)[:,0]<oriente.ancho)
            for vi in (0,1):
                modelo.ajuste=vi==1
                z=modelo.altura(xy)
                z1=LinearNDInterpolator(delaunay,z)(prueba[:,:2])
                e=np.abs(z1-prueba[:,2])
                assert np.isfinite(e).all()
                for arr,tab in [(err,e),(inner,e[zona]),(ext,e[~zona]),(frente,e[v]),(flanco,e[v2])]:
                    arr[vi].extend(tab.tolist())
        out[modo]={k:dict(n=len(r[0]),A=q(r[0]),B=q(r[1]))for k,r in zip(['todo','interior','periferia','testero','flanco'],[err,inner,ext,frente,flanco])}
    return out
def posiciones_canecillos(xy,z,delaunay):
    muestras=[]
    for j in range(9):
        s=.08+(testero.ancho-.16)*j/8
        m=testero.p(s,.41)
        soporte=LinearNDInterpolator(delaunay,z)(m[None,:])[0]
        if not np.isfinite(soporte):raise ValueError('Cabio sin cobertura')
        muestras.append([j,round(s,4),round(float(soporte),5),round(94.565-(float(soporte)-.13),5)])
    return muestras
def main():
    estadisticas=informe_previo()
    model=Tejado(n25)
    forma=alero()
    assert forma.is_valid,sh.is_valid_reason(forma)
    assert pol.difference(forma).area<.000001,pol.difference(forma).area
    estadisticas['vecinos']=alcance(forma)
    estadisticas['alcances']=pasos_observados(forma)
    estadisticas['ajuste']=model.info()
    print('vecinos',estadisticas['vecinos'])
    print('modelo',estadisticas['ajuste'])
    xyz,t,m,delaunay=nodos_techo(forma,model)
    print('tamaño',len(xyz),len(t),len(m))
    for etiqueta in ('A','B'):
        model.ajuste=etiqueta=='B'
        z=model.altura(xyz)
        techo=capa(xyz,t,z,forma)
        pared=capa(xyz,m,z,pol)
        cabios=posiciones_canecillos(xyz,z,delaunay)
        estadisticas[etiqueta]=dict(cubierta=techo['control'],pared=pared['control'],cabios=cabios,
                                   campana25=evaluar_malla(delaunay,z,forma,n25),campana18=evaluar_malla(delaunay,z,forma,n18))
        print(etiqueta,techo['control'])
        print(etiqueta,'cabios',cabios)
        print(etiqueta,'puntos interiores 2025',estadisticas[etiqueta]['campana25']['Q_error_abs_interiores_m'])
        print(etiqueta,'borde 2025',estadisticas[etiqueta]['campana25']['Q_error_abs_borde_m'])
        print(etiqueta,'borde 2018',estadisticas[etiqueta]['campana18']['Q_error_abs_borde_m'])
        # El testero toma la altura de la malla real. UV y módulos decorativos quedan aparte.
        tejas=[]
        paso=(testero.ancho+.32)/31
        for k in range(31):
            s=-.16+paso*(.5+k)
            extremos=np.array([testero.p(s,.424),testero.p(s,-.188)])
            alturas=LinearNDInterpolator(delaunay,z)(extremos)
            if not np.isfinite(alturas).all():
                # En la primera teja se acorta la cola oculta en el flanco que no tiene vuelo.
                extremos[1]=testero.p(s,.01)
                alturas=LinearNDInterpolator(delaunay,z)(extremos)
            assert np.isfinite(alturas).all(),(k,s,extremos,alturas)
            tejas.append(np.c_[extremos,alturas-.022].round(7).tolist())
        proyecto={'estudio':'Provisional. No modifica la parcela ni el paso inferior.',
                  'parte':571,'sustituye_visual':[571],'sobre_parte':[],'version':etiqueta,
                  'base_m':v0[0],'corona_previa_m':v0[1],'grosor_corona_m':.13,
                  'techo':techo,'pared':pared,'canales_de_testero':tejas,
                  'advertencia':'Número y sección de piezas aproximados, observación de soporte y ondas en fotografía exterior. Sin textura de la fuente.'}
        guardar('Malla571_'+etiqueta+'.json',proyecto)
    estadisticas['validacion_funcion']=comparar_reservas(n25,forma)
    estadisticas['validacion_malla']=comparar_malla(delaunay,xyz,forma)
    for k,v in estadisticas['validacion_malla'].items():print(k,v)
    estadisticas['lotes']={k:hash_fichero(here/('Malla571_'+k+'.json'))for k in ('A','B')}
    guardar('Control571.json',estadisticas)
if __name__=='__main__':
    main()

