"""Color de cubierta a partir de las dos fuentes georreferenciadas originales.
No se infiere un material solo por el color. La hipótesis de teja exige tono
compatible en alguna fuente, pendiente y evidencia distribuida por la huella.
"""
from red import *
from PIL import Image
class Foto:
    def __init__(self):
        d=a/'Referencias/IGN'
        self.centro=np.asarray(Image.open(d/'PNOA_2023_07_25cm.jpg').convert('RGB'))
        self.tiles={}
        for i in [-1,1]:
            for j in [-1,1]:
                n=('N'if j>0 else'S')+('E'if i>0 else'O')
                self.tiles[i,j]=np.asarray(Image.open(d/('Villa/'+n+'3016.jpg')).convert('RGB'))
    def extraer(self,pts):
        q=pts[:,:2]
        datos=np.empty((len(q),3),dtype='u1')
        def muestrear(imagen,uv):
            h,w=imagen.shape[:2]
            ix,iy=np.floor(np.clip(uv,0,.999999)*[w,h]).astype(int).T
            return imagen[iy,ix]
        casco=np.max(abs(q),axis=1)<216
        datos[casco]=muestrear(self.centro,q[casco]*[1,-1]/450+.5)
        for (i,j),v in self.tiles.items():
            idx=(~casco)&(np.where(q[:,0]<0,-1,1)==i)&(np.where(q[:,1]<0,-1,1)==j)
            datos[idx]=muestrear(v,(q[idx]-[375*i,375*j])*[1,-1]/754+.5)
        return datos
def pixeles(p,er=.45,paso=.25):
    pol=p.buffer(-er,join_style='mitre')
    x0,y0,x1,y1=p.bounds
    xs=np.arange(np.floor(x0/paso)+.5,np.ceil(x1/paso),dtype=float)*paso
    ys=np.arange(np.floor(y0/paso)+.5,np.ceil(y1/paso),dtype=float)*paso
    xy=np.stack(np.meshgrid(xs,ys),axis=-1).reshape(-1,2)
    return xy[contains_xy(pol,xy[:,0],xy[:,1])]
def tinte(c):
    if not len(c):return np.array([0.,0.,0.]),0.,0.,0.
    x=np.asarray(c,dtype=float)
    R,G,B=x.T
    sat=(R-B)/np.maximum(R+G+B,50)
    calido=(R>1.085*G)&(R>1.13*B)&(sat>.045)&(G<1.46*B+22)&(R>71)&(G>47)
    pct=float(np.mean(calido))
    verde=(G>1.07*R)&(B<G*.94)
    no=~verde
    if sum(no)<4:no=np.ones(len(x),bool)
    return np.percentile(x[no],56,axis=0).round(),pct,float(np.mean(verde)),float(np.std(np.mean(x,axis=1)))
def rasgos(origen,destino):
    todo,buenas,iniciales=regiones()
    foto=Foto();tabla={}
    aux=np.load(origen/'Auxiliares.npz')
    with np.load(origen/'Nuevas.npz')as f:
        for i in todo+buenas:
            p=huella(i);q=f[str(i)]
            it,_,_=separacion(i,q)
            if len(it)<6:
                q=aux[str(i)]
                it,_,_=separacion(i+4093,q)
            orto=pixeles(p)
            if len(orto)<6:orto=pixeles(p,.1)
            rgb=foto.extraer(orto)
            c,x,v,s=tinte(rgb)
            l,y,vl,sl=tinte(q[it,3:6])
            tabla[i]=dict(orto=c.astype(int).tolist(),retorno=l.astype(int).tolist(),puntos=[len(orto),len(it)],
                calido=[round(k,3)for k in (x,y)],verde=[round(k,3)for k in (v,vl)],desviacion=[round(k,2)for k in(s,sl)])
    escribir(destino/'Tonos.json',tabla)
    for k in ('orto','retorno','calido','verde','desviacion'):
        datos=np.asarray([h[k]for h in tabla.values()])
        print(k,np.percentile(datos,[5,20,50,80,95],axis=0).round(2).tolist())
    for i in [510,373,517,536,523,1115,971,839,693,423]:print(i,*tabla[i].values())
if __name__=='__main__':rasgos(Path(sys.argv[1]),Path(sys.argv[2]))
