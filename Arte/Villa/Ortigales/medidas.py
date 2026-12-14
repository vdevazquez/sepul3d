"""Ejes de Ortigales y muestras para el contraste. Distancias en metros.
El eje u crece hacia el noroeste y v hacia la plaza. Este marco local
invierte la mano del plano EN. Las caras se orientan al volver a ENU.
"""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent))
from datos import *
A=np.array([97.74,43.55]);U=np.array([69.84,65.12])-A;U/=np.linalg.norm(U);V=np.array([U[1],-U[0]])
M=np.array([U,V])
def uv(q):return (np.array(q)[...,:2]-A)@M.T
def xy(v):return np.array(v)[...,:2]@M+A
def enu(q):
    q=np.asarray(q)
    return np.concatenate([xy(q),q[...,2:3]],axis=-1)
def plano(g):
    g=np.array(g)
    return np.column_stack((g[:,:2]@M.T,g[:,:2]@A+g[:,2]))
def anillos(i):
    return uv(partes[i][1][0])
def marco(i,j):
    q=anillos(i)
    return q[[j,(j+1)%len(q)]]
def actual(t):
    ids=np.flatnonzero((t['E']>-41800)&(t['E']<146000)&(t['N']>-4000)&(t['N']<164000))
    s=t[ids];x=np.array([s[n] for n in ('E','N','Z')]).T*.001
    p=np.c_[uv(x),x[:,2],s['clase'],ids]
    p=p[(p[:,0]>-24)&(p[:,0]<136)&(p[:,1]>-45)&(p[:,1]<29)]
    return p
def antiguo(origen):
    import laspy
    datos=[]
    for k in leer(casa/'Vegetacion/Historico.json')['files']:
     archivos=[h for h in origen.glob('*.laz')if sha(h)==k['sha256']]
     assert len(archivos)==1
     with laspy.open(archivos[0]) as src:
        for buf in src.chunk_iterator(600000):
            x=np.asarray(buf.x)-437250;y=np.asarray(buf.y)-4572050
            mask=(x>-10)&(x<156)&(y>-22)&(y<132)&(np.asarray(buf.withheld)==0)
            if mask.any():
                d=uv(np.c_[x[mask],y[mask]])
                datos.append(np.c_[d,np.asarray(buf.z)[mask]-900,np.asarray(buf.classification)[mask]])
    z=np.vstack(datos);z=z[(z[:,0]>-24)&(z[:,0]<94)&(z[:,1]>-45)&(z[:,1]<29)]
    return z
def extraer(ruta,hist,destino):
    destino.mkdir(exist_ok=True,parents=True)
    t=leer_muestras(ruta)
    p=actual(t);z=antiguo(hist)
    for k,s in [('eco3',p),('eco18',z)]:
        print(k,len(s))
        np.save(destino/(k+'.npy'),s)
    print('Matriz local de E,N a u,v',M)
if __name__=='__main__':extraer(*map(Path,sys.argv[1:4]))
