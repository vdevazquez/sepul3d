"""Recorte local fuera del proyecto para verificar los frentes visibles del fondo."""
from pathlib import Path
import hashlib,sys,json,numpy as np,laspy
base=Path(__file__).resolve().parent
def lectura(path):
    info=next(a for a in json.loads((base.parents[2]/'Precision/Teselas_2025.json').read_text())if '437-4572' in a['nombre'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256']
    bloques=[]
    with laspy.open(path)as fich:
        for d in fich.chunk_iterator(1_000_000):
            x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
            m=(x>=-170)&(x<=178)&(y>=-312)&(y<=-50)
            bloques.append(np.column_stack([x[m],y[m],z[m]]+[np.asarray(a)[m] for a in (d.classification,d.intensity,d.point_source_id,d.gps_time,d.red,d.green,d.blue)]))
    return np.vstack(bloques)
if __name__=='__main__':np.save(sys.argv[2],lectura(Path(sys.argv[1])))
