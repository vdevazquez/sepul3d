"""Dos ventanas métricas del sector norte. No conserva ni descarga los brutos.

LIDAR_2018 y LIDAR_2025 apuntan a los LAZ documentados en Techos/Fernan12.
El paquete no contiene los LAZ. Se verifican sus firmas antes de calcular cotas.
"""
from pathlib import Path
import hashlib,os
import numpy as np
import laspy
FIRMAS={2018:'459f36d26eb48644b53defd12e322a8b109398cff7403ac629ce88ea81122900',
        2025:'b3045b595c2072013df96e2b82339e80076faafc784068c0cbeb44eec6fb1af8'}

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def archivo(ano):
    key='LIDAR_'+str(ano)
    if key not in os.environ:raise ValueError(f'Define {key} con la ruta al LAZ original')
    path=Path(os.environ[key])
    if sha(path)!=FIRMAS[ano]:raise ValueError(f'Comprueba la versión del LAZ {ano}')
    return path

def ventana(ano,xmin,xmax,ymin,ymax):
    """x y z clase tiempo en 2018. x y z clase intensidad r g b en 2025.
    Equivale a la lectura de Entrada/Segunda en 2018 y Nube/recortar.py en 2025.
    """
    path=archivo(ano)
    trozos=[]
    with laspy.open(path,laz_backend=laspy.LazBackend.Lazrs)as laz:
        if ano==2018:assert laz.header.global_encoding.gps_time_type==1
        assert np.all(laz.header.mins[:2]<=[437250+xmin,4572050+ymin])
        assert np.all(laz.header.maxs[:2]>=[437250+xmax,4572050+ymax])
        for seg in laz.chunk_iterator(350000):
            x=np.asarray(seg.x)-437250
            y=np.asarray(seg.y)-4572050
            if ano==2025:x=x.astype('float32');y=y.astype('float32')
            sel=(x>xmin)&(x<xmax)&(y>ymin)&(y<ymax)&~np.asarray(seg.withheld,dtype=bool)
            c=np.asarray(seg.classification)
            if ano==2025:sel&=c!=7
            if not sel.any():continue
            z=np.asarray(seg.z)[sel]-900
            if ano==2018:
                trozos.append(np.c_[x[sel],y[sel],z,c[sel],np.asarray(seg.gps_time)[sel]])
            else:
                trozos.append(np.c_[x[sel],y[sel],z.astype('float32'),c[sel],
                       seg.intensity[sel],seg.red[sel]//256,seg.green[sel]//256,seg.blue[sel]//256])
    return np.vstack(trozos).astype('float64')
