"""Desdoblar la rampa y el patio inferior al este del Campo de la Virgen.
Se conserva el desnivel en la arista del muro. No se rectifica toda la plaza.
U, V, Z en metros relativos. El ajuste toma retornos de suelo de un solo vuelo.
"""
from ajuste import *
from scipy.special import expit
def plano(p,f):
    return f[0]+(p[...,0]-26.)*f[1]+(p[...,1]+7.)*f[2]
def linea(v,t):return t[0]+t[1]*(v+12.)
def combinar(p,c):
    u,v=p[:,:2].T
    # Plano central, con meseta en la plaza y entrega al patio en la parte baja.
    z=np.minimum(plano(p,c[0]),plano(p,c[1]))
    return z,plano(p,c[2])
def sector(p):
    u,v=p[:,:2].T
    return (u>24.88)&(u<31.45)&(v> -18.03)&(v< -4.376)
def banda_rampa(p):
    u,v=p[:,:2].T
    return sector(p)&(u<28.118)&(v>-10.25)
def ajustar_rampa(p):
    P=p[sector(p)]
    x,y,z=P.T
    ini=np.array([[75.98,-.015,.002],[75.41,-.029,-.186],[74.73,-.051,.042]])
    # Lectura preliminar de los dos pavimentos. Se mantienen los retornos
    # cercanos a las aristas para el control completo de la malla.
    mg=[(x<28.21)&(y< -10.51),(x<28.27)&(y< -4.71)&(y> -9.379),x>29.36]
    def estima(i):
        Q=P[mg[i]]
        sol=least_squares(lambda f:plano(Q,f)-Q[:,2],ini[i],loss='cauchy',f_scale=.036)
        assert sol.success
        return sol.x
    C=np.asarray([estima(i)for i in range(3)])
    # La clasificación cerca del quiebro se suaviza sobre una banda de 6 cm.
    # No se asigna a la misma altura a los retornos a uno y otro lado.
    a,b=combinar(P,C)
    M=(x>27.55)&(x<29.52)&((a-b)>.34)
    def error(t):
        h=b+(a-b)*expit((linea(y,t)-x)/.061)
        return np.r_[(h[M]-z[M])/.093,(t-[28.677,.058])/[.26,.027]]
    sol=least_squares(error,[28.677,.058],loss='soft_l1')
    assert sol.success
    return dict(planos=C.round(8).tolist(),arista=sol.x.round(8).tolist(),puntos=[int(m.sum())for m in mg],apoyo_arista=int(M.sum()),
        longitudinal_pct=round(float(-100*C[1,2]),2),transversal_pct=round(float(100*C[1,1]),2))
def nodos_rampa(aj,p):
    f=aj['planos'];t=aj['arista']
    def hi(u,v):return min(plano(np.array([u,v]),h)for h in f[:2])
    def lo(u,v):return plano(np.array([u,v]),f[2])
    # La prolongación real del perfil se abre en abanico al pie y en la
    # incorporación superior. Se estima el residuo del plano con retornos de
    # su propio nivel, excluyendo el patio, el rebaje y el murete.
    A=p[(p[:,0]>24.71)&(p[:,0]<28.19)&(p[:,1]>-10.83)&(p[:,1]<-4.219)]
    residuos=A[:,2]-combinar(A,f)[0]
    def correccion(x,y):
        if x>28.265 or x<24.69 or y> -4.311 or y< -10.884:return 0
        W=np.exp(-.5*((A[:,0]-x)**2+(A[:,1]-y)**2)/.417**2)
        return float(W@residuos)/(.157+W.sum())
    m=[]
    # El muro se coloca dentro de la banda de 6 cm entre niveles, con los
    # bordes de la rampa tomados de las interrupciones del barrido y la ortofoto.
    for y in [-3.23,-3.96,-4.318,-4.74,-5.22,-5.82,-6.41,-6.98,-7.56,-8.13,-8.7,-9.31,-9.83,-10.31,-10.96,
              -11.59,-12.225,-12.85,-13.47,-14.12,-14.75,-15.354,-15.94,-16.55,-17.17,-17.79,-18.445,-19.05,-19.747]:
        w=linea(y,t)
        for x in [24.77,25.15,25.61,26.171,26.75,27.283,27.78,w-.348,w-.026,w+.037,w+.432,w+.923,w+1.528,w+2.036]:
            if y> -4.7 and x<27.18:continue
            if y< -8.13 and x<26.75 and y< -10.3:continue
            if x==27.78 and w<28.43:continue
            z=hi(x,y)+correccion(x,y)if x<w else lo(x,y)
            if y>-4.318:z=np.nan
            if y< -19.2 or x>w+1.95:z=np.nan
            m.append([x,y,z])
        if -9.32<y<=-4.74:
            # Franja intermedia visible en la toma del ábside. No se identifica
            # el uso del rebaje contiguo a la rampa.
            m.extend([[22.533,y,np.nan],[23.36,y,np.nan],[24.019,y,np.nan],
              [24.456,y,max(75.791,min(75.97,hi(24.456,y)))]])
    return m
def muro(aj):
    t=aj['arista'];f=aj['planos']
    def extremo(y):
        x=linea(y,t)
        alto=min(plano(np.array([x,y]),h)for h in f[:2])
        bajo=plano(np.array([x,y]),f[2])
        return [round(x,6),y,round(alto,6),round(bajo,6)]
    return [extremo(y)for y in [-4.448,-5.39,-6.349,-7.314,-8.384,-9.446,-10.471,-12.586,-14.52,-16.455,-18.24]]
def limites(aj):
    a,b=muro(aj)[0],muro(aj)[-1]
    izq=[[a[0]-.173,a[1]],[b[0]-.173,b[1]],[b[0]+.13,b[1]],[a[0]+.13,a[1]]]
    cen=[[24.357,-4.283],[24.323,-8.295],[24.783,-8.295],[24.669,-4.283]]
    fin=[[23.68,-4.052],[23.68,-4.224],[26.668,-4.224],[26.668,-4.052]]
    return [dict(puntos=aGlobal(l).round(6).tolist(),alto=2,Zsuperior=z)for l,z in [(izq,76.117),(cen,76.015),(fin,76.042)]]

