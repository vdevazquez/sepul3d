"""Clasificación y número de ecos de los pulsos de la zona de Trigo 5."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from huella import ruta,abierto,json
import hashlib
def recortar(path,dest):
 import laspy
 filas=[]
 with laspy.open(path)as f:
  for b in f.chunk_iterator(750000):
   x,y=np.asarray(b.x)-437250,np.asarray(b.y)-4572050
   m=(x>=1)&(x<=21)&(y>=-48)&(y<=-30)&(np.asarray(b.withheld)==0)&(np.asarray(b.classification)!=7)
   if not m.any():continue
   a=[np.asarray(q)[m]for q in [b.classification,b.intensity,b.point_source_id,b.scan_angle,b.gps_time,b.return_number,b.number_of_returns,b.red,b.green,b.blue,b.scan_direction_flag,b.scanner_channel]]
   filas.append(np.column_stack([x[m],y[m],np.asarray(b.z)[m]-900,*a]))
 out=np.vstack(filas)
 with open(path,'rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 np.savez(dest,q=out,nombre=Path(path).name,sha=sha)
def ecos(path):
 d=np.load(path);Q=d['q']
 P=np.array(json.loads((ruta.parent/'retornos_bajos.json').read_text())['puntos'])
 error,indices=cKDTree(Q[:,:3]).query(P)
 assert error.max()<.00001 and len(set(indices))==len(P)
 sel=Q[indices]
 parejas=[]
 for k,v in enumerate(sel):
  if v[9]<=1:continue
  r=Q[(Q[:,7]==v[7])&(Q[:,14]==v[14])&(Q[:,8]!=v[8])&(Q[:,5]==v[5])]
  if not len(r):continue
  assert len(r)==1
  j=np.flatnonzero(np.linalg.norm(P-r[0,:3],axis=1)<.00001)
  if len(j) and v[8]==2:continue
  parejas.append({'i':k,'j':int(j[0]) if len(j) else None,'otro':np.round(r[0,:3],3).tolist(),'clase':int(r[0,3]),'diferencia_z_m':round(abs(float(r[0,2]-v[2])),3)})
 informe={'archivo':str(d['nombre']),'sha256':str(d['sha']),'columnas':['indice','clase','intensidad','pasada','angulo_LAS','eco','total','sentido','canal'],
 'pulsos':np.column_stack([np.arange(len(sel)),sel[:,[3,4,5,6,8,9,13,14]]]).astype(int).tolist(),'parejas':parejas}
 return Q,sel,informe
if __name__=='__main__':
 if len(sys.argv)>2:recortar(sys.argv[1],sys.argv[2])
 Q,sel,d=ecos(sys.argv[-1])
 (ruta/'pulsos.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
 print(Q.shape,len(sel),np.unique(sel[:,5]),np.unique(sel[:,9],return_counts=True))
 print('más de un eco',[(k,int(row[8]),int(row[9]))for k,row in enumerate(sel)if row[9]>1])
