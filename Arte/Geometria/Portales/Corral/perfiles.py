"""Umbral en F0556/6 y la esquina compartida con F0554/5. Perfiles y contrastes."""
import sys,os
from pathlib import Path
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C.parent))
import numpy as np,shapely as sh,csv,json
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
sys.dont_write_bytecode=True
from campanas import ventana
g=C.parents[1]
def leer(path):return json.loads(Path(path).read_text())
def guardar(name,d):(C/name).write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
cat=leer(g.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
grid=np.array(leer(g.parent/'Nube/suelo2025.json'))
def ground(x):
    a=(x[:,0]+152.5)*2;b=(152.5-x[:,1])*2
    i=a.astype(int);j=b.astype(int);u=a-i;v=b-j
    A=grid[j,i];B=grid[j,i+1];C=grid[j+1,i];D=grid[j+1,i+1]
    return np.where(u+v<=1,A*(1-u-v)+B*u+C*v,D*(u+v-1)+B*(1-v)+C*(1-u))
def coord(ij):
    i,j=ij
    p=np.array(cat[i][1][0]);A=p[(j+1)%len(p)];B=p[j];W=np.linalg.norm(B-A);T=(B-A)/W;N=np.array([T[1],-T[0]])
    return A,B,T,N,W

p25=ventana(2025,2,38,62,96)
p18=ventana(2018,2,38,62,96)

A,B,T,N,W=coord((556,6));A5,B5,T5,N5,W5=coord((556,5));C4,E4,T4,N4,W4=coord((554,5))
def uv(h,a=A,t=T,n=N):
    return ((h[:,:2]-a)@t,(h[:,:2]-a)@n)
def xy(u,v,a=A,t=T,n=N):
    return np.asarray(u)[...,None]*t+np.asarray(v)[...,None]*n+a

def numericos(a):
    return np.round(np.percentile(a,[0,5,50,95,100]),5).tolist()if len(a)else None
def anual(h):
    return np.where(h[:,4]>220e6,913,815)
def equilibrar():
    # Selección de suelo de calle fuera de edificios. Muestra independiente al otro lado del corredor.
    x=p18
    x=x[np.isin(x[:,3],[2,11])]
    h=p25[p25[:,3]==2]
    pol=sh.union_all([sh.Polygon(v[0],v[1:])for n,v in cat if abs(v[0][0][0]-16)<55 and abs(v[0][0][1]-76)<55]).buffer(.42)
    x=x[~sh.contains_xy(pol,x[:,0],x[:,1])]
    h=h[~sh.contains_xy(pol,h[:,0],h[:,1])]
    v=cKDTree(h[:,:2]);b=cKDTree(x[:,:2])
    d,k=v.query(x[:,:2]);s,j=b.query(h[:,:2])
    ventana=(d<.27)&(j[k]==np.arange(len(x)))
    registros=[]
    for row in x[ventana]:
        xy=row[:2]
        vec=h[v.query_ball_point(xy,1.15)]
        if len(vec)<9:continue
        D=np.c_[np.ones(len(vec)),vec[:,:2]-xy]
        coef=np.linalg.lstsq(D,vec[:,2],rcond=None)[0]
        res=abs(D@coef-vec[:,2])
        if np.quantile(res,.90)>.062 or np.linalg.norm(coef[1:])>.31:continue
        registros.append([*xy,coef[0]-row[2],int(row[4]>220e6)])
    q=np.array(registros)
    tabla={}
    for j,ano in [(0,815),(1,913)]:
        n=q[q[:,3]==j]
        groups=np.floor((n[:,:2]-[2,62])/2).astype(int)
        a=np.array([np.median(n[(groups==m).all(1),2])for m in np.unique(groups,axis=0)])
        med=float(np.median(a))
        intervalo=np.quantile(np.median(np.random.default_rng(571).choice(a,size=(1250,len(a))),axis=1),[.025,.975])
        tabla[str(ano)]={'n':len(n),'bloques':len(a),'mediana_z25_menos_z18':med,'Q':numericos(a),'intervalo_bootstrap':intervalo.round(5).tolist()}
    return tabla
def ajustes(h):
    params=equilibrar()
    zz=h[:,2].copy()
    for dia in (815,913):zz[anual(h)==dia]+=params[str(dia)]['mediana_z25_menos_z18']
    return np.c_[h[:,:2],zz,h[:,3:],h[:,2]],params
h18,registro=ajustes(p18)
def plano(p,x0,y0,scale=.053):
    M=np.c_[np.ones(len(p)),p[:,0]-x0,p[:,1]-y0]
    co=least_squares(lambda q:M@q-p[:,2],[np.median(p[:,2]),0,0],loss='soft_l1',f_scale=scale).x
    return co,M@co-p[:,2]
def evaluar(p,q,xy):
    return q[0]+(p-xy)@q[1:]
def bajo(h):
    x,y,z,c=h[:,:4].T;u,v=uv(h)
    return (x>9.5)&(x<12.5)&(y>77.6)&(y<82.)&(v>.28)&(z<76.05)&np.isin(c,[2,11])
def alto(h):
    x,y,z,c=h[:,:4].T
    return (x>8.0)&(x<9.46)&(y>77.6)&(y<82)&(z>76.35)&(z<76.9)&np.isin(c,[2,3,11])
def derecho(h):
    u,v=uv(h);x,y,z,c=h[:,:4].T
    return (u>6.7)&(u<10.3)&(v>.18)&(v<2.7)&(z>75)&(z<76.05)&np.isin(c,[2,11])
def comun(h):
    x,y,z,c=h[:,:4].T
    return (x>19.)&(x<26.)&(y>78.0)&(y<82.4)&(z>74.5)&(z<75.27)&np.isin(c,[2,11])
def niveles():
    out={'cotas':registro}
    for nom,fn,xy0 in [('alto',alto,[9.,80.]),('bajo',bajo,[10.,80.]),('derecho',derecho,[15.,77.]),('esquina',comun,[22.,81.])]:
        p=p25[fn(p25)];c,r=plano(p,*xy0)
        x=h18[fn(h18)];err=evaluar(x[:,:2],c,xy0)-x[:,2]
        out[nom]=dict(n25=len(p),n18=len(x),plano=c.tolist(),xy=xy0,abs25=numericos(abs(r)),err18=numericos(err))
    return out
if __name__=='__main__':guardar('Nivel.json',niveles())
