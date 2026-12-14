"""Campo de la Virgen. Huellas estimadas en la bajada oriental y tres peldaños
de acceso detectados en el umbral. No se toca la huella DGC. Una cadena
independiente ajusta la colisión del zaguán sin abrir el interior de la iglesia.
Las posiciones de ensayo se expresan en U, V, Z. Se entregan en ENU.
"""
from scipy.spatial import Delaunay
import laspy
from ajuste import *
from rampa import *
from scipy.optimize import least_squares
from scipy.special import expit
from relieve import evaluar,L
paso=1.25
def puntos(archivo):
    q=leer_muestras(Path(archivo))
    suelo=q[q['clase']==2]
    vivo=suelo[np.maximum(abs(suelo['E']),abs(suelo['N']))>(L-9)*1000]
    control=np.random.default_rng(140409).random(len(vivo))<.1
    m=(vivo['E']>-117000)&(vivo['E']< -56000)&(vivo['N']>478000)&(vivo['N']<518000)
    a=np.column_stack([vivo[k][m] for k in ('E','N','Z')])*.001
    return a,control[m]
def huellas(c,n=6):
    e,g,t,f,h,o,s=c[:7]
    return np.linspace(e,e+g*(n-1),n),f,h,t,o,s
def nivel(p,c,N=6,suave=.014):
    u,v=p[:,:2].T
    x,f,h,t,o,s=huellas(c,N)
    q=u-t*(v+2.01)
    return f+o*(v+2.01)+s*(q-24.98)-h*np.sum(expit((q[:,None]-x)/suave),1)
def banda(p):
    u,v=p[:,:2].T
    return (u>22.995)&(u<26.95)&(v> -3.985)&(v<-.297)
def resolver(p,N):
    x=p[banda(p)]
    q=np.array([23.956,2.185/(N-1),-.031,75.996,1.016/N,.007,-.047])
    escala=np.array([.185,.08,.115,.06,.021,.028,.063])
    def error(c):
        return np.r_[(nivel(x,c,N,.052)-x[:,2])/.041,(q-c)/escala]
    sol=least_squares(error,q,x_scale='jac',loss='soft_l1',bounds=(q-escala*2.35,q+escala*2.35))
    assert sol.success
    return sol.x

def historico(f):
    assert sha(f)==leer(ruta.parent/'Vegetacion/Historico.json')['files'][1]['sha256']
    d=[]
    with laspy.open(f)as src:
        for buf in src.chunk_iterator(600000):
            x=np.asarray(buf.x)-437250;y=np.asarray(buf.y)-4572050
            m=(abs(x+81)<33)&(abs(y-496)<13)&(np.asarray(buf.withheld)==0)&(np.asarray(buf.classification)==2)
            if not m.any():continue
            d.append(np.c_[x[m],y[m],np.asarray(buf.z)[m]-900])
    return np.concatenate(d)
def localiza(X):return np.c_[aLocal(X),X[:,2]]
def coser(caja,coordenadas,g):
    x0,y0,x1,y1=caja
    p=np.asarray([(x,y)for x in np.arange(x0,x1+.01,paso) for y in np.arange(y0,y1+.01,paso)if x in [x0,x1] or y in [y0,y1]])
    n=len(p)
    p=np.c_[p,evaluar(g,p)]
    uv=np.asarray(coordenadas)
    xy=aGlobal(uv)
    assert (xy[:,0]>x0).all()and(xy[:,0]<x1).all()and(xy[:,1]>y0).all()and(xy[:,1]<y1).all(),(xy.min(0),xy.max(0),caja)
    # Puntos del campo original para evitar tender planos largos al empalmar en el borde.
    af=[]
    K=cKDTree(xy)
    for x in np.arange(x0+.625,x1,.625):
        for y in np.arange(y0+.625,y1,.625):
            if K.query([x,y])[0]>.398:af.append((x,y))
    z=np.where(np.isnan(uv[:,2]),evaluar(g,xy),uv[:,2])
    af=np.array(af)
    ptr=np.vstack([p,np.c_[xy,z],np.c_[af,evaluar(g,af)]])
    ptr=ptr.round(6)
    red=Delaunay(ptr[:,:2])
    tri=red.simplices
    assert len(tri)==2*len(ptr)-n-2
    T=ptr[tri,:2]
    A=np.linalg.det(T[:,1:]-T[:,:1])*.5
    assert A.min()>1.e-6 and abs(A.sum()-(x1-x0)*(y1-y0))<1.e-5
    par=dict(x0=x0,x1=x1,y0=y0,y1=y1,puntos=ptr.tolist(),tri=tri.tolist())
    return par,red
