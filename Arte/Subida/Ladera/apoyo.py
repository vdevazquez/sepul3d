"""Ensayo de sección de la tapia derecha de la Subida de El Salvador.
No genera pasos ni muestras de la nube original. Base inclinada y junta de interpretación."""
from nube import *
from numpy.polynomial.legendre import legval,legvander
from shapely.geometry import LineString
REF=leer(S/'Tabicas/Fechas_2018.json')['fechas']
DZ={70:REF['agosto']['1.0']['base'],71:REF['septiembre']['1.0']['base'],7531:0.}
def zref(w):
    if not hasattr(w,'zcor'):
        w.zcor=w.z+np.select([w.vuelo==70,w.vuelo==71],[DZ[70],DZ[71]],0.)
    return w.zcor
def filtro(w,lo=70.,hi=85.8,trans=1.,modo='todos'):
    select=zona(w,-1,lo,hi)&(w.t==w.l)&(-w.v>=2.53-.75*trans)&(-w.v<2.53+.96*trans)
    # Envolvente amplia para detectar el área de búsqueda. No se usan umbrales de NDVI o de intensidad.
    p=w.ht+zref(w)-w.z
    select&=(p>=.68-.36*trans)&(p<=.68+.46*trans)
    if modo=='simples':select&=w.solo
    if modo=='ultimo':select&=w.multi
    if modo=='claros':select&=w.solo&(w.i>=8200)
    if modo=='sin_claros':select&=~(w.solo&(w.i>=8200))
    return select
def eje(p,params):
    h=(p-77.5)/8.
    return legval(h,params)
def basez(p):return 104.02+(p-77.5)*.196
def zmodelo(p,dist,pd,pz,b):
    d=eje(p,pd);c=dist-d
    return basez(p)+eje(p,pz)-b*c*c
def re(w,sol):
    pd,pz,b=sol
    return -w.v-eje(w.p,pd),zref(w)-zmodelo(w.p,-w.v,pd,pz,b)
def mask(w,q,rad=.31,zh=.094):
    dx,dz=re(w,q)
    return (abs(dx)<rad)&(abs(dz)<zh)
def compute(w,q,sel):
    dx,dz=re(w,q)
    k=sel&mask(w,q)
    return dict(candidatos=cta(sel),consistentes=cta(k),sencillos=cta(k&w.solo),claros=cta(k&w.solo&(w.i>=8200)),d=cuant(dx[k]),z=cuant(dz[k]),pendiente_capitel=q[-1],
              ventanas_1m=len(np.unique(w.p[k].astype(int))),extremo=red([w.p[k].min(),w.p[k].max()],4)if k.any()else None,
              vano_m=round(float(np.max(np.diff(np.sort(w.p[k])))),5)if cta(k)>1 else None)
def irls(w,sel,xy=2,z=3,rx=.178,rz=.053,corona=0.):
    p=w.p[sel];s=(p-77.5)/8;d=-w.v[sel];h=zref(w)[sel]-basez(p)
    a=legvander(s,xy);b=legvander(s,z)
    f=lambda x,y,r:np.linalg.lstsq(x*r[:,None],y*r,rcond=1.e-7)[0]
    d0=np.full(len(p),2.50);z0=np.zeros(len(p))
    for j in range(55):
        d1=d-d0;z1=h-z0+corona*d1*d1
        r=1./np.sqrt(1.+(d1*d1/(rx*rx)+z1*z1/(rz*rz))/(1.55**2))
        md=f(a,d,r);mh=f(b,h+corona*d1*d1,r)
        cambio=max(np.max(abs(d0-a@md)),np.max(abs(z0-b@mh)))
        d0=a@md;z0=b@mh
        if cambio<1.e-7:break
    return md,mh,corona
def cota(q,p):return basez(p)+eje(p,q[1])
def modelo(w,i=None):return irls(w,filtro(w)if i is None else i)
from shapely.ops import unary_union
def cand(w,q):
    k=filtro(w)&mask(w,q)
    dx,dz=re(w,q)
    pareados=[]
    for cat in [70,71,7531]:
        idx=k&(w.vuelo==cat)
        if not idx.any():continue
        d=dx[idx];y=w.p[idx];z=dz[idx]
        a,b=np.nonzero(np.triu(abs(y[:,None]-y[None,:])<.27,k=1))
        for i,j in zip(a,b):
            if abs(d[i]-d[j])>.25:pareados.append(abs(d[i]-d[j]))
    return dict(**compute(w,q,filtro(w)),pulsos=len(np.unique(w.k[k])),simple_intensidad=cuant(w.i[k&w.solo]),
                clases={int(i):cta(k&(w.c==i))for i in np.unique(w.c[k])},
                pares_cercanos_en_planta=cuant(pareados),n_pares= len(pareados),variante={str(c):dict(n=cta(k&(w.vuelo==c)),
                    altura_sin_ajustar=cuant((dz-(zref(w)-w.z))[k&(w.vuelo==c)]),
                    ajuste_de_cota_m=DZ[c],altura=cuant(dz[k&(w.vuelo==c)]))for c in np.unique(w.vuelo[k])})
