"""Grupos de clase edificio y controles independientes por parte catastral.
Ejecutar desde Arte/Villa. El índice interior de 20 cm coincide con el hito 06.
"""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent))
from datos import *
from superficie import separacion
from shapely import contains_xy
from scipy.spatial import cKDTree
def regiones():
    usados=dominio()
    usados.update(leer(aqui/'Reservas06.json'))
    fuera=set(leer(casa/'Exterior/Claves.json'))
    total=set(range(len(partes)))-usados
    return sorted(total-fuera),sorted(total&fuera),sorted(usados)
def referencia(origen):
    import laspy
    datos=[]
    for q in leer(casa/'Vegetacion/Historico.json')['files']:
        archivos=[f for f in origen.glob('*.laz')if sha(f)==q['sha256']]
        assert len(archivos)==1
        with laspy.open(archivos[0]) as src:
            for buf in src.chunk_iterator(600000):
                x=np.asarray(buf.x)-437250;y=np.asarray(buf.y)-4572050
                m=(abs(x)<750)&(abs(y)<750)&(np.asarray(buf.withheld)==0)&(np.asarray(buf.classification)==6)
                if m.any():datos.append(np.c_[x[m],y[m],np.asarray(buf.z)[m]-900])
    return np.concatenate(datos)
def por_parte(pts):
    arbol=cKDTree(pts[:,:2])
    def recorte(pol):
        c=pol.centroid.coords[0]
        radio=max(np.linalg.norm(np.asarray(pol.exterior.coords)-c,axis=1))
        ids=np.asarray(arbol.query_ball_point(c,radio+.005),dtype=np.int32)
        interior=pol.buffer(-.2,quad_segs=8,join_style='mitre')
        return pts[ids[contains_xy(interior,pts[ids,0],pts[ids,1])]]
    return recorte
def extraer_muestras(lidar,anterior,out):
    out.mkdir(exist_ok=True,parents=True)
    actual=construir(leer_muestras(lidar))
    antigua=por_parte(referencia(anterior))
    nuevos,bajos,previos=regiones()
    assert [len(q)for q in (nuevos,bajos,previos)]==[584,340,199]
    base={};control={};total=total1=hist=0
    for i in nuevos+bajos:
        p=huella(i)
        m,r,l=actual(p)
        test=antigua(p)
        nube=np.c_[m,r,l] if len(m) else np.empty((0,7))
        base[str(i)]=nube
        control[str(i)]=test
        total+=len(m)
        total1+=len(m) if i in nuevos else 0
        hist+=len(test)
    np.savez(out/'Nuevas.npz',**base)
    np.savez(out/'Anteriores.npz',**control)
    print(total,total1,hist)
if __name__=='__main__':extraer_muestras(*map(Path,sys.argv[1:4]))
