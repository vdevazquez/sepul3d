"""Posiciones en metros. Dos vuelos y dos ejes suministrados. Solo una ventana de prueba."""
import numpy as np,json,sys
sys.dont_write_bytecode=True
from pathlib import Path
import shapely as sh
from shapely.geometry import LineString,Point,Polygon
from scipy.spatial import cKDTree
from pathlib import Path
D=Path(__file__).resolve().parent

P=D.parents[2]
A=np.array([-30.55,75.9]); T=A-np.array([-40.43,85.74]); T=T/np.linalg.norm(T); N=np.array([-T[1],T[0]])
H=np.array([T,N]).T
def uv(x):return (np.asarray(x)-A)@H
def xy(u,v):return A+np.stack(np.broadcast_arrays(u,v),axis=-1)@H.T
def leer(a):return json.loads(Path(a).read_text())
def guardar(a,data):Path(a).write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
s=np.asarray(leer(P/'Arte/Nube/suelo2025.json'))
def suelo_xy(x,y):
 i,j=(152.5-y)*2,(152.5+x)*2
 a,b=np.floor(i).astype(int),np.floor(j).astype(int)
 u,v=i-a,j-b
 return np.where(u+v<=1,(1-u-v)*s[a,b]+u*s[a+1,b]+v*s[a,b+1],(u+v-1)*s[a+1,b+1]+(1-u)*s[a,b+1]+(1-v)*s[a+1,b])
def base(u,v):return suelo_xy(*np.moveaxis(xy(u,v),-1,0))

documento=leer(D/'Ajuste.json')
coef=np.array(documento['coeficientes'])
newtr=np.array(documento['uvw'])
def paso(u):return np.interp(u,*newtr[:,:2].T)
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator
from collections import Counter
import os
def alto(a,b):
 p=coef
 return p[0]*a+p[1]*b+p[2]+p[3]*a*a+p[4]*a*b
def bajo(a):
 # Franja adyacente al pie. El primer 1,5 m se extrapola entre el entorno del umbral observado en 2018
 # y los primeros C2 de 2025. No se ha documentado ninguna escalera transitable.
 return np.interp(a,[.12,.51,1.45,1.92,2.7,3.95,5.6,7.4,9.7,11.4,13.3,14.31],
    [86.45,86.36,86.11,85.981,86.041,86.088,86.158,86.32,86.50,86.634,86.798,86.83])