def sensibilidad(w,v,q):
    a=filtro(w);va=filtro(v)
    bloque={}
    def prueba(s,l,kw):
        g=irls(w,s,**kw)
        dy=eje(l,q[0])-eje(l,g[0])
        dz=eje(l,q[1])-eje(l,g[1])
        return dict(ajuste=cta(s),apoyados=cta(mask(w,g)&s),contraste18=cta(va&mask(v,g)),dx=cuant(np.abs(dy)),dz=cuant(np.abs(dz)))
    for j in range(70,86):
        r=a&((w.p<j)|(w.p>=j+1));l=np.linspace(max(j,70.436),min(j+1,85.145),61)
        bloque[j]=prueba(r,l,{})
    modos={}
    l=np.linspace(70.436,85.145,400)
    for modo in ['simples','ultimo','claros','sin_claros']:
        modos[modo]=prueba(filtro(w,modo=modo),l,{})
    for a0 in [.75,.85,1.25,1.50]:
        modos['rango_x'+str(a0)]=prueba(filtro(w,trans=a0),l,{})
    for g,z in [(1,1),(2,2),(3,3),(4,3)]:
        modos['d%d_z%d'%(g,z)]=prueba(a,l,dict(xy=g,z=z))
    for rad,zh in [(.29,.09),(.25,.066),(.30,.10),(.40,.12),(.19,.045)]:
        modos['residuo_%.3f_%.3f'%(rad,zh)]={'apoyados':cta(a&mask(w,q,rad,zh)),'contraste18':cta(va&mask(v,q,rad,zh))}
    c2={}
    dx,dz=re(w,q)
    r=(w.p>=70.436)&(w.p<=85.145)&(w.v<0)&w.c2
    for h in [.18,.19,.20,.22,.23,.24,.25,.26,.27,.28,.29,.30,.33,.35]:
        k=r&(abs(dx)<h);c2[h]=dict(ecos=cta(k),separacion=cuant(dz[k]),sencillos=cta(k&w.solo))
    return dict(ocultar_metro=bloque,variantes=modos,ecos_suelo_bajo_linea=c2)