def escalera(c,g,rampa=None,apoyo=None):
    caja=(-77.5,496.25,-68.75,506.25)
    aristas,f,h,t,o,s=huellas(c)
    def a(e,v,z):return e+t*(v+2.01),v,f+o*(v+2.01)+s*(e-24.98)-h*z
    m=[]
    # Dos vértices por contrahuella. La arista de piedra queda 9 mm sobre la malla.
    for v in [-4.477,-4.023,-3.52,-3.02,-2.541,-2.021,-1.441,-.93,-.363,.062,.492]:
        hojas=[(a,b)for i,u in enumerate(aristas) for a,b in [(u-.063,i),(u,i+1)]]
        for e,j in [(23.377,0),(23.707,0)]+hojas+[(26.436,6),(26.871,6)]:
            x,y,z=a(e,v,j)
            if v< -4.11 or v>.141:z=np.nan
            elif e==23.377 or e==26.871:z=np.nan
            m.append([x,y,z-.009])
    piezas=[]
    for i,e in enumerate(aristas):
        l=aristas[i-1]if i else e-.403
        p=[a(x,y,i)for x,y in [(l,-4.039),(e,-4.039),(e,.014),(l,.014)]]
        piezas.append([[round(v,5)for v in q] for q in p])
    if rampa is not None:
        caja=(-80.,480.,-65.,506.25)
        m+=nodos_rampa(rampa,apoyo)
    return coser(caja,m,g),piezas
def entrada(g):
    caja=(-92.5,501.25,-83.75,507.5)
    m=[]
    inicio=.128;huella=.305;z0=76.633
    for u in [7.381,7.85,8.45,8.89,9.197,9.667,10.227,10.84,11.435,11.74,12.19,12.775,13.254]:
        for v,h in [(-.646,None),(-.246,None),(.128,0),(.188,1),(.433,1),(.493,2),(.738,2),(.798,3),(1.091,3),(1.472,3),(1.928,None)]:
            z=z0+h*.141-.01 if h is not None and 7.52<u<13.11 else np.nan
            m.append([u,v,z])
    piezas=[]
    for i,b in enumerate([2.472,1.869,1.343]):
        z=z0+(i+1)*.141
        piezas.append([round(10.318-b,5),round(10.318+b,5),round(inicio+i*huella,4),1.48,round(z,4)])
    return coser(caja,m,g),piezas
def dist(g,par,red,p,filtrar=lambda x:banda(x)):
    q=localiza(p)
    p=p[filtrar(q)]
    if not len(p):return dict(n=0)
    idx=red.find_simplex(p[:,:2])
    assert (idx>=0).all()
    peso=(red.transform[idx,:2]@(p[:,:2]-red.transform[idx,2])[:,:,None])[:,:,0]
    tri=np.asarray(par['puntos'])[red.simplices]
    z=(np.c_[peso,1-peso.sum(axis=1)]*tri[idx,:,2]).sum(axis=1)
    return dict(pre=stats(abs(evaluar(g,p)-p[:,2])),vertical=stats(abs(z-p[:,2])),espacial=stats(distancia3d(tri,p)))
def planta_paso():
    # Retranqueo en el único tramo de acceso. El relieve se valida aparte.
    pt=partes[433][1][0]
    assert len(pt)==12 and abs(planta(433)[10,0]-13.556)<.02
    borde=[[11.586,-.004],[11.586,1.111],[9.059,1.111],[9.059,-.003]]
    cadena=pt[:11]+aGlobal(borde).round(6).tolist()+pt[11:]
    assert Polygon(cadena).is_valid and huella(433).area-2.9<Polygon(cadena).area<huella(433).area-2.6
    return dict(id=433,limite=cadena)
