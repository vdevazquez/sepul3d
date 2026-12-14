"""Recorte local de la tesela PNOA 437-4573 para el encuentro de las partes 0583 y 0584."""
import csv, json, hashlib, argparse
from pathlib import Path
import numpy as np
import laspy

D=Path(__file__).resolve().parent
def sha(f):
    with open(f,'rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
def recortar(carpeta):
    ficha=next(q for q in json.loads((D.parent/'Teselas_2025.json').read_text()) if '437-4573' in q['nombre'])
    ruta=carpeta/ficha['nombre']
    if not ruta.is_file():ruta=carpeta/'PNOA_2025_437_4573.laz'
    assert ficha['sha256']==sha(ruta)
    l=laspy.read(ruta)
    x=np.asarray(l.x)-437250
    y=np.asarray(l.y)-4572050
    z=np.asarray(l.z)-900
    sel=(x>=-0.5)&(x<=12)&(y>=59)&(y<=74)&~np.asarray(l.withheld,dtype=bool)
    with (D/'Observaciones.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,delimiter=';')
        out.writerow(['x','y','z','clase','retorno','total','tiempo_gps','origen','canal','angulo','intensidad','rojo','verde','azul','nir'])
        campos=[np.asarray(l[k])[sel] for k in ('classification','return_number','number_of_returns','gps_time','point_source_id','scanner_channel','scan_angle','intensity','red','green','blue','nir')]
        for v in zip(x[sel],y[sel],z[sel],*campos):
            out.writerow([round(float(t),3) for t in v[:3]]+list(map(int,v[3:6]))+[float(v[6]),int(v[7]),int(v[8]),round(float(v[9])*.006,3)]+list(map(int,v[10:])))
    print(ficha['nombre'],int(sel.sum()),sha(D/'Observaciones.csv'))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('carpeta',type=Path)
    recortar(p.parse_args().carpeta)
