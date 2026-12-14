"""Contraste de la cubierta de la pieza contigua de 0554."""
from perfiles import *
from shapely.geometry import Polygon
q=numericos
def muestra_3d(p,techo):
    # Interpolación baricéntrica sobre las caras conservadas en JSON.
    # Los puntos no cubiertos quedan sin número en la matriz de control.
    xyz=np.array(techo['puntos'])
    z=np.full(len(p),np.nan)
    for r in np.array(techo['tri']):
        tri=xyz[r]
        xy=tri[:,:2]
        f=(p[:,0]>=xy[:,0].min()-.00001)&(p[:,0]<=xy[:,0].max()+.00001)&(p[:,1]>=xy[:,1].min()-.00001)&(p[:,1]<=xy[:,1].max()+.00001)
        if not f.any():continue
        idx=np.flatnonzero(f)
        uv=(p[f]-xy[0])@np.linalg.inv(xy[1:]-xy[0])
        w=np.c_[1-uv.sum(1),uv]
        ok=(w.min(1)>=-.00001)
        z[idx[ok]]=w[ok]@tri[:,2]
    return z
sys.path.insert(0,str(g/'Presencia'));import ensayo as e
i=554;r=np.array(cat[i][1][0]);fp=Polygon(r);a,b=r[0],r[5]
w=np.linalg.norm(b-a);t=(b-a)/w;n=np.array([t[1],-t[0]])
p18=ventana(2018,10,42,70,97)
p25=ventana(2025,10,42,70,97)
def sector4():
    for T,K in e.lote(g/'Techos/Casco_2025.glb',[],True):
        mask=np.isin(K,[e.tokens['F0554-00-005']+2*e.escala])
        if not mask.any():continue
        centro=T.mean(axis=1)
        normals=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
        cubierta=(normals[:,2]>1.e-8)&sh.contains_xy(fp,centro[:,0],centro[:,1])
        p=centro[cubierta];tops=T[cubierta]
        xy,rev=np.unique(tops.reshape(-1,3),axis=0,return_inverse=True)
        return dict(puntos=xy.tolist(),tri=rev.reshape((-1,3)).tolist()),T[mask]
techo,pared=sector4()
borde=np.unique(pared.reshape((-1,3)),axis=0)
borde=borde[borde[:,2]>74]
ub=(borde[:,:2]-a)@t
borde=np.c_[ub,borde][ub.argsort()]
def analitica(h):
    u=(h[:,:2]-a)@t;v=(h[:,:2]-a)@n
    r=h[:,2]
    f=(u>-.20)&(u<w+.20)&(v>-.7)&(v<1.5)
    d=sh.contains_xy(fp,h[:,0],h[:,1])
    z=muestra_3d(h[d,:2],techo)
    k=np.isfinite(z)
    c=h[d,3]==6
    adm=k&c&(h[d,2]>75)&(h[d,2]<80)
    qf=f&(v>-.54)&(v<.85)&(r>75.5)
    per=np.c_[u[qf],v[qf],h[qf,2:4]]
    return dict(interior=int(d.sum()),clase6=int(c.sum()),cotas_clase6=q(h[d,2][c]),ajustados=int(adm.sum()),residuo_z_absoluto=q(abs(z[adm]-h[d,2][adm])),n_fachada=int(qf.sum()),
                exterior_m=q(v[qf&(v>0)]),altura_exterior_m=q(r[qf&(v>0)]),frente_por_m=[q(r[qf&(u>=i)&(u<i+1)&(v>0)])for i in range(6)]),per
if __name__=='__main__':
    out=dict(ensayo='Lectura 0554 en Casco_2025, sin cambiar la malla',A=a.tolist(),B=b.tolist(),T=t.tolist(),N=n.tolist(),ancho=w,borde_uz=borde.round(6).tolist())
    for year,h in [(2018,p18),(2025,p25)]:
        res,per=analitica(h);out[str(year)]=res;print(year,res);print(np.round(per[per[:,0].argsort()],3)[:20])
    out['casco_sha256']=e.sha(g/'Techos/Casco_2025.glb');guardar('Corral554.json',out)
