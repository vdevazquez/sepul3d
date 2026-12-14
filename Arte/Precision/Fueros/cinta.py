"""Recorte visual de la banda observada sobre el firme, al oeste de T01."""
from medir_cinta import *
def eje(ts):
    return np.c_[ts,f(ts)]
X=np.arange(-21.,25.511,.37)
def estimar(tau=7010.,tipo='normal',peso=None,dar=False):
    pts=[medir(0.,p,tipo=tipo,umbral=tau,peso_pts=peso)for p in X]
    valid=np.array([p['maximo']>.12 and .45<p['ancho']<2.08 for p in pts])
    edges=[]
    for lado in ('inferior','superior'):
        V=np.array([p[lado]for p in pts])[valid]
        q=(V[:,0]>-2.5)if lado=='inferior'else np.ones(len(V),dtype=bool)
        V=V[q]
        V=V[np.argsort(V[:,0])]
        if lado=='superior':
            V=V[V[:,0]<25.1]
            V=np.vstack([V,t01['puntos'][-1]])
        # Suavizado de la transición con alternancia de señales, sin fijar una anchura típica.
        edge=UnivariateSpline(V[:,0],V[:,1],s=.10**2*len(V),ext='extrapolate')
        edges.append(edge)
    if dar:return edges,pts,valid
    return edges
def poligono(edges):
    inferior,superior=edges
    # Coincidencia exacta con los límites de T01 en la llegada al Trigo.
    P,Q=np.array(t01['puntos'][-1]),np.array(t01['puntos'][0])
    # Corte medido sobre la diagonal en prolongación de los últimos ecos.
    def inter(t):return (P+t*(Q-P))[1]-inferior((P+t*(Q-P))[0])-.076
    from scipy.optimize import brentq
    a=brentq(inter,0.,1.)
    # Se conserva el enlace sobre la arista de T01 y una precisión de milímetros en JSON.
    R=P+round(a,3)*(Q-P)
    # El límite inferior encuentra la cara del remate. Deja el murete al divergir.
    def d(t):return np.interp(t,L[:,0],L[:,1])-inferior(t)-.076
    rr=brentq(d,-.65,4.6)
    origen=L[0].copy()
    t=np.arange(rr+.03,R[0]-.075,.135)
    u=np.vstack([[rr,inferior(rr)+.076],np.c_[t,inferior(t)+.076],R])
    lo=sh.get_coordinates(sh.LineString(u).simplify(.021))
    inferior=np.vstack((L[L[:,0]<rr],lo))
    t=np.arange(origen[0]-.16,P[0]-.35,.135)
    u=np.vstack([np.c_[t,superior(t)-.068],P])
    superior=sh.get_coordinates(sh.LineString(u).simplify(.021))
    puntos=np.vstack((inferior,superior[::-1]))
    p=sh.Polygon(puntos)
    assert p.is_valid and p.exterior.is_ccw
    return puntos,p,rr
def test(p):
    q=np.linspace(-21,25.2,120)
    c=sh.points(eje(q))
    obs=sh.contains(p,pt)&valid
    x0=sh.buffer(p,1.05)
    neg=sh.contains(x0,pt)&(~obs)&valid
    disc=sh.distance(sh.boundary(p),pt)
    fuera=neg&(disc>.22)&(y>np.interp(x,L[:,0],L[:,1]))
    ls=sh.LineString(eje(q))
    via=sh.LineString(calle)
    solapes={}
    for t in leer(G/'firmes.json')+leer(W/'firme-subida.json'):
        u=p.intersection(sh.Polygon(t['puntos']))
        if not u.is_empty:solapes[t['id']]=[red(u.area),red(u.length)]
    return dict(area_m2=red(p.area),solapes=solapes,interior_eje=int(sh.contains(p,c).sum()),eje_muestreos=len(q),distancia_osm_m=red(p.distance(via)),dentro=stats(intensidad[obs]),fuera=stats(intensidad[fuera]),pulso_interior_superior_6500=red(np.mean(intensidad[obs]>=6500)),pulso_exterior_inferior_6500=red(np.mean(intensidad[fuera]<6500)))
if __name__=='__main__':
    edges,pts,mask=estimar(dar=True)
    xy,p,t=poligono(edges)
    print(t,len(xy),test(p))
    print('y arranque',L[0].round(2),xy[-1].round(2))
    print('últimos',xy[xy[:,0]>24])
