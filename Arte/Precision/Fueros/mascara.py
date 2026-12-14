"""LF02. Exclusivamente color en el recinto avalado por el contraste de dos épocas."""
from contraste_lateral import *
from scipy.spatial import cKDTree
from scipy.ndimage import minimum_filter1d
ver=eco[:,:2]
# No irradiar desde puntos altos o el entorno de objetos muy oscuros.
elevado=(z>rasante+.28)&(y>-54)&(y<-47.)&(x>8)&(x<21.)
suelo=apoyo&(d<-.16)&(intensidad>2850)&(intensidad<7750)
vol=cKDTree(ver[elevado]);firme=cKDTree(ver[suelo])
def limite(t):
    inicio=np.interp(t,sur[:,0],sur[:,1])
    k=np.arange(.26,5.51,.06)
    a=np.c_[np.full(k.shape,t),inicio-k]
    b=np.mean(muestrear(a),axis=1)
    terreno=(vol.query(a)[0]>.42)&(firme.query(a)[0]<.54)
    util=terreno&(b>148.)&(b<198.)
    good=np.flatnonzero(~util)
    return min(np.min(k[good])-.10 if good.size else k[-1],inicio-np.interp(t,L[:,0],L[:,1]))
def crear():
    # Coincide exactamente con la divergencia entre LF01 y la cara del muro.
    j=next(i for i in range(len(L))if not np.array_equal(sur[i],L[i]))
    origen=sur[j]
    # Se reserva el terreno con observación estable a poniente de las ocupaciones variables.
    t=np.arange(9.25,19.751,.125)
    dt=np.array([limite(ti)for ti in t])
    # Envolvente interior de la zona leída. Deja fuera las puntas estrechas.
    rr=np.min(dt+1.24*abs(t[:,None]-t[None,:]),axis=1)
    rr=minimum_filter1d(rr,size=3)
    cola=np.c_[t,np.interp(t,sur[:,0],sur[:,1])-rr]
    final=np.array([t[-1],np.interp(t[-1],sur[:,0],sur[:,1])])
    # Unir los controles al último punto L anterior al recorte.
    pie=L[(L[:,0]>origen[0])&(L[:,0]<=8.32)]
    # La franja occidental está comprobada hasta el pie. Se lleva el corte suave al tramo dudoso.
    borde=np.vstack([pie[-1],cola,final])
    n=sur[(sur[:,0]>origen[0])&(sur[:,0]<final[0])][::-1]
    pts=np.vstack([origen,pie[:-1],borde,n])
    p=sh.Polygon(pts)
    assert p.is_valid,sh.is_valid_reason(p)
    assert p.exterior.is_ccw
    observacion=sh.contains(p,pt)&apoyo
    assert p.intersection(lfp).area<1.e-7
    pretil=sh.Polygon(np.vstack([L,B[::-1]]))
    assert p.intersection(pretil).area<1.e-6
    assert p.distance(tp)>5.
    haz=datos(observacion)
    datos2=dict(area_m2=red(p.area),exceso_LF01_m2=red(p.intersection(lfp).area),exceso_muro_m2=red(p.intersection(pretil).area),d_T01_m=red(p.distance(tp)),eco=haz,limite_X=red(final[0]),extremo_junto_muro=pie[-1].tolist(),ecos_altos=int((sh.contains(p,pt)&elevado).sum()))
    print(datos2)
    info=dict(id='LF02',tipo='tono_intermedio',puntos=pts.round(8).tolist(),azimut=90,borde_difuso=borde.round(8).tolist(),desvanecer=.55,fuente='Comparación cromática PNOA MA 2023 con intensidad del vuelo de 13/09/2025. Véanse Lateral.json y Contraste_LF02.json. Máscara visual sin relieve, ni juntas atribuidas.',
               estado='Extensión conservadora. Borde difuso solo como límite de conocimiento. Se omiten las ocupaciones cambiantes hacia el sur y la zona oriental bajo sombra.')
    guardar(D/'LF02.json',info);guardar(D/'Contraste_LF02.json',datos2)
    from plano_lateral import visualizar
    visualizar(p)

if __name__=='__main__':crear()
