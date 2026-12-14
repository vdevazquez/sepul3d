"""Contraste de la proyección espacial de los remates entre las fachadas. Metros locales."""
from pathlib import Path
import numpy as np,sys,json,hashlib
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent
G=D.parents[2]
sys.path.insert(0,str(G))
from leer_glb import primitivas
def leer(q):return json.loads(Path(q).read_text(encoding='utf8'))
vistas={k:t['lecturas']['foto'] for k,t in leer(G/'Castillo/Mirada/Proyeccion.json')['mediciones'].items()}
def optica(k):
 v=vistas[k]
 p=np.array(v['pose'])
 rot=Rotation.from_euler('ZYX',[p[3],p[5],p[4]]).as_matrix()
 return p,rot,np.array([480+p[7],v['alto']/2+p[8]])
def proy(k,q):
 p,r,c=optica(k)
 x,y,z=((np.asarray(q)-p[:3])@r).T
 return c+p[6]*np.array([x/y,-z/y]).T
def eje(k,x,y):
 p,r,c=optica(k)
 ix,iz=(np.array([x,y])-c)/p[6]
 return p[:3],r@np.array([ix,1,-iz])
def punto(k,x,y,A,T):
 a,b=eje(k,x,y);n=np.array([T[1],-T[0]])
 return a+b*(((A-a[:2])@n)/(b[:2]@n))
P=np.array([47.35,-20.64])
t=np.array([3.34,9.36]); t=t/np.linalg.norm(t);n=t[::-1]*[1,-1]
N=np.array([52.46,-7.77]);u=np.array([7.10,-1.31]);u=u/np.linalg.norm(u);v=u[::-1]*[1,-1]
def local(x):return np.column_stack([(x[:,:2]-P)@t,(x[:,:2]-P)@n,x[:,2]])
def rr(s,f,z):return np.array([*(P+t*s+n*f),z])
def ff(s,f,z):return np.array([*(N+u*s+v*f),z])
