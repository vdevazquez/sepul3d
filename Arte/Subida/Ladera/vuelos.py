"""Recortar ambos vuelos de trabajo fuera del proyecto, previa verificación del SHA-256."""
from pathlib import Path
import numpy as np,os,hashlib,laspy
D=Path(os.environ["LADERA_TMP"]).resolve()
D.mkdir(exist_ok=True,parents=True)
def extraer(anio):
 fn=Path(os.environ['LAZ'+str(anio)])
 with fn.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=={18:'459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900',25:'b3045b595c2072013df96e2b82339e80076faafc784068c0cbeb44eec6fb1af8'}[anio]
 data=[]
 with laspy.open(fn)as f:
    print(list(f.header.point_format.dimension_names),flush=True)
    for v in f.chunk_iterator(400000):
        x=np.asarray(v.x)-437250;y=np.asarray(v.y)-4572050;z=np.asarray(v.z)-900
        cut=(x< -12)&(x> -110)&(y>12)&(y<85)&(z>87)&(z<145)&(np.asarray(v.withheld)==0)&(np.asarray(v.classification)!=7)
        if not cut.any():continue
        q=v[cut]
        rt=np.array(q.scan_angle)*.006
        a=np.column_stack([x[cut],y[cut],z[cut],q.classification,q.intensity,q.gps_time,q.return_number,q.number_of_returns,q.point_source_id,rt,q.red/256.,q.green/256.,q.blue/256.,q.nir/256.])
        data.append(a)
 w=np.vstack(data)
 w=np.c_[w,w[:,5]]
 w[:,5]=np.unique(w[:,5],return_inverse=True)[1]
 np.save(D/f'campos{anio}.npy',w)
 print(w.shape,np.unique(w[:,8],return_counts=True),np.unique(w[:,3],return_counts=True))
if __name__=='__main__':
 for anio in (25,18):extraer(anio)
