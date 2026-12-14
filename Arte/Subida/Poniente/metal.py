"""Medición local de poniente. Las fotos se consultan intactas y no se copian."""
from pathlib import Path
import os,json,csv,hashlib
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter1d
from scipy.signal import find_peaks
import sys
sys.path.insert(0,str(Path(os.getenv('OP',Path(__file__).resolve().parent.parent/'Frentes/Bordes/Pavimento/OpticaPuertas'))))
from optica import np,Camara,ROOT
from observaciones import PUNTOS_O
from geometria import plano
from perfiles import BANDAS_O
def load(n):return json.loads((ROOT/n).read_bytes())
A=load('Ajustes.json')['O']
G=load('Geometria.json')
L={int(t['id']):t for t in csv.DictReader((ROOT/'Fuentes.csv').open(),delimiter=';')}
def getcam(n,v='comun'):
    q=A[v]['camaras'][str(n)]
    return Camara(np.r_[q['centro_sez'],q['angulos']],[q['f'],q['k']],n,np.array(q['centro_px'])-[480.,360.])
def foto(n):
    base=Path(os.environ['FOTOS_PONIENTE'])
    src=base/L[n]['titulo']
    if not src.is_file():src=base/f'{n}_url.jpg'
    assert hashlib.sha256(src.read_bytes()).hexdigest()==L[n]['sha256']
    a=np.array(Image.open(src))
    return a.mean(axis=2),a.shape[1]/960.
def muestra(n,datos,x,y):
    a,r=datos
    return map_coordinates(a,np.array([y*r-.5,x*r-.5]),order=1)
def vertical(n,datos,xab,yab,ref,step=.125,v='comun'):
    c=getcam(n,v)
    x=np.arange(*xab,step)
    y=np.arange(*yab,.20)
    X,Y=np.meshgrid(x,y)
    # Las columnas siguen los haces de rayos anteriores a la distorsión radial.
    orig=c.inversa(np.c_[x,x*0+ref])
    fin=c.R[:2,2]/c.R[2,2]
    q=(Y-c.c[1])/c.f
    for k in range(4):
        u=orig[None,:,0]+(fin[0]-orig[None,:,0])/(fin[1]-orig[None,:,1])*(q-orig[None,:,1])
        d=1.+c.k*(u*u+q*q)
        q=(Y-c.c[1])/(c.f*d)
    U=c.c[0]+c.f*u*d
    return x,y,muestra(n,datos,U,Y)
if __name__=='__main__':
 for n in (19,17):
    tab=((439,520),(547,637),592)if n==19 else ((189,222),(434,502),470)
    datos=foto(n)
    x,y,p=vertical(n,datos,*tab)
    s=1.65 if n==19 else .68
    for i,cut in enumerate([np.ones(len(y),bool),y<np.mean(y)-3,y>np.mean(y)+5]):
        a=gaussian_filter1d(p,.12*8,axis=1)-gaussian_filter1d(p,s*8,axis=1)
        b=np.median(a[cut],axis=0)
        print(n,i,'desv',round(b.std(),2))
        for sign in [-1,1]:
            idx=find_peaks(sign*b,prominence=b.std()*.55,distance=3*s*4)[0]
            print('signo',sign,np.round(np.c_[x[idx],b[idx]],1).tolist())