def S(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def prev(c):return base(c[:,0],c[:,1])
def niv(c):
 a,b=c.T;d=b-paso(a);h=prev(c);z=alto(a,b);l=bajo(a)
 f=S((d+2.68)/.85)*S((a+.53)/.58)*S((14.51-a)/.84)
 alta=h+f*(z-h)
 # Propuesta de pie localizada. Extinción anterior al corredor inferior.
 # Conservar el relieve observado de la calle inferior a menos de medio metro del muro.
 lf=base(a,paso(a)+.49)
 l=l+(lf-l)*S((a-1.26)/.72)
 long=1.70-1.17*S((a-.18)/1.76)
 baja=h+S((long-d)/np.maximum(.27,long*.40))*S((a+.66)/.55)*S((14.51-a)/.84)*(l-h)
 # Las dos caras de rasante se encuentran debajo del murete de 50 cm.
 return alta+(baja-alta)*S((d+.122)/.244)
def bloques():
 # Aislar celdas completas, preservar posiciones de la costura.
 a=np.arange(-.92,15.42,.15)
 c=np.r_[xy(a,paso(a)-2.98),xy(a,paso(a)+1.4+np.maximum(0,1.-a*.76)*.7)[::-1]]
 mask=Polygon(c).buffer(.18)
 bb=mask.bounds
 cells=[]
 for i in range(int((152.5-bb[3])*2),int((152.5-bb[1])*2)+1):
  for j in range(int((152.5+bb[0])*2),int((152.5+bb[2])*2)+1):
   x=-152.5+j*.5;y=152.5-i*.5
   sq=sh.box(x,y-.5,x+.5,y)
   if mask.intersects(sq):cells.append((i,j))
 return cells
def plan(cells):
 pairs=[]
 for i,j in cells:
  q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
  pairs+=[tuple(sorted(p))for p in zip(q,q[1:]+q[:1])]
 edges=[e for e,n in Counter(pairs).items()if n==1]
 outer=set(sum([list(e)for e in edges],[]));allpts=set(sum([list(e)for e in pairs],[]))
 mp=lambda v:np.array([[-152.5+j*.5,152.5-i*.5] for i,j in v])
 g=mp(sorted(allpts-outer))
 rim=mp(sorted(outer))
 av=np.r_[-.52,-.26,newtr[:,0],14.49,14.74,15.04]
 u=np.unique(np.concatenate([np.linspace(i,j,int(np.ceil((j-i)/.342))+1)for i,j in zip(av,av[1:])]))
 yy=np.array([-.96,-.56,-.257,-.124,.124,.257,.49,.75,1.02])
 x=np.column_stack([np.repeat(u,len(yy)),np.repeat(paso(u),len(yy))+np.tile(yy,len(u))])
 a,b=uv(g).T
 sig=(abs(b-paso(a))<.36)&(a>-.68)&(a<15.13)
 keep=(cKDTree(x).query(uv(g))[0]>.116)&~sig
 sub=mp(sorted(cells))+[.25,-.25]
 uu,vv=uv(sub).T;dd=vv-paso(uu)
 sub=sub[((uu<-.52)|(uu>15.04)|(dd< -2.13)|(dd>.66))&(cKDTree(x).query(uv(sub))[0]>.122)]
 grid=np.vstack([rim,g[keep],xy(*x.T),sub])
 hp=niv(uv(grid)).round(6)
 assert np.max(abs(hp[:len(rim)]-suelo_xy(*rim.T)))<.00001
 # Vértices de borde anclados a los valores triángulo de paso 50 cm.
 pts=np.c_[grid,hp].round(7).astype(np.float32).astype(float)
 mesh=Delaunay(pts[:,:2])
 tri=mesh.simplices
 sel=set(cells)
 centers=pts[tri,:2].mean(axis=1)
 inside=np.array([(int((152.5-y)*2),int((152.5+x)*2))in sel for x,y in centers])
 tri=tri[inside]
 # Borde combinatorio completo sin uniones en T ni huecos.
 E=Counter(tuple(sorted((v[i],v[(i+1)%3])))for v in tri for i in range(3))
 assert set(E.values())<={1,2}
 ind={v:k for k,v in enumerate(sorted(outer))}
 assert {tuple(sorted((ind[a],ind[b]))) for a,b in edges}=={k for k,w in E.items()if w==1}
 vecs=pts[tri][:,1:]-pts[tri][:,:1];ns=np.cross(vecs[:,0,:],vecs[:,1,:])
 assert ns[:,2].min()>1e-8
 assert abs(np.sum(ns[:,2])*.5-len(cells)*.25)<1.e-8
 # Solo permitir material de discontinuidad cuando el triángulo cae realmente dentro del pretil.
 grad=np.linalg.norm(ns[:,:2],axis=1)/ns[:,2]
 us,vs=uv(centers[inside]).T
 interno=(abs(vs-paso(us))<.20)&(us>=0)&(us<=14.31)
 tipo=(interno&(grad>1.15)).astype(int)
 terrain=dict(celdas=cells,vertices=pts.round(8).tolist(),triangulos=np.c_[tri,tipo].tolist())
 print('CELDAS VERT CARAS PERÍMETRO',len(cells),len(pts),len(tri),len(outer), 'AREA',len(cells)*.25)
 print('GRADIENTE GENERAL PICO',grad.max(),'EXTERNO',grad[~interno].max(),'PENDIENTE SEVERA',sum((grad>1.15)&~interno))
 where=(grad>1.15)&~interno
 
 return terrain,mesh,inside
def muro():
 t=newtr.copy()
 cont=[]
 for k,((u,v,h),(u2,v2,h2)) in enumerate(zip(t,t[1:])):
  pts=xy([u,u,u2,u2],[v-.25,v+.25,v2+.25,v2-.25])
  cont.append(dict(id='Fernan',elemento='Pretil de la calle alta · '+str(k+1),puntos=pts.round(6).tolist(),alto=round(max(h,h2)-85.13,3),Zinferior=85.13,Zsuperior=max(h,h2),Zcorona=[h,h,h2,h2]))
 return cont

def recomponer():
    g,m,inside=plan(bloques())
    return g,muro()
if __name__=='__main__':
    g,c=recomponer()
    if '--escribir' in sys.argv:
        guardar(D/'Pie0571.json',g)
        guardar(D/'Contorno.json',c)
    # Comprobación de la salida sin reescribir ficheros por defecto.
    assert json.loads(json.dumps(g))==leer(D/'Pie0571.json') and c==leer(D/'Contorno.json')
    print('Superficie y ocho tramos reproducidos')
