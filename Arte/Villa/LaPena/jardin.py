"""Indicios de mobiliario de Campo de la Virgen.
Las clases bajas no identifican un objeto. Primero se localizan los elementos
en las fotos 0 y DGC. Se anota después el apoyo altimétrico y su respuesta
infrarroja aparente, sin inferir especies ni asignar fecha al mobiliario.
"""
from ajuste import *
from relieve import evaluar
from shapely import LineString
cierre=[[-6.559,-18.462],[-3.363,-18.485],[-.512,-18.749],[2.824,-18.589],[1.913,-21.41],[1.255,-24.254]]
seto=[[5.924,-26.581],[6.334,-24.789],[7.525,-19.53],[7.962,-18.442],[9.687,-18.447]]
muro=[[12.49,-18.44],[17.31,-18.598],[20.33,-18.585],[24.854,-18.444]]
panel=[[6.826,-22.961],[7.479,-20.879]]
def medidas(sitio,infra):
    q=leer_muestras(Path(sitio))
    I=np.where((q['E']>-116000)&(q['E']< -56000)&(q['N']>466000)&(q['N']<499000))[0]
    q=q[I]
    nir=np.load(infra,mmap_mode='r')[I].astype(float)
    R=q['rgb'][:,0].astype(float)
    componente=(nir-R)/(nir+R+.00001)
    y=np.column_stack([q[k]for k in ('E','N','Z')])*.001
    return np.c_[aLocal(y),y[:,2],componente,q['clase']]
def generar(puntos,infrarrojo,geo,out):
    nube=medidas(puntos,infrarrojo)
    campo=np.load(geo/'Cotas.npy')*.01
    def altura(A):return evaluar(campo,aGlobal(np.array(A)))
    h=nube[:,2]-altura(nube)
    def estudio(p,a,b,ancho):
        if len(p)==1:geo=Point(p[0])
        else:geo=LineString(p)
        m=(h>a)&(h<b)&contains_xy(geo.buffer(ancho),*nube[:,:2].T)
        M=nube[m]
        return dict(n=int(m.sum()),banda_aparente=[a,b],ancho_de_consulta=ancho,apoyo=np.c_[M[:,:2],h[m],M[:,3:]].round(3).tolist(),
            h_m=stats(h[m]),infrarrojo=stats(nube[m,3]) if m.any()else None)
    limites=[]
    def colocar(P,ancho,alto,inferior=None):
        p=np.asarray(P,dtype=float)
        z=altura(p)
        if len(p)==1:geom=Point(p[0]).buffer(ancho,quad_segs=2)
        else:geom=LineString(p).buffer(ancho,cap_style='square',join_style='mitre')
        L=aGlobal(np.array(geom.exterior.coords)[:-1]).round(6).tolist()
        s=dict(puntos=L,alto=alto,Zsuperior=float(round(z.max()+alto,4)))
        if inferior is not None:s['Zinferior']=float(round(z.min()+inferior,4))
        limites.append(s)
        return np.c_[p,z].round(5).tolist()
    def pieza(P,ancho,alto,h0,h1,radio,inf=None):
        return dict(posicion=colocar(P,ancho,alto,inf),apoyo=estudio(P,h0,h1,radio))
    f=dict(baranda=pieza(cierre,.204,1.016,.724,1.122,.38),panel=pieza(panel,.194,2.833,2.45,3.073,.367),
       seto=pieza(seto,.226,.615,.39,.777,.389),seto_largo=pieza(muro,.236,.524,.391,.659,.362),
       atril=pieza([[1.567,-16.407]],.254,.946,.609,.98,.324))
    f['farola_oeste']=pieza([[-.713,-21.615]],.157,4.102,.9,4.37,.392)
    f['farola_este']=pieza([[9.03,-19.088]],.151,4.102,.9,4.37,.392)
    f['papelera']=pieza([[9.691,-18.096]],.212,1.078,.721,1.21,.434)
    d=dict(campos='Cada apoyo registra U, V, altura sobre malla en metros, cociente aparente (NIR-R)/(NIR+R), clase. Procedencia en Muestras.json y Vegetacion/infrarrojo.py.',
       limites='Estudio a partir de las fotos de la plaza y los retornos del vuelo de 2025. Los apoyos se eligieron observando los puntos. Sin independencia estadística. Forma, distancia entre postes, altura y estado actual pendientes. Las farolas y la papelera se sitúan por perspectiva, sin suficientes retornos. En el reverso del panel no se inventa el contenido.',
       objetos=f)
    escribir(out/'Jardin.json',d)
    escribir(out/'Obstaculos.json',leer(ruta/'Limites.json')+limites)
    print({k:v['apoyo']['n']for k,v in f.items()})
if __name__=='__main__':generar(*map(Path,sys.argv[1:5]))
