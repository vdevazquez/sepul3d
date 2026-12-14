"""Eje local del despiece de BA01. Solo varían las coordenadas UV."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from scipy.ndimage import gaussian_filter1d
destino=Path(__file__).parent.resolve()
sys.path.insert(0,str(destino.parent))
from lectura import xy
def eje(texto,suavizado):
    datos=np.loadtxt(texto,delimiter=';',skiprows=1,usecols=(0,4,5))
    s,vd,vi=datos.T
    assert np.all(np.diff(s)==1) and np.all(vd<vi)
    # Prolongación simétrica respecto de las cabeceras para no forzar tangentes.
    p=xy(s,(vd+vi)*.5)
    margen=39
    u=np.vstack((2*p[0]-p[margen:0:-1],p,2*p[-1]-p[-2:-margen-2:-1]))
    q=gaussian_filter1d(u,suavizado,axis=0)[margen:-margen]
    return np.round(q,5)
def datos(suavizado=6.65):
    texto=destino.parent/'Secciones.csv'
    e=eje(texto,suavizado)
    return dict(id='BA01',periodo=2.16,origen_uv=[0.,0.],hileras=16,columnas=10,
        eje=e.tolist(),suavizado_m=suavizado,secciones_sha256=hashlib.sha256(texto.read_bytes()).hexdigest())
if __name__=='__main__':
    d=datos()
    (destino/'Hiladas.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    print(len(d['eje']),'estaciones métricas para las juntas. Sin cambios en el terreno.')
