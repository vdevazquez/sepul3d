"""Cubiertas del santuario de Nuestra Señora de la Peña.
Las seis partes originales permanecen en el archivo DGC. Las divisiones
de tejado constituyen hipótesis de estudio y no nuevos inmuebles.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
ruta=Path(__file__).resolve().parent
sys.path.insert(0,str(ruta.parent))
from cuerpos import *
from superficie import separacion,validation
from envolvente import distancia3d
from scipy.optimize import least_squares
from itertools import combinations
from shapely import contains_xy
ids=list(range(428,434))
origen=np.array([-98.21,506.09])
v=np.array([25.53,-3.20])
v/=np.linalg.norm(v)
r=np.array([v,[-v[1],v[0]]])
def aLocal(X):return (np.array(X)[...,:2]-origen)@r.T
def aGlobal(X):return np.array(X)[...,:2]@r+origen
def planta(k):return aLocal(huella(k).exterior.coords)[:-1]
def reparto():
    # Separar en las inflexiones reales de la huella y dos cambios de altura
    # de la nube. El ala del coro se eleva por encima de la galería.
    o=planta(429)
    a=np.array([-.724,4.981])
    b=o[7]+(o[8]-o[7])*.271
    p=planta(433)
    piezas={
       'noroeste':(428,planta(428)),
       'coro':(429,[*o[:4],a,o[35]]),
       'nave':(429,[a,*o[3:8],b,*o[30:36]]),
       'abside':(429,[b,*o[8:31]]),
       'torre':(430,planta(430)),
       'noreste':(431,planta(431)),
       'este':(432,planta(432)),
       'arcada':(433,[p[0],p[1],p[2],p[11]]),
       'portal':(433,[p[2],p[3],p[10],p[11]]),
       'arcos':(433,[p[3],p[4],p[9],p[10]]),
       'capilla':(433,[*p[4:10]])}
    resultado={k:(n,Polygon(x)) for k,(n,x)in piezas.items()}
    for n in ids:
        poligonos=[p for j,p in resultado.values()if n==j]
        assert all(p.is_valid for p in poligonos)
        assert abs(sum(p.area for p in poligonos)-huella(n).area)<1e-6
    return resultado
familias={
 'noroeste':[(.349,-.006,83.118),(-.359,.008,80.978)],
 'coro':[(.403,-.006,86.84),(.002,.395,84.6)],
 'nave':[(-.002,.292,87.97),(-.005,-.271,94.66)],
 'abside':[26.59,11.79,88.02,.428,.415,.434,-.026],
 'torre':[(.295,.010,96.423),(-.001,.297,96.37),(.006,-.34,110.20),(-.358,-.018,110.84)],
 'noreste':[(.022,-.466,89.42),(-.54,-.003,100.)],
 'este':[(-.008,-.545,93.44),(.004,.523,79.72),(-.522,-.004,103.95)],
 'arcada':[(-.012,.417,81.27)],
 'portal':[(.328,.019,81.53),(-.318,.002,88.04),(-.02,.290,83.97)],
 'arcos':[(-.012,.417,81.27)],
 'capilla':[(.42,-.01,76.32),(-.46,-.03,95.162),(-.036,.411,84.033)]}
def ecuacion(k,C,p):
    x,y=p[:,:2].T
    if k=='abside':
        u,v,z,l,s,n,t=C
        return z-np.hypot(l*np.maximum(0,x-u),np.where(y<v,s,n)*(y-v))+t*np.minimum(x-u,0.)
    return (p[:,:2]@C[:,:2].T+C[:,2]).min(axis=1)
def ajustar(k,P):
    familia=np.array(familias[k])
    def f(c):return ecuacion(k,c.reshape(familia.shape),P)-P[:,2]
    h=least_squares(f,familia.ravel(),loss='cauchy',f_scale=.081,x_scale='jac',max_nfev=350)
    assert h.success
    return h.x.reshape(familia.shape)
def montar(k,C,pol):
    cortes=[]
    if k!='abside':
        # Cada intersección se mantiene recta hasta el cambio de plano.
        for A,B in combinations(C,2):
            a,b,c=A-B
            t=np.hypot(a,b)
            if t<1.e-6:continue
            u=np.array([a,b])/t
            p=-c/t*u
            delta=np.array([b,-a])*113./t
            cortes.append(LineString(aGlobal([p-delta,p+delta])))
    else:
        u,v=C[:2]
        cortes=[LineString(aGlobal([(0,v),(60,v)])),LineString(aGlobal([(u,1),(u,30)]))]
        # Las generatrices nacen en el mismo vértice. No se prolongan hacia
        # el oeste para no cortar las dos aguas del presbiterio.
        for a in np.linspace(-np.pi/2,np.pi/2,21)[1:-1]:
            if abs(a)<1.e-6:continue
            cortes.append(LineString(aGlobal([(u,v),(u+40*np.cos(a),v+40*np.sin(a))])))
    area=Polygon(aGlobal(pol.exterior.coords))
    return cubierta(area,lambda xy:ecuacion(k,C,aLocal(xy)),cortes)
def partir(tabla):
    resultado={}
    x=np.column_stack([tabla[k]for k in ('E','N','Z')])*.001
    for i in ids:
        p=huella(i)
        interior=p.buffer(-.2)
        q=x[contains_xy(interior,*x[:,:2].T)]
        j=separacion(i,q)
        Z=np.c_[aLocal(q),q[:,2]]
        resultado[i]=[Z[t]for t in j]
    return resultado
def paño_torre(tabla):
    # Vertical del oeste de la torre. Solo ecos situados al menos 1 m
    # por debajo del tejado. El recercado y las impostas pueden sobresalir.
    def lado(p):
        x,y,z=p.T
        return p[(x<18)&(y>18.35)&(y<25.5)&(z<100)&(z>78.28)]
    t,b,v=map(lado,tabla[430])
    x=np.median(t[:,0])
    def error(p):
        u=p[:,0];D=16.329-(p[:,1]-18.232)*.049/7.718
        return dict(n=len(p),minimo_z=float(p[:,2].min()),maximo_z=float(p[:,2].max()),dgc_m=stats(abs(u-D)),plano_m=stats(abs(u-x)))
    return dict(abscisa_local_u=round(float(x),6),ajuste=error(t),control=error(b),prueba=error(v),
        limites='La sección transversal se mide en U sobre ecos de la cara oeste. El resultado representa el fuste, no el alero ni una rectificación catastral. En las otras tres caras hay menos apoyo. El grosor es de estudio.')
def medir(datos,destino,detalle=False):
    secciones=reparto()
    tabla=partir(datos)
    capa={};g=[];qpre=[];T=[[],[],[]]
    for k,(i,pol) in secciones.items():
        prueba=[A[contains_xy(pol,*A[:,:2].T)]for A in tabla[i]]
        if k in ['arcada','arcos']:
            m=np.concatenate([tabla[433][0][contains_xy(secciones[t][1],*tabla[433][0][:,:2].T)]for t in ('arcada','arcos')])
        else:m=prueba[0]
        C=ajustar(k,m)
        print(k,len(prueba[0]),C.round(4).ravel(),flush=True)
        M=montar(k,C,pol)
        z=70.
        g.append(triangulos(M,z))
        vert=[]
        for j,pp in enumerate(prueba):
            p=np.c_[aGlobal(pp),pp[:,2]]
            e=validation(np.array(M['puntos']),np.array(M['tri']),p)
            assert np.isfinite(e).all()
            T[j].append(e)
            if len(e):
                des=abs(e-abs(pp[:,2]-ecuacion(k,C,pp)))
                if des.max()>.00001:print('interpolación',des.max())
                if j==2:qpre.append(p)
            vert.append(stats(e))
        print(len(M['tri']),vert[1],vert[2])
        capa[k]=dict(dgc=i,coeficientes=C.round(9).tolist(),malla=M,planta=np.asarray(pol.exterior.coords).round(7).tolist(),area_m2=round(pol.area,4),
            ajuste_m=vert[0],control_m=vert[1],prueba_m=vert[2])
    s=[np.concatenate(t)for t in T]
    assert [len(a)for a in s]==[sum(len(q[i])for q in tabla.values())for i in range(3)]
    p=np.concatenate(qpre)
    caras=np.concatenate(g)
    E=distancia3d(caras,p)
    q=np.c_[p,s[2],E]
    assert len(p)==len(E)==len(s[2])
    resumen=dict(inicio=original(p,ids),ajuste=stats(s[0]),control=stats(s[1]),prueba=stats(s[2]),envolvente_de_estudio=stats(E),
                  peor_vertical=q[np.argmax(q[:,3])].round(5).tolist(),peor_envolvente=q[np.argmax(q[:,4])].round(5).tolist())
    print('Total',resumen)
    salida=dict(epsg=25830,origen_local_m=[437250,4572050,900],origen_interno_m=origen.tolist(),ejes=r.round(12).tolist(),
        zona='Santuario de Nuestra Señora de la Peña y cuerpos adosados. Sepúlveda.',ids=ids,area_m2=round(sum(huella(i).area for i in ids),5),
        fuente='DGC INSPIRE Edificios 40227. Vuelo PNOA 2025 según Arte/Villa/Muestras.json. Clase 6 a más de 20 cm del borde de cada parte.',
        limites='Ajuste de planos y una cubierta curva. La identificación de cuerpos es interpretativa y el estudio del tipo de cubierta conoce la sección general. Separación por parte con semilla fija. No se eliminan ecos de fachada de la prueba de cubierta. La envolvente incluye paredes por división, incluso interiores. No hay comprobación de campo.',
        estadistica_m=resumen,torre=paño_torre(tabla),cuerpos=capa)
    escribir(destino/'Cubiertas.json',salida)
    if detalle:np.savetxt(destino/'residuos.txt',np.c_[aLocal(q),q[:,2:]][np.argsort(-q[:,3])],fmt='%.4f')
def localidad(ruta):
    t=leer_muestras(Path(ruta))
    return t[(t['E']>-125000)&(t['E']< -48000)&(t['N']>478000)&(t['N']<548000)]
if __name__=='__main__':
    dst=Path(sys.argv[2]) if len(sys.argv)>2 else ruta
    datos=localidad(sys.argv[1])if '--prueba' not in sys.argv else np.load(sys.argv[1])
    medir(datos[datos['clase']==6],dst,len(sys.argv)>2)

