"""Recupera el canal infrarrojo cercano (NIR) en el orden de extraer.py.
Los valores de los canales de imagen suponen coloración del producto LAZ.
El cociente indica contraste espectral aparente, no reflectancia calibrada.
"""
from pathlib import Path
import sys,laspy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from datos import *
from relieve import evaluar
from decodificar import extraer as abrir,terreno
def recuperar(raiz,muestras,salida):
    puntos=leer_muestras(muestras)
    par=leer(casa/'Muestras.json')
    nir=np.lib.format.open_memmap(salida,'w+',dtype='u1',shape=(len(puntos),))
    k=0
    for parte in par['teselas']:
        ruta=raiz/parte['archivo'];assert sha(ruta)==parte['sha256']
        with laspy.open(ruta)as f:
            n0=k
            for q in f.chunk_iterator(500000):
                x=np.rint((np.asarray(q.x)-437250)*1000).astype(np.int32)
                y=np.rint((np.asarray(q.y)-4572050)*1000).astype(np.int32)
                m=(np.abs(x)<=750000)&(np.abs(y)<=750000)&(np.asarray(q.withheld)==0)
                n=int(m.sum())
                if not n:continue
                l=k+n;p=puntos[k:l]
                assert np.array_equal(x[m],p['E'])and np.array_equal(y[m],p['N'])
                assert np.array_equal(np.rint((np.asarray(q.z)[m]-900)*1000),p['Z'])
                assert np.array_equal(q.red[m]//256,p['rgb'][:,0])
                nir[k:l]=q.nir[m]//256;k=l
        assert k-n0==parte['usados'];print(parte['archivo'],k,flush=True)
    nir.flush();assert k==len(puntos)
    co=dict(origen=par['sha256_npy'],canal='nir',sha256=sha(salida),muestras=k,
        contraste='(NIR – rojo) / (NIR + rojo) a 8 bits. Solo se usa como indicio en el entorno de una forma 3D y de retornos múltiples. Se omiten entradas sin NIR o sin rojo.',
        distribucion={})
    for clase in [2,3,4,5,6,12]:
        m=puntos['clase']==clase
        r=puntos['rgb'][m,0].astype(np.float32);i=nir[m].astype(np.float32)
        ok=(r>0)&(i>0);k=(i[ok]-r[ok])/(i[ok]+r[ok])
        co['distribucion'][str(clase)]=dict(total=len(r),validos=len(k),p10_p50_p90=np.percentile(k,[10,50,90]).round(4).tolist())
    escribir(Path(__file__).with_name('Infrarrojo.json'),co)
    print(co['distribucion'])
if __name__=='__main__':recuperar(*map(Path,sys.argv[1:4]))
