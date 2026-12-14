"""Descompone el término de transición entre MDT05 y rasante de las dos bocas."""
from base import *
from scipy.ndimage import map_coordinates
datos=observaciones('Boca')
c2=datos[datos[:,3]==2,:3].astype('float32').astype(float)
kdt=cKDTree(c2[:,:2])
mdt=np.array(leer(S/'MDT05.json'),dtype=float)-900
def estimar(p):
    # Repetición acotada de Nube/superficie.py sobre este recorte. Fuera de la puerta no se usa.
    d,k=kdt.query(p,14)
    z=c2[k,2];ds=c2[k,:2]-p[:,None,:]
    X=np.concatenate([np.ones((*k.shape,1)),ds],axis=-1)
    w0=np.exp(-np.square(d/np.maximum(.68,d[:,0:1]+.38)))
    med=np.median(z[:,:7],axis=1)
    w=w0/(1+np.square((z-med[:,None])/.55))
    for _ in range(3):
        B=X.transpose(0,2,1)*w[:,None,:]
        coef=np.linalg.solve(B@X+np.diag([.0000001,.02,.02]),B@z[...,None])
        w=w0/(1+np.square(((z-(X@coef)[...,0])/.145)))
    local=np.clip(coef[:,0,0],z[:,:6].min(1)-.04,z[:,:6].max(1)+.04)
    rural=map_coordinates(mdt,[(747.5-p[:,1])/5,(747.5+p[:,0])/5],order=1)
    t=np.clip((d[:,0]-.54)/.88,0,1)
    h=local*(1-t)+med*t
    a=np.clip((3.5-d[:,0])/2.3,0,1);a=a*a*(3-2*a)
    return a*h+(1-a)*rural,d[:,0],rural,1-a
def mezcla(p):
    s,r=dls(p).T
    h,dist,rural,peso=estimar(p)
    def entre(l):
        x=[estimar(d0+u*m+l[:,None]*v)[0]for m in (L,R0)]
        return x[0]+(x[1]-x[0])*(s-L)/(R0-L),x
    # Todos los candidatos están entre las secciones de apoyo y más allá de los
    # 2,50 m, donde ya se anuló la primera interpolación de ancho simétrico.
    assert (r.min()>=2.5 and s.min()>=L and s.max()<=R0)
    alpha=np.clip((r-1.82)/.7,0,1)
    h1,x1=entre(.84+alpha*(np.clip(r,.84,2.18)-.84))
    a=np.clip((3.48-r)/.65,0,1)*np.clip((dist-.75)/.36,0,1)
    w=a*a*(3-2*a)
    actual=h+w*(h1-h)
    return dict(s=s,r=r,d2=dist,mdt05=rural,peso_mdt05=peso,peso_apoyos=w,actual=actual,
         z_s1_48=x1[0],z_s8_05=x1[1],extension=h1)
huellas=[sh.Polygon(parts[k][1][0])for k in [582,583,590]]
huella=sh.union_all([*huellas,*map(sh.Polygon,pies)])
vol=sh.union_all([*huellas,*map(sh.Polygon,muros)])
def candidatas():
    out=[]
    for x in np.arange(2.5,-4,-.5):
        for y in np.arange(71,75,.5):
            (s0,r0),=dls([[x,y]])
            if not(2.5<=r0<=4 and L<=s0<=R0):continue
            if kdt.query([x,y])[0]<=.75:continue
            t=dominio(x,y)
            if not t.distance(fis)>.02:continue
            if t.difference(vol).area<.00001:continue
            out.append((x,y))
    return np.array(out)
if __name__=='__main__':
    puntos=candidatas();out=mezcla(puntos)
    print('cand',len(puntos))
    for i,(x,y)in enumerate(puntos):
        p=dominio(x,y);h=dem[indice(x,y)];norm=out['extension'][i]
        print(f'{x:5} {y:4} h {h:5} calc {out["actual"][i]:.3f} fin {norm:.3f} dif {norm-h:+.3f} c2 {out["d2"][i]:.2f} vis {p.intersection(vis).area:.5f} exterior {p.difference(vol).area:.5f} fis {p.intersection(fis).area:.4f} trans {p.difference(huella.buffer(.275)).area:.4f} A01 {p.intersection(A01).area:.4f}')
    print('A01',A01.area,vis.area,vis.intersection(A01).area,fis.area,fis.intersection(A01).area)
