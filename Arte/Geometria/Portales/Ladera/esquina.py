"""Cotejo aislado en el arranque de F0490-00-006. No altera la rasante en vigor."""
from pathlib import Path
import hashlib,numpy as np,sys,json
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent
G=P.parents[1]
A=G.parent
Ref=A/'Referencias/Entrada/Segunda'
def leer(p):return json.loads(p.read_text(encoding='utf-8'))
def firma(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def escribir(p,doc):p.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
origen=np.array([-55.93,-52.16])
t=np.array([11.35,2.52])
t/=np.linalg.norm(t)
n=np.array([t[1],-t[0]])
def ejes(xy):
    return ((xy[:,:2]-origen)@np.stack([t,n]).T).T
def xy(u,d):
    return origen+np.atleast_1d(u)[:,None]*t+np.atleast_1d(d)[:,None]*n
def superficie(s,pt):
    a=305.+2*np.c_[-pt[:,1],pt[:,0]]
    i,j=np.floor(a).astype(int).T
    u,v=(a-np.stack([i,j]).T).T
    return np.where(u+v<=1,(1-u-v)*s[i,j]+u*s[i+1,j]+v*s[i,j+1],
                    (u+v-1)*s[i+1,j+1]+(1-u)*s[i,j+1]+(1-v)*s[i+1,j])
def bloqueados(q):
    c=np.zeros((611,611),dtype=bool)
    pts=q[np.isin(q[:,3],[2,12])]
    for p in (pts,np.round(pts,2)):
        # Bloqueo reforzado si hay muestras en las líneas de la cuadrícula.
        for e in (-1e-7,1e-7):
            for f in (-1e-7,1e-7):
                i,j=np.floor(305+2*np.c_[-p[:,1],p[:,0]]+[e,f]).astype(int).T
                for a in (0,1):
                    for b in (0,1):c[i+a,j+b]=True
    return c
def limitar(q):
    return q[(abs(q[:,0]-origen[0])<12)&(abs(q[:,1]-origen[1])<12)]
def cargar(d):
    if d.suffix=='.npy':return limitar(np.load(d))
    # Las dos teselas de la campaña 2018, nombres completos del catálogo o abreviados.
    import laspy
    recortes=[]
    for registro in leer(Ref/'Contraste.json')['fuentes']:
        f=d/registro['nombre']
        if not f.exists():
            f=d/('436_'+registro['nombre'].split('436-')[1][:4]+'.laz')
        assert firma(f)==registro['sha256']
        with laspy.open(f) as entrada:
            for a in entrada.chunk_iterator(400000):
                x=np.asarray(a.x)-437250.
                y=np.asarray(a.y)-4572050.
                z=np.asarray(a.z)-900.
                c=np.asarray(a.classification)
                w=(abs(x-origen[0])<12)&(abs(y-origen[1])<12)&(np.asarray(a.withheld)==0)
                if np.any(w):
                    h=np.asarray(a.gps_time)
                    recortes.append(np.c_[x[w],y[w],z[w],c[w],h[w]])
    return np.vstack(recortes)
def calcular(s,r,q):
    # La campaña de 2018 etiqueta esta porción como edificio, incluso en el nivel de la calle.
    u,d=ejes(q);ee=(u>=-2.)&(u<=3.5)&(d>=.7)&(d<=3.5)&(q[:,2]>74.8)&(q[:,2]<76.6)
    antiguos=q[ee];assert (antiguos[:,4]>220.e6).all()
    f=leer(Ref/'Registro.json')
    sesgo=f['fechas']['2018-09-13']['suelo']['directos_25m']['mediana_m']
    a,b=ejes(r);c=(a>=-3)&(a<=3.5)&(b>=1.5)&(b<4.5)&(r[:,2]>74.8)&(r[:,2]<76.6)&(r[:,3]==2)
    nuevos=r[c]
    # Control en 2018 de observaciones próximas a la esquina. Se excluyen del ajuste.
    cons,prof=ejes(antiguos)
    revisados=antiguos[prof<1.8]
    usados=antiguos[prof>=1.8].copy()
    usados[:,2]+=sesgo
    m=np.vstack([usados[:,:3],nuevos[:,:3]])
    i,j=ejes(m)
    mat=np.c_[np.ones(len(i)),i,j]
    sol=least_squares(lambda x:mat@x-m[:,2],[75.34,.06,-.02],loss='soft_l1',f_scale=.045).x
    nodos=np.argwhere(~bloqueados(r))
    pt=np.c_[nodos[:,1]-305,305-nodos[:,0]]*.5
    u,d=ejes(pt);z=s[tuple(nodos.T)]
    fz=sol[0]+u*sol[1]+d*sol[2]
    mod=(u>=.3)&(u<3.5)&(d>-.57)&(d<.96)&(z-fz>.15)
    nod=nodos[mod]
    S=s.copy();S[tuple(nod.T)]=np.round(fz[mod],6)
    cambios=[[int(a),int(b),float(s[a,b]),float(S[a,b])]for a,b in nod]
    resp=r[np.isin(r[:,3],[2,12])]
    for muestras in (resp,np.round(resp,2)):assert np.array_equal(superficie(s,muestras),superficie(S,muestras))
    ajuste=dict(sesgo_m=sesgo,clase_2_de_2025=len(nuevos),franja_baja_2018=len(usados),
        reserva_2018=len(revisados),coeficientes_z_u_d_m=sol.round(8).tolist())
    return S,cambios,ajuste,usados,nuevos,revisados
if __name__=='__main__':
    fuente=A/'Nube/suelo2025.json'
    s=np.array(leer(fuente))
    Q=cargar(Path(sys.argv[1]))
    pp=np.load(sys.argv[2])
    R=limitar(np.stack([pp[k]for k in 'xyzc'],axis=1))
    S,cambios,*_=calcular(s,R,Q)
    f=leer(Ref/'Registro.json')
    doc=dict(credito=f['credito'],control=f['control'],ensayo='Hipótesis separada para comparar el contacto en C91. Sin incorporar a mallas ni a los motores.',
        sha256_suelo_base=firma(fuente),columnas=['fila','columna','z_antes_m','z_propuesta_m'],nodos=cambios)
    escribir(P/'Nodos_prueba.json',doc)
