"""Primer contraste de la prolongación hacia Poniente. Sin productos de juego."""
import sys
from pathlib import Path
D1=Path(__file__).resolve().parent
sys.path.insert(0,str(D1.parent))
from base import *
via=np.asarray(vias['35913295'][2][-31:])
vial=sh.LineString(via)
alineacion=np.asarray(next(t for t in leer(A/'Calles/Atributos_OSM.json')['vias']if t['id']==958658351)['xy'])
traza=sh.LineString(alineacion)
huellas={k:sh.Polygon(parts[k][1][0])for k in range(488,494)}
def extraer(ruta,tile):
    import laspy
    ficha=next(q for q in leer(D.parent/'Teselas_2025.json')if ('437-'+tile) in q['nombre'])
    laz=ruta/ficha['nombre']
    if not laz.is_file():laz=ruta/('PNOA_2025_437_'+tile+'.laz')
    assert sha(laz)==ficha['sha256']
    l=laspy.read(laz)
    x=np.asarray(l.x)-437250
    y=np.asarray(l.y)-4572050
    z=np.asarray(l.z)-900
    m=(x>=-232.)&(x<=-5)&(y>=-138.)&(y<=-20)&~np.asarray(l.withheld,dtype=bool)
    a=sh.points(x[m],y[m])
    i=np.flatnonzero(m)[(sh.distance(a,vial)<13.)|(sh.distance(a,sh.union_all(list(huellas.values())))<.8)]
    return dict(x=x[i].astype(np.float32),y=y[i].astype(np.float32),z=z[i].astype(np.float32),
        c=np.asarray(l.classification)[i],i=np.asarray(l.intensity)[i],r=np.asarray(l.red)[i],g=np.asarray(l.green)[i],b=np.asarray(l.blue)[i],
        ang=np.asarray(l.scan_angle)[i],ret=np.asarray(l.return_number)[i],tot=np.asarray(l.number_of_returns)[i])
if __name__=='__main__':
    cortes=[extraer(Path(sys.argv[1]),k)for k in ['4572','4573']]
    comb={k:np.r_[cortes[0][k],cortes[1][k]]for k in cortes[0]}
    np.savez_compressed(D1/'Observaciones.npz',**comb)
    print(len(comb['x']),sha(D1/'Observaciones.npz'))
def leerobs():
    o=np.load(D1/'Observaciones.npz')
    return [np.round(o[k].astype(float),3)for k in ('x','y','z','c','i','r','g','b')]
