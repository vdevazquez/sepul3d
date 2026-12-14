"""Recorte métrico de las dos teselas PNOA 2025 del centro, con coordenadas locales.
Uso python recortar.py /ruta/437-4572.laz /ruta/437-4573.laz /tmp/nube.npz
"""
import sys,numpy as np,laspy
out=[]
for file in sys.argv[1:3]:
 with laspy.open(file) as f:
  for a in f.chunk_iterator(500000):
   x=np.asarray(a.x)-437250;y=np.asarray(a.y)-4572050
   sel=(abs(x)<162)&(abs(y)<162)&(np.asarray(a.withheld)==0)&(np.asarray(a.classification)!=7)
   if not sel.any():continue
   out.append(np.column_stack([x[sel],y[sel],np.asarray(a.z)[sel]-900,a.classification[sel],a.red[sel]//256,a.green[sel]//256,a.blue[sel]//256,a.intensity[sel]]))
q=np.concatenate(out)
print(len(q),np.quantile(q[:,2],[.01,.5,.99]),np.unique(q[:,3],return_counts=True))
np.savez(sys.argv[3],**{k:v.astype('float32' if k in 'xyz' else 'uint16') for k,v in zip('xyzcrgbi',q.T)})
