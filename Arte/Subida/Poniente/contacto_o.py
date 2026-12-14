from lidar_o import *
import laspy
from hashlib import sha256
p=Path(os.environ['LAZ25'])
assert sha256(p.read_bytes()).hexdigest()=='b3045b595c2072013df96e2b82339e80076faafc784068c0cbeb44eec6fb1af8'
with laspy.open(p) as f:
 for row in f.chunk_iterator(200000):
    x=np.array(row.x)-437250.
    y=np.array(row.y)-4572050.
    a=(abs(x+96.443)<.004)&(abs(y-55.223)<.004)
    if a.any():
        b=np.isin(np.array(row.gps_time),np.array(row.gps_time)[a])
        print('pulso',np.round(np.c_[x[b],y[b],np.array(row.z)[b]-900,np.array(row.classification)[b],np.array(row.return_number)[b],np.array(row.withheld)[b],np.array(row.intensity)[b]],3))
p=Path(os.environ['LAZ18'])
with p.open('rb')as f:
    import hashlib
    assert hashlib.file_digest(f,'sha256').hexdigest()=='459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900'
r=[]
with laspy.open(p) as f:
 for paso in f.chunk_iterator(200000):
    xy=np.c_[np.array(paso.x)-437250.,np.array(paso.y)-4572050.]
    idx=(np.abs(xy[:,0]+96.)<8.)&(np.abs(xy[:,1]-55.)<8.)&(np.array(paso.withheld)==0)
    if not idx.any():continue
    a=paso[idx]
    z=np.array(a.z)-900.
    u,v=((xy[idx]-axes[0])@axes[1:].T).T
    mask=(u> -1.5)&(u<3.3)&(v> -1.)&(v<1.2)&(z>110.8)&(z<114.9)&(np.array(a.gps_time)>220e6)
    if mask.any():r.extend(np.c_[u[mask],v[mask],z[mask],np.array(a.classification)[mask]].tolist())
print('septiembre',np.round(r,3).tolist())