def contornos():
    salida=[]
    def agregar(a,b,c,d,z):
        L=aGlobal([[a,c],[b,c],[b,d],[a,d]]).round(6).tolist()
        salida.append(dict(puntos=L,alto=2,Zsuperior=z))
    for x in [7.432,13.204]:agregar(x-.344,x+.344,-.571,.08,83.809)
    agregar(-5.63,7.166,-.218,.014,76.884)
    agregar(13.513,16.51,-.218,.018,76.884)
    agregar(16.364,25.836,-.249,.013,76.902)
    agregar(25.484,25.946,3.98,5.035,76.729)
    agregar(25.8,26.379,1.223,1.586,75.995)
    return salida
def anillo_bajo(p):
    u,v=p[:,:2].T
    return (u>8.38)&(u<12.15)&(v> -1.6)&(v<.125)
def ejecutar(raw,base,final,antiguo,out):
    out.mkdir(exist_ok=True,parents=True)
    X,k=puntos(raw)
    p=localiza(X)
    d=historico(antiguo)
    C=resolver(p[~k],6);Cf=resolver(p,6)
    g=np.load(base/'Cotas.npy')*.01
    ra=ajustar_rampa(p[~k]);raf=ajustar_rampa(p)
    (e,red),_=escalera(C,g,ra,p[~k])
    (s,h),_=entrada(g)
    f=np.load(final/'Cotas.npy')*.01
    (es,_),piedra=escalera(Cf,f,raf,p)
    (pu,_),gradas=entrada(f)
    ctrl=dict(estado='Medición orientativa. Se estiman seis cambios de nivel a partir de la referencia 22, desde el bordillo alto de piedra clara hasta el pavimento bajo. Se tantearon entre cinco y ocho. Los cuatro puntos reservados del vuelo de 2025 y el de 2017 se examinaron durante el estudio de alternativas. Son contrastes de consistencia. Falta contar y medir los cantos in situ.',
       puerta='Tres escalones por las vistas 21, 36 y 39. La clase 2 alcanza la alineación del Catastro casi a nivel de plaza. Las huellas, la puerta y la altura del umbral son estimadas en el retranqueo. El acceso termina ante la reja.',
       base_entrada_m=stats(p[anillo_bajo(p),2]),apoyo2025=int(banda(p[~k]).sum()),control_2025=dist(g,e,red,X[k]),ref_2017=dist(g,e,red,d),
       puerta_2025=dist(g,s,h,X[k],anillo_bajo),ajuste_completo_2025=dist(f,es,Delaunay(np.asarray(es['puntos'])[:,:2]),X),
       campos_coeficientes=['primera arista U','huella','giro dU/dV','cota alta de referencia','contrahuella','dZ/dV','pendiente de los peldaños'],
       coeficientes=C.round(7).tolist(),final=Cf.round(7).tolist())
    rampa=dict(uso='Dos niveles de pavimento y rampa reconocidos en los perfiles. Encuentro y espesor de los muretes interpretados. El límite derecho de la bajada se prolonga hasta el borde del jardín. Los retornos de 2025 se inspeccionaron al delimitar las zonas. El control es una comprobación interna de consistencia. Cotas respecto a 900 m. Planos en U menos 26, V más 7.',
          planos_en_orden=['alto','rampa','bajo'],ensayo=ra,final=raf,muro=muro(raf),
          rampa2025=dist(g,e,red,X[k],banda_rampa),conjunto2025=dist(g,e,red,X[k],sector),
          rampa2017=dist(g,e,red,d,banda_rampa),conjunto2017=dist(g,e,red,d,sector))
    escribir(out/'Rampa.json',rampa)
    print(json.dumps(rampa,ensure_ascii=False,indent=2))
    escribir(out/'Cotejo_escalones.json',ctrl)
    escribir(out/'Piezas.json',dict(lateral=piedra,portal=gradas))
    escribir(out/'Limites.json',contornos()+limites(raf))
    datos=dict(anillo=planta_paso(),suelos=[es,pu],
       tramos=[dict(origen=origen.tolist(),ejes=r0.tolist(),caja=[u0,v0,u1,v1],normal=n) for r0,u0,v0,u1,v1,n in [(r,23.42,-4.32,26.79,.289,[1,0]),(r,8.62,-.116,11.994,1.163,[0,1])]])
    (out/'Accesos.json').write_text(json.dumps(datos,separators=(',',':'))+'\n',encoding='utf-8')
if __name__=='__main__':ejecutar(*map(Path,sys.argv[1:6]))
