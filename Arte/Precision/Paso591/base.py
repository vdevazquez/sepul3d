"""Entorno de 0591. Coordenadas de la maqueta ETRS89 UTM 30N E−437250, N−4572050, H−900 m."""
from pathlib import Path
import numpy as np
import csv,math,json,hashlib,sys
import shapely as sh
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent
A=D.parents[1];G=A/'Geometria';N=A/'Nube';R=A.parent;T=R/'Pruebas/Precision/Paso591';S=R/'BaseOriginal/Base_Sepulveda';W=R/'PrototipoWeb'
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def guardar(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tabla(p,rows):
    with Path(p).open('w',newline='',encoding='utf-8-sig')as f:csv.writer(f,delimiter=';').writerows(rows)
def red(x):return round(float(x),6)
def lector(p):
    with Path(p).open('r',encoding='utf-8-sig')as f:return list(csv.DictReader(f,delimiter=';'))
def indice(x,y):return round(305-2*y),round(305+2*x)
def xy(i,j):return (j-305)*.5,(305-i)*.5
def tri(p,d):
    x,y=np.asarray(p).T
    i,j=305-y*2,305+x*2
    a,b=i.astype(int),j.astype(int);u,v=i-a,j-b
    return np.where(u+v<=1,(1-u-v)*d[a,b]+u*d[a+1,b]+v*d[a,b+1],(u+v-1)*d[a+1,b+1]+(1-u)*d[a,b+1]+(1-v)*d[a+1,b])
def vec(a,b):
    v=np.array(b)-np.array(a);u=v/np.linalg.norm(v);return u,np.array([-u[1],u[0]])
def stats(v):
    return {'n':len(v),'minimo':red(np.min(v)),'mediana':red(np.median(v)),'maximo':red(np.max(v)),'p95_abs':red(np.quantile(abs(v),.95))}
dem=np.array(leer(N/'suelo2025.json'))
parts=leer(S/'Volumenes_Catastro.json');cp=parts[591][1][0]
pies=leer(G/'azogue_pies.json');muros=leer(G/'azogue_pies_visuales.json')
d0=np.array([5.81,73.61]);d1=np.array([-3.83,76.62]);u,v=vec(d0,d1)
L=1.48;R0=8.05
dls=lambda p:np.column_stack(((np.array(p)-d0)@u,(np.array(p)-d0)@v))
firmes=leer(G/'firmes.json')
A01=sh.Polygon(next(p['puntos']for p in firmes if p['id']=='A01'))
izq=np.array(muros[0])[1:4];fi=np.array(pies[0])[[3,0]]
der=np.array(muros[1])[[0,5,4]];fd=np.array(pies[1])[[4,3]]
vis=sh.Polygon(np.vstack((izq,der[::-1])))
fis=sh.Polygon(np.vstack((fi,fd[::-1])))
def observaciones(nombre):
    return np.loadtxt(D/(nombre+'.csv'),skiprows=1,delimiter=';')
def dominio(x,y):
    # Soporte de un nodo con la diagonal constante SO-NE.
    return sh.Polygon(np.array([[0,.5],[.5,.5],[.5,0],[0,-.5],[-.5,-.5],[-.5,0]])+[x,y])
