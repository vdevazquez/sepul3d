"""Eje local del paso de laboratorio y prolongación sobre OSM hasta el frente del Museo."""
from pathlib import Path
import numpy as np
import sys,json,math
raiz=Path(__file__).resolve().parent
geom=raiz.parent/'Geometria'
base=Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else sys.argv[1])/'Base_Sepulveda'
def leer(p):return json.loads(p.read_text(encoding='utf-8'))
suelo=np.asarray(leer(raiz.parent/'Nube/suelo2025.json'))
r=next(np.asarray(k[2]) for k in leer(base/'Calles_OSM.json') if k[5]=='31729919')
p,q=map(np.asarray,leer(geom/'azogue_pies.json'))
marcas=np.vstack([r[1],(p[3]+q[4])/2,(q[3]+p[0])/2,r[3:9]])
metros=np.r_[0,np.cumsum(np.linalg.norm(np.diff(marcas,axis=0),axis=1))]
fin_blanca=metros[5]
def ubicacion(m):return np.array([np.interp(m,metros,x) for x in marcas.T])
def piso(x,y):
    i,j=(152.5-y)*2,(152.5+x)*2
    a,b=i.astype(int),j.astype(int);u,v=i-a,j-b
    return np.where(u+v<=1,(1-u-v)*suelo[a,b]+u*suelo[a+1,b]+v*suelo[a,b+1],
         (u+v-1)*suelo[a+1,b+1]+(1-u)*suelo[a,b+1]+(1-v)*suelo[a+1,b])

def estaciones_de_paso():
    for nombre,s,t in [('blanca',0,fin_blanca),('extension',fin_blanca,metros[-1])]:
        posiciones=np.linspace(s,t,1+math.ceil(t-s))
        if nombre=='extension':posiciones=posiciones[1:]
        yield nombre,posiciones
