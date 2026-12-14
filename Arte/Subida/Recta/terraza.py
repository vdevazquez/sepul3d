"""Contraste de la albardilla del jardín y de tres apoyos del lateral de la escalera."""
from base_recta import *
import xml.etree.ElementTree as ET
import zipfile
from shapely.geometry import LineString,Polygon
O=np.array([-56.868,42.0015])
B=np.array([-65.528,64.862])
L=np.linalg.norm(B-O);T=(B-O)/L;N=np.array([T[1],-T[0]])
def comprobar():
    f=Path(os.environ['ZIP_CP'])
    assert sha(f)==PARC['zip_sha256']
    with zipfile.ZipFile(f)as z:
        with z.open(next(v for v in z.namelist()if v.endswith('.cadastralparcel.gml')))as src:
            for _,el in ET.iterparse(src,events=['end']):
                if not el.tag.endswith('}CadastralParcel'):continue
                for pos in el.iterfind('.//{*}exterior//{*}posList'):
                    h=np.fromstring(pos.text,sep=' ').reshape(-1,2)-[437250.,4572050.]
                    p=np.array(PARC['segmento_local'][0])
                    if any(np.linalg.norm(u-B)<.0001 and np.linalg.norm(v-O)<.0001 and np.linalg.norm(w-p)<.0001 for u,v,w in zip(h,h[1:],h[2:])):
                        return True
                el.clear()
    raise ValueError('No se pudo contrastar la linde del templo.')
def situar(w):
    w.q=(w.xy-O)@T;w.r=(w.xy-O)@N
    zref(w)
    return w
def xy(q,r):return O+np.asarray(q)[...,None]*T+np.asarray(r)[...,None]*N
def superior(w):
    sel=(w.q>0.)&(w.q<24.)&(w.r>=-2.40)&(w.r<=-.60)&~w.edif&w.c2
    A=np.c_[np.ones(cta(sel)),w.q[sel],w.r[sel]]
    z=w.zcor[sel]
    sol=least_squares(lambda p:A@p-z,[107.5,.104,0.],loss='soft_l1',f_scale=.025)
    return sol.x,dict(n=len(z),plano=red(sol.x,8),error=errores(sol.fun))
def forma(w,plano):
    q=w.q;r=w.r
    h=w.zcor-(plano[0]+plano[1]*q+plano[2]*r)
    return (q>=0.)&(q<18.)&(abs(r-.12)<.48)&~w.edif&(w.c<=4)&(h>.32)&(h<.91)
def matriz(q,tipo):
    A=np.c_[np.ones(len(q)),q]
    if tipo=='lineal':return A
    if tipo=='parabola':return np.c_[A,(q/18.)**2]
    if tipo=='salto':return np.c_[A,q>11.127]
    if tipo=='quiebro':return np.c_[A,np.maximum(q-11.127,0.)]
    if tipo=='dos':return np.c_[A,q>11.127,np.maximum(q-11.127,0.)]
    raise ValueError(tipo)
def ajustar(t,z,tipo):
    a=matriz(t,tipo)
    return least_squares(lambda p:a@p-z,np.linalg.lstsq(a,z,rcond=None)[0],loss='soft_l1',f_scale=.035).x
def serie(w,plano,tipo):
    i=forma(w,plano)
    t=w.q[i];z=w.zcor[i]
    p=ajustar(t,z,tipo)
    a=matriz(t,tipo)
    salida=[]
    for j in np.unique(np.floor(t)):
        m=np.floor(t)!=j
        salida.extend(a[~m]@ajustar(t[m],z[m],tipo)-z[~m])
    return p,dict(coef=red(p,8),todos=errores(a@p-z),por_metros=errores(np.array(salida)))
def cotejar(w,plano,tipo,p):
    i=forma(w,plano)
    dz=w.zcor-matriz(w.q,tipo)@p
    k=i&(abs(dz)<.105)
    estad=dict(candidatos=cta(i),seleccion=cta(k),clases=grupos(w.c[k]),pasadas=grupos(w.vuelo[k]),ultimo=cta(k&(w.t==w.l)),unico=cta(k&w.solo),
        q=cuant(w.q[k]),r=cuant(w.r[k]),z=cuant(dz[k]),nd=cuant(w.nd[k]),error=errores(dz[i]),ventanas=len(np.unique(np.floor(w.q[k]))),max_hueco=round(float(np.max(np.diff(np.sort(w.q[k])))),4))
    return k,estad
def lateral(w,p):
    s=w.s;e=w.e;z=w.zcor
    dz=z-(p[0]+p[1]*(s-90)+p[2]*e)
    i=w.region(88.8,90.5,-2.65,-1.96)&~w.edif&(w.t==w.l)&(w.c<=4)
    j=i&(dz>.42)&(dz<.90)
    datos=np.c_[s,e,z,dz,w.c,w.l,w.t,w.nd,w.i][j]
    return dict(candidatos=cta(i),consistentes=cta(j),clases=grupos(w.c[j]),columnas='S, E, Z, diferencia sobre plano central, clase, retorno, retornos, índice normalizado de vegetación e intensidad',
       orden=red(datos[np.argsort(datos[:,0])],5))
def altos(w,coef,tipo):
    dz=w.zcor-matriz(w.q,tipo)@coef
    # Fuera de la esquina arbolada y de los metros que quedan sin estudiar hacia el norte.
    i=(w.q>1.)&(w.q<17.5)&(abs(w.r-.12)<.28)&(dz>.46)&(dz<1.10)
    datos=np.c_[w.q,w.r,w.zcor,dz,w.c,w.l,w.t,w.nd,w.i,w.x,w.y][i]
    return red(datos[np.argsort(datos[:,0])],6)
