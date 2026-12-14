"""Métrica local del arranque de Los Fueros, al sur del Trigo. ETRS89 UTM 30N."""
from pathlib import Path
import csv, math, sys, json, hashlib
import numpy as np
import shapely as sh
D=Path(__file__).resolve().parent
A=D.parents[1];G=A/'Geometria';N=A/'Nube';R=A.parent;S=R/'BaseOriginal/Base_Sepulveda';W=R/'PrototipoWeb'
def leer(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def guardar(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def tabla(p,rows):
    with Path(p).open('w',newline='',encoding='utf-8-sig')as f:csv.writer(f,delimiter=';').writerows(rows)
def red(x):return round(float(x),6)
def tri(p,d):
    x,y=np.asarray(p).T
    i,j=305-y*2,305+x*2
    a,b=i.astype(int),j.astype(int);u,v=i-a,j-b
    return np.where(u+v<=1,(1-u-v)*d[a,b]+u*d[a+1,b]+v*d[a,b+1],(u+v-1)*d[a+1,b+1]+(1-u)*d[a,b+1]+(1-v)*d[a+1,b])
def stats(v):
    return {'n':len(v),'minimo':red(np.min(v)),'mediana':red(np.median(v)),'maximo':red(np.max(v)),'p95_abs':red(np.quantile(abs(v),.95))}
dem=np.array(leer(N/'suelo2025.json'))
parts=leer(S/'Volumenes_Catastro.json')
vias={r[-1]:r for r in leer(S/'Calles_OSM.json')}
fu=np.array(vias['35913295'][2][-11:]);tr=np.array(vias['292739224'][2][:7])
calle=np.vstack((fu,tr[1:]))
eje=sh.LineString(calle)
distancias=np.r_[0,np.cumsum(np.linalg.norm(np.diff(calle,axis=0),axis=1))]
s0=distancias[len(fu)-1]
dirs=np.diff(calle,axis=0)/np.diff(distancias)[:,None]
normales=np.stack([dirs[:,1],-dirs[:,0]],1)
def estacion(s,d):
    s=np.array(s)+s0;i=np.clip(np.searchsorted(distancias[1:],s),0,len(dirs)-1)
    return calle[i]+dirs[i]*(s-distancias[i])[...,None]+normales[i]*np.array(d)[...,None]
def proyectar(p):
    p=np.asarray(p);pt=sh.points(p)
    s=sh.line_locate_point(eje,pt)
    n=normales[np.clip(np.searchsorted(distancias[1:],s),0,len(dirs)-1)]
    v=p-estacion(s-s0,0)
    d=np.linalg.norm(v,axis=1)*np.sign(np.sum(v*n,axis=1))
    return np.c_[s-s0,d]
