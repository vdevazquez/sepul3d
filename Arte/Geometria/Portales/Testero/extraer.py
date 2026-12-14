"""Recorta localmente las observaciones de la testera de Trigo 2, manteniendo atributos de pulso."""
import hashlib,numpy as np,laspy,sys
from pathlib import Path
def recorte(origen,destino):
    datos=[];huellas=[]
    for n in (4572,4573):
        ruta=origen/f'PNOA_2025_437_{n}.laz'
        huellas.append(hashlib.sha256(ruta.read_bytes()).hexdigest())
        with laspy.open(ruta)as f:
            for p in f.chunk_iterator(500000):
                m=(p.x>437263)&(p.x<437285)&(p.y>4571988)&(p.y<4572004)
                if not m.any():continue
                q=p[m]
                datos.append(np.stack([q.x-437250.,q.y-4572050.,q.z-900.,q.classification,q.point_source_id,q.scan_angle,q.return_number,q.number_of_returns,q.gps_time,q.intensity,q.red,q.green,q.blue,q.nir],axis=1))
    d=np.concatenate(datos,axis=0)
    print(huellas,'n',len(d))
    np.savez_compressed(destino,huellas=huellas,**dict(zip('x y z c p a n nn t i r g b nir'.split(),d.T)))
if __name__=='__main__':recorte(Path(sys.argv[1]),Path(sys.argv[2]))
