"""Apoyos discretos de recuperación de guardados. No se dibujan ni habilitan un recorrido."""
from barrera import *
from shapely.geometry import LineString
from shapely.ops import unary_union
def sitios():
    reserva=leer('Reserva_estudio.json')
    cierre=Polygon(reserva['reserva_xy'])
    p=leer('../../../../mobiliario_pretil.json')
    previos=[q(M.huella(394)),q(M.huella(396))]+[t['puntos']for t in p if Polygon(t['puntos']).distance(cierre)<7.5]
    vigente=unary_union([Polygon(v)for v in previos])
    terreno=vigente.union(cierre)
    calles=leer('../../../../../../BaseOriginal/Base_Sepulveda/Calles_OSM.json')
    pasos=unary_union([LineString(y[2])for y in calles if y[1]=='steps'])
    base=np.array(reserva['frente_xy'])[[0,-1]]
    axis=base[1]-base[0];longitud=np.linalg.norm(axis);axis/=longitud;n=np.array([axis[1],-axis[0]])
    assert np.dot(n,b[2])>.99999
    def filtros(sitios,r):
        out=[]
        for v,w in sitios:
            t=q(v);p=Point(t);sig=LineString([t,q(v+.48*w)])
            if p.distance(terreno)<r+.065 or sig.distance(terreno)<r+.04:continue
            if sig.distance(pasos)<1.18:continue
            if t not in out:out.append(t)
        return out
    def posibles(r):
        loc=[]
        for separados in (.105,.52,1.09,1.84,2.66):
            for k in range(-3,22):
                p=base[0]+k*.24*axis+(r+separados)*n
                loc.append((p,n))
        for d in (.115,.42):
            for k in range(12):
                p=base[0]-(r+d)*axis+(.25-k*.225)*n
                loc.append((p,n))
        return filtros(loc,r)
    return dict(p=posibles(.275),m=posibles(.57),previos=previos)
if __name__=='__main__':
    s=sitios(); print({k:len(v)for k,v in s.items()})
    if '--guardar'in sys.argv:guardar('Sitios_levante.json',s)
