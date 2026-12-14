"""Lectura de la cubierta norte de la Casa Consistorial sobre la nube de 2025.
Se leen los dos LAZ de 437 y no se redistribuyen puntos.
"""
from pathlib import Path
import numpy as np
import sys,json
base=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(base.parent))
from lectura_moviles import piso,proyectar
leer=lambda p:json.loads(p.read_text('utf8'))
G=np.array(leer(base.parents[2]/'BaseOriginal'/'Base_Sepulveda'/'Volumenes_Catastro.json')[551][1][0])
A=G[2];W=np.linalg.norm(G[1]-A);T=(G[1]-A)/W;N=np.array([-T[1],T[0]])
R=np.stack([T,N]);P=(G-A)@R.T
def xyz(s,v,z):
    return np.r_[A+s*T+v*N,z]
def svz(x,y,z):
    return np.r_[(np.array([x,y])-A)@R.T,z]
def F(s,v):return -.0004*s+.5142*v+84.9156
def B(s,v):return -.03134*s-.51193*v+90.4535
def ridge(s):return (5.5379-.03094*s)/1.02613
def nube(path):
    import laspy
    bloques=[]
    for id in [4573,4572]:
        archs=leer(base.parents[1]/'Precision'/'Teselas_2025.json')
        ref=next(d for d in archs if f'437-{id}' in d['nombre'])
        file=path/ref['nombre']
        if not file.exists():file=path/f'PNOA_2025_437_{id}.laz'
        import hashlib
        assert hashlib.sha256(file.read_bytes()).hexdigest()==ref['sha256'],str(file)
        with laspy.open(file)as fich:
            for d in fich.chunk_iterator(1_000_000):
                x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
                m=(x>24)&(x<50)&(y>-62)&(y<-35)&(z>80)&(z<101)
                u,v=((np.c_[x[m],y[m]]-A)@R.T).T
                q=np.column_stack([u,v,z[m]]+[np.asarray(a)[m]for a in (d.classification,d.intensity,d.point_source_id,d.red,d.green,d.blue,d.nir)])
                bloques.append(q[(q[:,0]>-4)&(q[:,0]<18)&(q[:,1]>-2)&(q[:,1]<13)])
    return np.vstack(bloques)
if __name__=='__main__' and len(sys.argv)==3:
    np.save(sys.argv[2],nube(Path(sys.argv[1])))
