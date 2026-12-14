"""Fotointerpretación propia. Sin fotografías, texturas ni geometría externa.
Los puntos elegidos del dron son observaciones aproximadas en el plano aparente.
Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda.
"""
from pathlib import Path
import math,csv,sys,json,hashlib
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
aqui=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(aqui.parent))
from lectura_moviles import raiz,geom,piso,leer,proyectar
P=leer(geom/'control_carcel.json')
D=np.array(P['control_xy_por_indice']+[[47.35,-20.64]])
fichas={}
with (geom/'Carcel.csv').open(encoding='utf-8-sig',newline='')as f:
    for r in csv.DictReader(f,delimiter=';'):
        fichas[r['id']]=np.array([float(r[k])for k in ['d0_m_est','d1_m_est','z0_local_m_est','z1_local_m_est']])
def cara(a,b):
    e=D[a];r=D[b]-e
    u=r/np.linalg.norm(r)
    return e,u,np.r_[u[1],-u[0]]
def xyz(a,b,x,v,h):
    e,u,n=cara(a,b)
    return np.r_[e+u*x+n*v,h]
def lectura():
    # Apoyos exteriores por DGC, LiDAR y rendimiento de los huecos ajustados en 2016.
    p=[]
    for i,base,cima,h in [(2,[157,227],[108,42],88.015),(3,[182,233],[149,42],88.015),(4,[302,294],[300,85],87.964),(8,[519,131],[553,4],87.99)]:
        x,y=D[i]
        p.append((f'{i} · rasante',np.r_[x,y,piso(x,y)],base,[3,4]))
        # Unión aparente de los vuelos, frente al plano catastral.
        a,b={2:(0,3),3:(2,4),4:(3,5),8:(5,8)}[i]
        n=cara(a,i)[2]
        m=cara(i,b)[2] if b!=i else n
        proy=(n+m)*.211/(1+np.dot(n,m))
        p.append((f'{i} · cornisa',np.r_[x+proy[0],y+proy[1],h-.04],cima,[2,2]))
    for id,a,b,c1,c2 in [
        ('L_P1_D',0,2,[89,180],[109,135]),
        ('L_PB_reja',0,2,[20,252],[59,230]),
        ('L_PB_portal',0,2,[115,239],[146,191]),
        ('F_P1_izquierda',3,4,[171,147],[176,137]),
        ('F_P1_derecha',3,4,[266,194],[280,181]),
        ('F_P1_balcon',3,4,[223,189],[242,158]),
        ('F_P2_izquierda',3,4,[202,89],[210,75]),
        ('F_P2_derecha',3,4,[244,103],[255,83]),
        ('F_PB_portal',3,4,[222,253],[253,225]),
        ('F_placa',3,4,[271,240],[278,235])
    ]:
        x,X,z,Z=fichas[id]
        for j,(u,h,C) in enumerate([(x,z,c1),(X,Z,c2)]):
            p.append((id+' · '+str(j),xyz(a,b,u,.079,h),C,[3,4]))
    return p
def alero(p):
    perfiles=[]
    control=[]
    for j,(a,b) in enumerate([(4,5),(5,8)]):
        e,u,n=cara(a,b); d1=(p[:,:2]-e)@u;d2=(p[:,:2]-e)@n
        m=(d1>0)&(d1<np.linalg.norm(D[b]-e))&(d2>-.6)&(d2<.8)&(p[:,2]>87.0)&(p[:,2]<88.8)
        q=np.c_[d1[m],d2[m],p[m,2]]
        q=q[np.argsort(q[:,0])]
        h=np.linalg.norm(D[5]-D[4]); s=q[:,0]/np.linalg.norm(D[b]-e)
        g=np.c_[1-s,s,np.zeros_like(s),q[:,1],np.zeros_like(s)] if j==0 else np.c_[np.zeros_like(s),1-s,s,np.zeros_like(s),q[:,1]]
        perfiles.append((g,q[:,2]))
        control.append(dict(arista='F0542-00-0'+str(30-j),n=len(q),desde_m=round(float(q[0,0]),4),hasta_m=round(float(q[-1,0]),4),rango_Z_m=np.percentile(q[:,2],[0,50,100]).round(4).tolist(),ecos_u_v_z_m=q.round(4).tolist()))
    A=np.vstack([q[0]for q in perfiles]);z=np.concatenate([q[1]for q in perfiles])
    def estimar(ids):
        return least_squares(lambda r:(A@r-z)[ids]/.027,[87.95,87.97,87.96,-.3,-.25],loss='soft_l1').x
    sol=estimar(slice(None))
    variaciones=np.array([estimar(np.arange(len(z))!=i)for i in range(len(z))])
    def e(v):return np.percentile(abs(v),[0,50,95,100]).round(5).tolist()
    return dict(observacion=control,altura_teja_plano_DGC_y_pendiente_por_tramo=sol.round(5).tolist(),exclusion_un_eco=np.percentile(variaciones,[0,100],axis=0).round(5).tolist(),residuos_m=e(A@sol-z))
def resolver(f0=440,esc=60,omitido=-1):
    entradas=lectura()
    nombres,a,c,w=map(np.array,zip(*entradas))
    def error(r):
        dem=proyectar(r[:6],a,r[6],[300,150.5])
        d=(dem-c)/w
        if omitido!=-1:d=np.delete(d,omitido,axis=0)
        return np.r_[d.flatten(),r[5]/.05,(r[6]-f0)/esc]
    r=least_squares(error,[34,-50,93,0.,-.43,0.,f0],bounds=([15,-94,83,-1.2,-1.,-.15,175],[49,-38,119,1.2,.35,.15,860]),loss='soft_l1')
    return r.x
def mundo(r,u,v,depth=.06,ab=(4,5)):
    x,y,z,az,el,bank,f=r
    ray=np.r_[(u-300)/f,1,(150.5-v)/f]@Rotation.from_euler('ZYX',[az,bank,el]).as_matrix().T
    e,t,n=cara(*ab)
    p=r[:3]+ray*((depth-(r[:2]-e)@n)/(ray[:2]@n))
    return np.r_[(p[:2]-e)@t,p[2]]