def principal():
    assert comprobar()
    w,v=[situar(Vuelo(k))for k in (25,18)]
    top,ref=superior(w)
    opciones={};curvas={}
    for tipo in ['lineal','parabola','salto','quiebro','dos']:
        curvas[tipo],opciones[tipo]=serie(w,top,tipo)
        print(tipo,opciones[tipo]['por_metros'])
    tipo=min(opciones,key=lambda k:opciones[k]['por_metros']['rms_m'])
    p=curvas[tipo];i,actual=cotejar(w,top,tipo,p);j,anterior=cotejar(v,top,tipo,p)
    print('tipo elegido',tipo,'2025',actual,'2018',anterior)
    l=leer(SAL/'Perfil_recta.json')['ajuste_2025']['coeficientes']
    izq=lateral(w,l);izq18=lateral(v,l)
    print('lateral',izq,izq18)
    med=np.median(w.r[i]);t=np.sort(w.q[i]);lo=t[0];hi=t[-1]
    d=round(float(med),3)
    ancho=float(np.quantile(w.r[i],.95)-np.quantile(w.r[i],.05))
    sem=round(max(.20,min(.28,ancho*.5)),3)
    qt=np.unique(np.r_[np.linspace(lo,hi,int(np.ceil((hi-lo)/.42))+1),11.127])
    z=matriz(qt,tipo)@p
    interior=top[0]+top[1]*qt+top[2]*(d-.6)
    inferior=[];bajo=[];anclas=[]
    for q,r in zip(qt,interior):
        # Observaciones de apoyo en la ladera. Las estaciones no son apoyos independientes.
        e=(abs(w.q-q)<.8)&(w.r>.55)&(w.r<2.1)&(w.t==w.l)&(w.zcor<r-.35)&~w.edif
        franja=w.zcor[e]
        b=suelo(xy([q],[d+.65]))[0]
        if len(franja)>=3:
            altura=np.quantile(franja,.40);anclas.append(int(len(franja)))
        else:
            altura=min(r-.15,b);anclas.append(0)
        bajo.append(altura)
        inferior.append(min(altura-.35,b-.45,r-.7))
    secc=np.c_[qt,xy(qt,d),z,interior,bajo,inferior,anclas]
    # Distancia en planta al itinerario peatonal existente, sin crear un eje de sustitución.
    caminos=leer(S.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
    via=np.array(next(q[2]for q in caminos if q[-1]=='222653974'))
    h=Polygon([xy(lo,d-sem),xy(lo,d+sem),xy(hi,d+sem),xy(hi,d-sem)])
    gap=LineString(via).distance(h)
    b25=altos(w,p,tipo);b18=altos(v,p,tipo)
    print('resaltes',b25,b18,'separación a guía',gap)
    r=entorno()
    r.update(segmento=dict(desde=red(O),hasta=red(B),longitud=round(L,6),direccion=red(T,9),hacia_jardin=red(N,9),
        sha_cp=PARC['zip_sha256'],referencia='Q desde la esquina cercana a la escalera hacia el norte. R positivo hacia el jardín de cota inferior. La recta continúa más allá del recorte.'),
        estado='Interpretación de una línea de coronación. No establece por sí misma el aparejo, el límite de propiedad, el ancho de la obra, los accesos ni el cierre de los extremos.',
        suelo_alto=ref,criterio='Suelo alto, clase 2 a 0,60–2,40 m hacia el templo, Q de 0 a 24 m. Remate posible, R de −0,36 a 0,60 m, Q de 0 a 18 m, clases 1 a 4 entre 32 y 91 cm sobre la extrapolación del suelo alto. Para resumir el apoyo se retienen residuos de menos de 10,5 cm sobre la curva. Las comparaciones conservan también los residuos de todos los candidatos.',
        nota_ajustes='Todos los modelos usan los mismos candidatos de 2025. En salto, quiebro y dos se ensaya un cambio en Q 11,127 m por el resalte. Las comparaciones omiten un metro completo por vez. La elección usa el mínimo error cuadrático medio de esas mismas pruebas.',
        alternativas=opciones,elegida=tipo,apoyo_2025=actual,apoyo_2018=anterior,
        lateral_2025=izq,lateral_2018=izq18,
        picos=dict(campos='Q, R, Z, diferencia sobre la curva, clase, retorno, retornos, NDVI, intensidad, X e Y. Q 1 a 17,5 m, R entre −0,16 y 0,40 y entre 46 cm y 1,10 m sobre remate. Sin filtro de color.',actual=b25,anterior=b18),
        diseño=dict(desplazamiento=d,semiancho=sem,anchura_central_90_pct=round(ancho,4),paso_minimo_a_222653974=round(gap,4),
            apoyo_hacia_jardin=cuant(z-bajo),sobre_terraza=cuant(z-interior),
            columnas='Q, X, Y, Z remate, Z interior, Z exterior, Z cierre inferior del estudio y número de retornos de contraste del pie. Si faltan 3 se usa cuadrícula 50 cm y se registra 0. El zócalo enterrado es un recurso de estudio, no la cimentación.',
            secciones=red(secc,6)))
    escribir('Terraza.json',r)
if __name__=='__main__':principal()
