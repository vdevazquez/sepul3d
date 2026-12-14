"""Parche de ensayo en la sombra LiDAR de la cárcel. Solo actúa en nodos de terreno
que no pertenecen a ninguna cara con ecos de clase 2. Usa coordenadas locales.
"""
import numpy as np
from scipy.spatial import cKDTree
def ajustar_pie_carcel(p,out,points,values):
    # p y out de grid(). Conserva el segundo canal de distancia a observaciones.
    # En el costado principal no hay suelo clase 2 en los primeros dos metros.
    line=np.asarray([(13.97,-39.7),(26.02,-28.65),(27.53,-28.4),(28.78,-29.205)])
    # La diagonal de la celda es 0,70711 m. Margen para no tocar triángulos
    # incidentes a apoyos conocidos. Con entrenamiento parcial, usar solo su KDTree.
    region=(p[:,0]>11.5)&(p[:,0]<31)&(p[:,1]>-42)&(p[:,1]<-26)&(out[:,1]>.75)
    ids=np.flatnonzero(region)
    def distance(a,b):
        d=b-a
        u=np.clip((p[ids]-a)@d/(d@d),0,1)
        return np.linalg.norm(p[ids]-a-u[:,None]*d,axis=1)
    dist=np.min([distance(a,b) for a,b in zip(line,line[1:])],axis=0)
    def fade(x):
        t=np.clip(x,0,1)
        return t*t*(3-2*t)
    alpha=fade((2.25-dist)/1.50)*fade((out[ids,1]-.75)/.67)
    ids,alpha=ids[alpha>0],alpha[alpha>0]
    if not len(ids):return
    zone=(points[:,0]>9)&(points[:,0]<36)&(points[:,1]>-47)&(points[:,1]<-27)
    # Restricción geométrica al lado de la plaza. No tomar como apoyo una calle
    # tras la ladera ni edificios contiguos.
    area=points[zone]
    ab=line[1]-line[0]
    margin=(area-line[0])@np.array([ab[1],-ab[0]])/np.linalg.norm(ab)
    plaza=margin>.45
    support=area[plaza];z=values[zone][plaza]
    d,idx=cKDTree(support).query(p[ids],48)
    X=np.concatenate([np.ones((*d.shape,1)),support[idx]-p[ids,None,:]],axis=2)
    ref=z[idx]
    prior=np.exp(-(d/np.maximum(d[:,0:1]+.9,1.34))**2)
    w=prior.copy()
    for _ in range(4):
        B=X.transpose(0,2,1)*w[:,None,:]
        coef=np.linalg.solve(B@X+np.diag([.0000001,.05,.05]),B@ref[...,None])
        error=ref-(X@coef)[...,0]
        w=prior/(1+(error/.071)**2)
    # Pendientes y alabeos se conservan. Se limita la prolongación sobre la
    # zona oculta con el rango local de la banda de apoyo.
    fitted=np.clip(coef[:,0,0],ref[:,:16].min(axis=1)-.13,ref[:,:16].max(axis=1)+.13)
    out[ids,0]=(1-alpha)*out[ids,0]+alpha*fitted
