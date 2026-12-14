"""Cotejo del zócalo de levante, sin extender una altura a lo que oculta el paramento."""
from control import *
from lateral import restituir
# Pie visible de fábrica a partir del extremo norte de la escalera. Se interrumpe allí
# donde el pavimento, el primer fuste y las hierbas ocultan el encuentro en ambas tomas.
# Las ventanas son aproximaciones a 960 px de ancho para extraer el perfil original.
VENTANAS={
 25:[(394,655),(410,654),(418,654),(426,654),(442,656),(450,656),(458,656),(466,658),(474,659),
     (522,662),(538,662),(554,662),(562,663),(586,667),(610,667),(636,667)],
 28:[(366,625),(374,625),(382,625),(390,625),(398,626),(406,626),(414,626),(422,626),(430,627),
     (470,625),(486,625),(494,627),(510,628),(526,629),(542,628),(558,628)]
}
def muestras():
    # Intersección de los planos meridionales del ábside con las secciones normales a e.
    a=np.array(G[394].exterior.coords)[-2:-9:-1]
    e=np.round(np.arange(1.2,6.201,.10),2)
    return np.c_[np.interp(e,a[:,1],a[:,0]),e]
def verificar(sez,c,v):
    s,e,z=sez.T;x,y=c.proyectar(sez).T
    p,r=np.array(v).T
    return np.where((x>=p.min())&(x<=p.max()),y-np.interp(x,p,r),np.nan)
def resolver(v,p,s,e,offset=0.):
    c=restituir(p,v)
    # Primer tramo hasta la pilastra meridional y segundo tramo hasta la siguiente.
    i=np.array(VENTANAS[p][:9]);j=np.array(VENTANAS[p][9:])
    z=np.full(len(s),108.75)
    kp=s+offset
    for _ in range(4):
        puntos=np.c_[kp,e,z];x,y=c.proyectar(puntos).T
        dh=c.proyectar(puntos+np.array([0,0,.02]))[:,1]-y
        xt,yt=np.array(VENTANAS[p]).T
        z-=(y-np.interp(x,xt,yt))*.02/dh
    mask=((x>=i[0,0])&(x<=i[-1,0]))|((x>=j[0,0])&(x<=j[-1,0]))
    return np.where(mask,z,np.nan),x
def calcular(a,ps):
    s,e=ps.T
    V={}
    for nombre,v in a.items():
        V[nombre]={}
        for p in [25,28]:
            z,x=resolver(v,p,s,e)
            V[nombre][p]=z
    return V
if __name__=='__main__':
    ps=muestras()
    orig=M.suelo(xy(ps))
    a=leer('../OpticaPuertas/Ajustes.json')['E']
    V=calcular(a,ps)
    for k,(s,e)in enumerate(ps):
        zs=np.array([[r[25][k],r[28][k]]for r in V.values()]);n=np.sum(~np.isnan(zs),axis=0); n20=(n>=5).all()
        if n20: print('%.2f / %.2f'%(s,e),n.tolist(),np.round(np.nanmedian(zs,0),3), np.round(np.nanquantile(zs,[0,1]),3),'actual %.3f'%orig[k])