def propuesta(w,v,q,ancho=.48):
    a=cand(w,q)
    # Limitar a extremos internos de apoyo actual. Se evitan cotas fuera del último eco.
    p0,p1=a['extremo']
    p0=np.ceil(p0*100)/100;p1=np.floor(p1*100)/100
    step=np.linspace(p0,p1,int(np.ceil((p1-p0)/.35))+1)
    def section(p):
        d=eje(p,q[0]);z=cota(q,p)
        e=mundo_m(p,-d)
        q1=mundo_m(p,-d+.5)-mundo_m(p,-d-.5)
        return e,q1,z
    xy,nn,z=section(step)
    h=ancho/2
    izq=xy+h*nn;der=xy-h*nn
    anc=leer(PA/'Firme_estudio.json')[0];ES=Polygon(anc['puntos'])
    ext=Polygon(np.vstack([xy,mundo_m(step,-1.70)[::-1]]))
    ex=ES.union(ext)
    assert ex.geom_type=='Polygon' and ex.is_valid and len(ex.interiors)==0
    ap=dict(anc);ap['puntos']=red(np.array(ex.exterior.coords[:-1]),6)
    ap['estado']+=' El estudio Ladera amplía el pigmento de rampa hasta el eje estimado de la coronación, en la zona comprobada de la derecha, sin tocar rasante ni itinerario.'
    exout=Polygon(ap['puntos'])
    assert exout.is_valid
    base=Polygon(np.vstack([izq,der[::-1]]))
    eje_antes=LineString(EJE)
    pies=suelo(np.vstack([izq,der,xy])).reshape(3,-1)
    secciones=np.column_stack([step,xy,nn,z,pies.min(axis=0)-.16])
    dist=np.array([ES.distance(Point(*a))for a in izq])
    unvestido=exout.difference(ES).difference(base)
    margen=(w.p>=p0)&(w.p<=p1)&w.c2&(w.v<=-1.25)
    dx,dz=re(w,q)
    ds=zref(w)-suelo(mundo_m(w.p,np.full(len(w.p),-1.75)))
    suelo_ext={}
    for k,lo,hi in [('entre_rampa_y_obra',-.975,-h),('tras_tapia',h,1.7),('mas_alla',1.7,3.15)]:
        i=margen&(dx>lo)&(dx<hi)
        suelo_ext[k]=dict(n=cta(i),desnivel_de_calzada=cuant(ds[i]),altura_relativa_al_remate=cuant(dz[i]),solos=cta(i&w.solo),desnivel_solos=cuant(ds[i&w.solo]),intensidad_solos=cuant(w.i[i&w.solo]))
    plano=[]
    for j in range(len(step)-1):
        x=np.array([izq[j],der[j],der[j+1],izq[j+1]])
        h0=secciones[j:j+2,6].min()
        h1=z[j:j+2].max()+.013
        poly=Polygon(x)
        assert poly.is_valid and abs(poly.convex_hull.area-poly.area)<1.e-8
        plano.append(dict(puntos=red(x,6),alto=round(h1-h0,5),Zinferior=round(h0,6),Zsuperior=round(h1,6)))
    assert abs(unary_union([Polygon(x['puntos'])for x in plano]).area-base.area)<4.e-5
    guardar('prismas_ladera.json',plano)
    guardar('ES01_ladera.json',[ap])
    pkreal=recta(xy)
    rampa= eje(step,q[0])-h+PchipInterpolator(ELI[:,0],ELI[:,3])(step)
    return dict(desde=p0,hasta=p1,campos='PK m, este, norte, normal este hacia el camino, normal norte hacia el camino, referencia de la coronación, arranque de cierre enterrado',secciones=red(secciones,7),
            longitud_xy=round(LineString(xy).length,5),desnivel_m=round(z[-1]-z[0],5),longitud_3d=round(dim(np.diff(np.c_[xy,z],axis=0)).sum(),5),
            anchura_estudio_m=ancho,extremos_xyz_utm=red(np.c_[xy[[0,-1]],z[[0,-1]]]+np.array([437250,4572050,900]),4),
            anchura_rampa_hasta_murete_m=cuant(rampa),distancia_a_ES01_m=cuant(dist),rasante_c2=suelo_ext,
            distancia_al_OSM=round(eje_antes.distance(base),5),linea_recta_primera_y_ultima_pk=red(pkreal[[0,-1]],4),superficie_muro_m2=round(base.area,5),
            ES01_anterior_m2=round(ES.area,5),ES01_ladera_m2=round(exout.area,5),descubierto_m2=round(unvestido.area,5),
            cruces_antes=round(ES.intersection(base).area,6),huellas=len(plano),z_relativa_regular=cuant(z-pies[0]))
def ejecutar():
    w,v=datos();q=modelo(w)
    lectura=dict(estado='Ensayo de alineación y coronación. No restaurar trayectos desde esta ficha.',fuente=CREDITO,
    base_geodesica='EPSG 25830. Coordenadas locales respecto de 437250, 4572050 y 900 en metros. S sobre la interpolación de las secciones del pavimento ES01. Desplazamiento positivo a la derecha de quien asciende.',
    referencias=dict(bandas=sha(PA/'Bandas_estudio.json'),firme=sha(PA/'Firme_estudio.json'),suelo=sha(ART/'Nube/suelo2025.json'),registro=sha(S/'Tabicas/Fechas_2018.json')),
    control_fotografico='Pelayo2, 2002, Wikimedia Commons CC BY-SA 3.0, fotografía 30 del estudio de puertas. Uso documental de su descripción exterior. No se ha calcado ni texturizado la fotografía.',
    procedimiento='Se retienen retornos únicos o últimos en la franja de 1,78 a 3,49 m a la derecha de la V y de 0,32 a 1,14 m por encima de rasante a 1,75 m. IRLS de Cauchy conjunto en D y Z. Coordenadas de Legendre en (PK-77,5)/8. Z en metros locales suma 104,02 + 0,196·(PK−77,5) a la serie de Legendre. Tolerancia transversal 0,31 m y vertical 0,094 m. Cuantiles P0/P5/P50/P95/P100.',
    advertencia='La alineación no confirma extremos físicos, continuidad antes o después del ensayo, fábrica exacta, curvatura transversal de remate, especie, ni el estado del jardín. Las observaciones de 2018 se contrastan tras ajustar exclusivamente la cota independiente.',
    coef=serial(q),fit_2025=cand(w,q),test_2018=cand(v,q),robustez=sensibilidad(w,v,q),propuesta=propuesta(w,v,q))
    guardar('Alineacion.json',lectura)
    print('robustez',lectura['robustez']['ecos_suelo_bajo_linea'])
    print('resumen',lectura['fit_2025'],lectura['test_2018'])
    print('control', {k:v for k,v in lectura['propuesta'].items()if k!='secciones'})
if __name__=='__main__':ejecutar()
