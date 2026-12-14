"""Sistemas de coordenadas del último tramo y registro externo de cotas."""
from pathlib import Path
import numpy as np
import sys,os,json
D=Path(__file__).resolve().parent
SAL=Path(os.environ.get('RECTA_OUT',D)).resolve()
SAL.mkdir(exist_ok=True,parents=True)
S=Path(os.environ.get('S',D.parent)).resolve()
sys.path.insert(0,str(S/'Ladera'))
from nube import Vuelo,leer,serial,sha,red,recta,suelo,cuant,cta,CREDITO
from apoyo import zref,DZ
from datos import mundo
from scipy.optimize import least_squares
def escribir(nombre,d):
    (SAL/nombre).write_text(json.dumps(serial(d),ensure_ascii=False,indent=1,allow_nan=False)+'\n')
def entorno():
    return dict(crs='ETRS89 / UTM zona 30N, EPSG 25830. Metros desde (437250, 4572050, 900). S en planta desde Teatro sobre la vía 292662915. E positivo a la izquierda al subir.',
            credito=CREDITO+' Dirección General del Catastro, 40227, producto derivado sin carácter oficial. © colaboradores de OpenStreetMap · ODbL 1.0 · https://www.openstreetmap.org/copyright',
            fuentes={'medicion_desembarco':sha(S/'medicion_desembarco.json'),'registro':sha(S/'Tabicas/Fechas_2018.json')},
            registro_vertical_2018_m={k:DZ[k]for k in (70,71)})
PARC=leer(S/'medicion_desembarco.json')['parcela']
def xyzse(s,e,z):
    s,e,z=np.broadcast_arrays(np.asarray(s),np.asarray(e),np.asarray(z))
    return np.concatenate([mundo(s,e),z[...,None]],axis=-1)
def errores(z):
    if not len(z):return {'n':0}
    return dict(n=len(z),mediana_m=round(float(np.median(z)),6),mediana_abs_m=round(float(np.median(abs(z))),6),p95_abs_m=round(float(np.quantile(abs(z),.95)),6),rms_m=round(float(np.mean(z**2)**.5),6))
def grupos(x):
    return {int(i):int(cta(x==i))for i in np.unique(x)}
def distancia(s,e):
    return s-.12*e
def factorizar(z,base):
    return z-base@np.linalg.lstsq(base,z,rcond=None)[0]
