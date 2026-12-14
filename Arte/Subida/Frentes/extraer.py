"""Recorte para consulta independiente del enlace del Teatro con la Subida. No se incluyen fotos."""
import argparse,hashlib
from pathlib import Path
import numpy as np
import laspy
SHA='b3045b595c2072013df96e2b82339e80076faafc784068c0cbeb44eec6fb1af8'
def extraer(src,out):
    with open(src,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==SHA
    data=[]
    with laspy.open(src) as f:
        for v in f.chunk_iterator(600000):
            x=np.asarray(v.x)-437250;y=np.asarray(v.y)-4572050;z=np.asarray(v.z)-900
            cut=(x<30)&(x> -79)&(y> -24)&(y<55)&(z>77)&(z<126)&(np.asarray(v.withheld)==0)&(np.asarray(v.classification)!=7)
            if not cut.any():continue
            q=v[cut];a=np.column_stack([x[cut],y[cut],z[cut],q.classification,q.intensity,q.gps_time,q.return_number,q.number_of_returns,q.point_source_id,q.scan_angle*.006,q.red,q.green,q.blue])
            data.append(a)
    w=np.vstack(data)
    w[:,5]=np.unique(w[:,5],return_inverse=True)[1]
    np.save(out,w)
    print(w.shape,np.unique(w[:,8],return_counts=True),np.unique(w[:,3],return_counts=True))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('laz',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    extraer(a.laz,a.out)
