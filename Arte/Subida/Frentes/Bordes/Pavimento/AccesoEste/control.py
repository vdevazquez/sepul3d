"""Estudio de la explanada en coordenadas del portal. Uso estrictamente local."""
import json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
P=R.parent
sys.path.insert(0,str(P/'OpticaPuertas'))
from propuesta import M,plano,data,control_suelo,q,mundial
from geometria import Nube,local
import numpy as np
from shapely.geometry import Point,Polygon,LineString
from shapely import Polygon as Pol,contains_xy
from scipy.spatial import cKDTree
b=plano('E')
def se(x):return np.column_stack(local(x,*b))
def xy(v):return mundial(b,v)
def leer(f):return json.loads((R/f).read_text())
def guardar(f,d):(R/f).write_text(json.dumps(d,ensure_ascii=False,default=lambda a:a.tolist(),indent=1)+'\n')
D=data('Geometria.json')
G={n:Polygon(se(M.huella(n)))for n in (394,395,396)}
H=Polygon(se(np.array(data('Contacto.json')['levante']['contorno_xy'])))
class Zona:
    def __init__(self,archivo):
        w=Nube(archivo)
        E=se(w.xy);s,e=E.T
        k=(s>-7)&(s<19)&(e> -4)&(e<20)&(w.z>104)&(w.z<114.5)
        self.w=w;self.k=k
        self.SE=E[k];self.s,self.e=self.SE.T;self.z=w.z[k];self.c=w.c[k];self.h=w.h[k];self.n=w.m[k];self.r=w.r[k];self.p=w.pulso[k]
        self.clase2=self.c==2
        self.huellas=[contains_xy(g,self.s,self.e)for g in G.values()]
        self.edificio=np.logical_or.reduce(self.huellas)
        self.escalera=contains_xy(H,self.s,self.e)
        self.exterior=self.clase2&~self.edificio&~self.escalera
    def examen(self):
        print('n',len(self.s),'c2',sum(self.clase2),'c2 edificio',sum(self.clase2&self.edificio),'c2 escalera',sum(self.clase2&self.escalera))
        for y in range(-3,13):
            k=(self.s>=y)&(self.s<y+1)&(self.e>0)
            re=self.e[k];ii=np.where(k)[0][np.argsort(re)[:4]]
            print('%+2d'%y,' '.join('%.1f / %.1f z%.2f c%d'%(self.s[i],self.e[i],self.z[i],self.c[i])for i in ii))
if __name__=='__main__':
    z=Zona(sys.argv[1]);z.examen()
