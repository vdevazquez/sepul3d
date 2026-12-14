"""Normal de tangente por diferencias centrales y su reconstrucción tras XY8."""
from pathlib import Path
import numpy as np
from PIL import Image
import json,hashlib,os
D=Path(os.environ.get('FABRICA',Path(__file__).resolve().parent))
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def n(x):return np.asarray(x).round(7).tolist()
def comprobar(carpeta):
    f=D/carpeta
    r=json.loads((f/'Mapas.json').read_text(encoding="utf-8"))
    huella=sha(f/'Altura.png')
    assert huella==r['sha256']['Altura.png']
    with Image.open(f/'Altura.png')as imagen:im=np.asarray(imagen).astype(float)
    assert list(im.shape[::-1])==r['tamano_px']
    x,y=np.divide(im.shape[::-1],[r['ancho_m'],r['fondo_m']])
    p=np.pad(im,1,mode='wrap'if r['repetir']else'edge')
    A=r['relieve_m']/(255*2)
    dx=(p[1:-1,2:]-p[1:-1,:-2])*x*A
    dy=(p[2:,1:-1]-p[:-2,1:-1])*y*A
    nz=np.sqrt(1./(1.+dx*dx+dy*dy));nx,ny=dx*nz,dy*nz
    # Invertir un eje en ambos vectores no altera el error angular.
    def cuantizar(u):return np.rint((1+u)*127.5)/127.5-1
    qx,qy=map(cuantizar,[nx,ny])
    qz=np.sqrt(np.clip(1.-qx*qx-qy*qy,0,1))
    producto=(nx*qx+ny*qy+nz*qz)/np.sqrt(qx*qx+qy*qy+qz*qz)
    ang=np.rad2deg(np.arccos(np.clip(producto,-1.,1.)))
    assert qz.min()>0 and ang.max()<2.
    return dict(altura=huella,ficha=sha(f/'Mapas.json'),muestras=im.size,z_minima=n(nz.min()),z_reconstruida_minima=n(qz.min()),
            z_nula=int(np.count_nonzero(qz==0)),error_grados=n(np.percentile(ang,[50,99,99.9,100])))
def ejecutar():
    informe=dict(metodo='L8 lineal. Diferencias centrales por metro horizontal y vertical. Normal de tangente normalizada, XY redondeados al entero más próximo sobre 255 y Z positiva reconstruida. Error angular en P50, P99, P99,9 y máximo. Verifica los datos en CPU antes de la compresión o el sombreado de cada motor.',
                 script=sha(Path(__file__)),mapas={})
    for k in ('Regidor','Torreones'):
        s=comprobar(k)
        print(k,s['z_minima'],s['error_grados'])
        informe['mapas'][k]=s
    (D/'Normales.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':ejecutar()
