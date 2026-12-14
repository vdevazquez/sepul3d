"""Empaquetado XYZ cm + RGB + clase conservando el origen geográfico en la cabecera del visor."""
import numpy as np,sys
from pathlib import Path
src=np.load(sys.argv[1])
idx=(src['c']!=12)&(abs(src['x'])<=151)&(src['y']>=-105)&(src['y']<=150)
# Orden espacial para reducir el tamaño sin eliminar retornos de las clases incluidas.
order=np.lexsort((src['y'][idx],src['x'][idx].astype(int)))
coord=np.stack([src[k][idx][order] for k in 'xyz'],axis=-1)
xyz=np.rint(coord*100).astype('<i2')
with (Path(__file__).parent/'puntos.xyzc').open('wb') as f:
 np.diff(xyz,axis=0,prepend=np.zeros((1,3),dtype='<i2')).T.copy().tofile(f)
 for k in 'rgbc':src[k][idx][order].astype('u1').tofile(f)
print(len(coord))
