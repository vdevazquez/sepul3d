"""Firme de Barbacana. Eje y normales de lectura. Sin modificar el eje ni la elevación."""
from pathlib import Path
import numpy as np
from scipy.interpolate import UnivariateSpline
from scipy.spatial import cKDTree
import json,sys,math,hashlib
carpeta=Path(__file__).resolve().parent
base=carpeta.parent
sys.path.insert(0,str(base/'Referencias'))
from lectura_moviles import piso,leer
way=next(a for a in leer(base/'Calles/Atributos_OSM.json')['vias']if a['id']==32451172)
A=np.array(way['xy'])
S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]
# Versión suavizada solo para secciones de diagnóstico.
u=np.arange(0,S[-1],.02)
curva=[UnivariateSpline(S,y,s=.12,k=3) for y in A.T]
x0=np.array([p(u)for p in curva]).T
d=np.array([p.derivative()(u) for p in curva]).T
d=d/np.linalg.norm(d,axis=1)[:,None]
n=np.stack([-d[:,1],d[:,0]],1)
k=cKDTree(x0)
def proj(p):
 i=k.query(p)[1]
 a=p-x0[i]
 return u[i]+np.sum(a*d[i],axis=1),np.sum(a*n[i],axis=1)
def xy(s,v):
 x=np.array([p(s)for p in curva]).T
 vec=np.array([p.derivative()(s)for p in curva]).T
 norm=np.stack([-vec[...,1],vec[...,0]],-1)/np.linalg.norm(vec,axis=-1)[...,None]
 return x+norm*np.array(v)[...,None]
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def recortar(path,destino):
 import laspy
 partes=[]
 with laspy.open(path)as f:
  for data in f.chunk_iterator(500000):
   x=np.asarray(data.x)-437250;y=np.asarray(data.y)-4572050
   m=(x>0)&(x<65)&(y>-22)&(y<80)&(np.asarray(data.withheld)==0)&(np.asarray(data.classification)!=7)
   if not m.any():continue
   x,y=x[m],y[m];z=np.asarray(data.z)[m]-900
   s,v=proj(np.c_[x,y]);h=z-piso(x,y)
   w=(s>=0)&(s<=S[-1])&(abs(v)<7.1)&(abs(h)<1.9)
   a=[np.asarray(b)[m] for b in (data.intensity,data.point_source_id,data.classification,data.red,data.green,data.blue,data.gps_time,data.scan_angle,data.number_of_returns)]
   partes.append(np.column_stack([x,y,z,s,v,h,*a])[w])
 q=np.concatenate(partes)
 sol=q[abs(q[:,5])<.09]
 print(q.shape,sol.shape,np.unique(sol[:,7],return_counts=True),np.unique(sol[:,8],return_counts=True))
 assert np.all(sol[:,7]==7531),'No mezclar intensidades de pasadas diferentes'
 np.savez(destino,d=q,nombre=Path(path).name,sha256=sha(path),origen=[437250,4572050,900])
def abrir(path,tol=.09):
 a=np.load(path)
 d=a['d'];d=d[abs(d[:,5])<tol]
 return d,dict(nombre=str(a['nombre']),sha256=str(a['sha256']),origen=a['origen'].tolist())
if __name__=='__main__':recortar(*sys.argv[1:])
