"""Juntas de la banda central de la plaza. Lectura de líneas oscuras en la foto F01.
La detección mide dirección, separación y longitud aparente en las zonas iluminadas.
No da un inventario de piezas, ni una muestra de dimensiones independientes.
"""
from leer import *
from scipy.ndimage import label,find_objects,gaussian_filter
from scipy.spatial import cKDTree
from scipy.signal import find_peaks
def fotogramas(ruta):
    lum=datos_foto(ruta,'castillo').mean(-1)
    return lum[2630:3082,8:1192],(8,2630)
def localizar(im,origen,umbral=22):
    # Evitar el grano de la roca, elegir solo tramos aislados. Y aumenta hacia abajo.
    f=gaussian_filter(im,.65)
    rasgo=gaussian_filter(f,4)-f
    sombra=(rasgo>umbral)&(im<112)
    L,n=label(sombra,structure=np.ones((3,3)))
    q=[]
    for j,(r,c) in enumerate(find_objects(L)):
        a,b=np.nonzero(L[r,c]==j+1)
        if len(a)<20:continue
        pts=np.c_[b+c.start,a+r.start]+origen
        x=pts.mean(axis=0)
        data=pts-x
        ev,vec=np.linalg.eigh((data.T@data)/len(pts))
        if ev[1]<16*ev[0]:continue
        eje=vec[:,1]*np.sign(vec[0,1])
        u=data@eje
        if np.ptp(u)<11 or np.ptp(u)>180:continue
        q.append([x+u.min()*eje,x+u.max()*eje])
    return np.asarray(q)
def convierte(segments,cam,regular=False):
    """Retroproyección contra suelo a 50 cm, o plano liso ajustado en la plaza."""
    p,f,centro,_,_=cam
    val=(segments.reshape((-1,2))+.5)*np.array([960/2386,1242/3086])-centro
    R=Rotation.from_euler('ZYX',[p[3],p[5],p[4]]).as_matrix()
    r=np.c_[val[:,0],np.full(len(val),f),-val[:,1]]@R.T
    assert (r[:,2]<0).all()
    z=79.15
    if regular:
        u,v=np.meshgrid(np.linspace(4,12,33),np.linspace(-9.75,-4.5,23))
        pos=xy(u.ravel(),v.ravel())
        z0=piso(*pos.T)
        H=np.c_[np.ones(len(pos)),pos]
        m=np.linalg.lstsq(H,z0,rcond=None)[0]
    for _ in range(12):
        t=(z-p[2])/r[:,2]
        pt=p[:2]+t[:,None]*r[:,:2]
        z=m[0]+pt@m[1:] if regular else piso(*pt.T)
    return uv(pt).reshape(segments.shape)
def resumen(m):
    return {'n':len(m),'valores':np.round(np.percentile(m,[10,25,50,75,90]),4).tolist()}if len(m)else {'n':0}
def contrastar(seg,cam,regular=False):
    co=convierte(seg,cam,regular)
    delta=co[:,0]-co[:,1]
    largo=np.linalg.norm(delta,axis=1)
    ang=(np.degrees(np.arctan2(delta[:,1],delta[:,0]))+90)%180-90
    pt=co.mean(axis=1)
    def base(a,b):
        return (a<largo)&(largo<b)
    usa=base(.04,.51)&(pt[:,0]>.75)&(pt[:,1]>-9.78)
    rectas=usa&(abs(ang)<20)
    trans=usa&(abs(ang)>70)
    # Las sombras de junta que se solapan en la dirección del banco indican anchura,
    # pero pueden quedar filas ocultas o sombras discontinuas. Se conservan
    # también distancias a posibles dobles y triples, sin forzar módulo alguno.
    def separaciones(M):
        pts=pt[M]
        def evalua(i,idx):
            dis=pts[idx]-pts[i]
            return dis[(abs(dis[:,0])<.045)&(dis[:,1]>.032)&(dis[:,1]<.69),1]
        arbol=cKDTree(pts)
        todo=np.concatenate([evalua(i,l) for i,l in enumerate(arbol.query_ball_tree(arbol,.7))])
        if len(todo)<2:return {}
        x=np.arange(.032,.64,.001)
        y=np.mean(np.exp(-.5*((todo[:,None]-x)/.008)**2),axis=0)
        loc=find_peaks(y,distance=30)[0]
        return dict(n=len(todo),picos_m=np.round(x[loc],3).tolist(),intensidad=np.round(y[loc]/y.max(),3).tolist())
    return dict(n_total=int(sum(usa)),paralelas=resumen(ang[rectas]),longitud=resumen(largo[rectas]),perpendiculares=resumen(largo[trans]),
              distancias=separaciones(rectas))
if __name__=='__main__':
    im,orig=fotogramas(Path(sys.argv[1]))
    for limite in [18,25,32]:
        pts=localizar(im,orig,limite)
        for i,cam in enumerate(F01):
            for r in [False,True]:
                data=contrastar(pts,cam,r)
                print(limite,i,int(r),data['n_total'],data['paralelas']['n'],data['perpendiculares']['n'],data['paralelas']['valores'][2],
                     data['longitud']['valores'][2],data['distancias']['picos_m'][:4],data['distancias']['intensidad'][:4])

