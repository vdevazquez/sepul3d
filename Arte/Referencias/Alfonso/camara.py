"""Comprobación de la cámara provisional frente al volumen integrado de Alfonso VI 1.
Las marcas son anotaciones locales de la ficha 572. No se guarda ni se muestrea la fotografía.
"""
from contraste import G,Y,T,N,leer,guardar,np,sha,r,res,suelo,D,Rotation,least_squares,proyectar
from union import leer_lote

def mapa(u,z,v=0):
    return np.r_[Y[0]+u*T+v*N,z]
def inicial(f):
    o=mapa(4.25-f/100,76.9,f/50)
    b=mapa(2.98,79.27,0)-o
    b=b/np.linalg.norm(b)
    e=np.cross(b,[0,0,1]);e/=np.linalg.norm(e)
    return np.r_[o,Rotation.from_matrix(np.array([e,np.cross(b,e),b])).as_rotvec()]
def fijar(q,f):
    return dict(posicion=q[:3].tolist(),base=(Rotation.from_rotvec(q[3:]).as_matrix().T@np.diag([1,-1,-1])).tolist(),focal=f,ancho=390,alto=519)
def plano(cam,xy,v=.04):
    # Intersección con el paño teórico a distancia v del borde del edificio en planta.
    ray=np.c_[np.array(xy)-[195,259.5],np.full(len(xy),cam['focal'])]@np.diag([1,-1,-1])@np.array(cam['base']).T
    origen=np.asarray(cam['posicion'])
    t=(v-(origen[:2]-Y[0])@N)/(ray[:,:2]@N)
    X=origen+t[:,None]*ray
    return np.c_[(X[:,:2]-Y[0])@T,X[:,2]]
# Aleros y arranque aproximado. Anchuras y cotas de ensayo en metros.
bordes=np.array([[0,84.185,.095,74,30],[4.4,85.876,.15,240,1],[8.5087,84.10,.23,385,94],[0,75.52,.08,46,469]])
esquinas=np.stack([mapa(*q[:3])for q in bordes])
pies=[[144,304],[190,309],[301,318],[331,322],[153,158],[193,165],[299,186],[329,191]]
dinteles=[[151,214],[192,219],[298,236],[336,241],[156,78],[195,84],[300,107],[331,115]]
def resolver(f):
    def residuo(q):
        cam=fijar(q,f)
        e=proyectar(cam,esquinas)-bordes[:,3:]
        a=plano(cam,pies,.10)[:,1]-np.array([78.48]*4+[81.52]*4)
        b=plano(cam,dinteles,.11)[:,1]-np.array([80.5]*4+[83.43]*4)
        c=plano(cam,[[242,49],[242,381]],.05)
        # Pesos de ajuste en píxeles equivalentes, no incertidumbres instrumentales.
        return np.r_[e.ravel(),a*29,b*20,15*(c[0,0]-c[1,0]),12*(q[2]-suelo(*q[:2])-1.6)]
    fit=least_squares(residuo,inicial(f),loss='soft_l1',f_scale=4)
    return fijar(fit.x,f),fit
def nube_madera(src):
    m=leer_lote(src)['Madera']
    xyz=m['caras']['POSITION'].reshape(-1,3)+m['t']
    xyz=xyz[:,[0,2,1]]*[1,-1,1]
    return xyz
# Cota, ancho, centro, distancia al paño y lecturas de los extremos de la diagonal.
huecos=[
    ('Bajo',76.435,77.48,.747,4.065,.115,[[226,356],[258,408]]),
    ('Balcón corrido · izquierda',78.487,80.452,.895,2.453,.118,[[151,215],[192,306]]),
    ('Balcón corrido · derecha',78.487,80.452,.897,6.032,.118,[[298,235],[333,321]]),
    ('Balcón alto · izquierda',81.536,83.465,.89,2.514,.118,[[157,79],[195,163]]),
    ('Balcón alto · derecha',81.536,83.465,.875,6.067,.118,[[298,110],[330,188]]),
    ('Bajo la cumbrera',84.462,84.912,.445,4.268,.115,[[232,37],[252,61]])]
def extraer(X):
    pts=[];marcas=[]
    for nombre,z,Z,w,u,v,pix in huecos:
        for i,(h,U)in enumerate(((Z,u-w/2),(z,u+w/2))):
            a=mapa(U,h,v);ds=np.linalg.norm(X-a,axis=1)
            assert min(ds)<.002,(nombre,i,min(ds))
            pts.append(X[np.argmin(ds)])
            marcas.append(pix[i])
    return np.array(pts),np.array(marcas)
def ajuste(cam,X,marcas):
    q=proyectar(cam,X)
    e=np.linalg.norm(q-marcas,axis=1)
    desv=[]
    for i,(_,_,_,_,_,v,_)in enumerate(huecos):
        sl=slice(2*i,2*i+2)
        desv.extend(np.linalg.norm(plano(cam,q[sl],v)-plano(cam,marcas[sl],v),axis=1))
    return dict(error_px=res(np.quantile(e,[0,.5,.95,1])),distancia_en_plano_m=res(np.quantile(desv,[0,.5,.95,1])))
def generar():
    glb=G/'Alfonso_ensayo.glb'
    cam=leer(D/'Opticas.json')['Hastial']
    X,p=extraer(nube_madera(glb))
    alt=[]
    for f in (410,460,525,580,620,640,650,660,680,715,760):
        c,fit=resolver(f)
        if f==650:
            err=np.max(abs(proyectar(cam,X)-proyectar(c,X)))
            assert err<.1,err
        ojo=c['posicion']
        alt.append(dict(f_px=f,origen=res(ojo),sobre_rejilla_m=r(ojo[2]-suelo(*ojo[:2])),
            norma_residuo_ponderado=r(np.linalg.norm(fit.fun)),**ajuste(c,X,p)))
    m=proyectar(cam,X)
    puntos=[]
    for i,t in enumerate(huecos):
        sl=slice(2*i,2*i+2)
        puntos.append(dict(id=t[0],local_m=res(X[sl]),anotacion_px=p[sl].tolist(),proyeccion_px=res(m[sl]),error_px=res(np.linalg.norm(p[sl]-m[sl],axis=1))))
    control=leer(D/'Contraste.json')['camara']['control_hastial']
    return dict(catalogo='PECH de Sepúlveda, ficha 572, pp. 414–415. Cámara sin calibración real, fecha de la toma pendiente.',
        sha256_fichero_jpeg_consultado='7622c546ff781da1885607010962744294cf70f6560523702ae5814fb1ff69d6',sha256_modelo=sha(glb),
        rasgos='Doce extremos diagonales, algunas marcas intervinieron en el ajuste. Se cotejan vértices reales del fondo del vano en la primitiva Madera. No se certifica el estado actual.',
        criterio='Mínimo, mediana, P95 y máximo. Las distancias en plano indican la sensibilidad del control fotográfico al modelo de cámara y a la profundidad asumida. No equivalen a precisión topográfica.',
        foco='Centro (195, 259,5), píxeles cuadrados, sin distorsión. Se conserva la prueba a 650 px.',
        camara=cam,control_extra_farol_px=r(np.linalg.norm(np.array(control['centro_proyectado_px'])-[16,199])),repeticion_desvio_maximo_px=r(err),
        lectura=ajuste(cam,X,p),anotaciones=puntos,sensibilidad=alt)
if __name__=='__main__':guardar(D/'Ajuste.json',generar())
