"""Conserva retornos de la tesela 437-4573 para la Puerta y el costado del jardín."""
from base import *
import laspy
def recortar(carpeta):
    ficha=next(q for q in leer(D.parent/'Teselas_2025.json')if '437-4573' in q['nombre'])
    ruta=carpeta/ficha['nombre']
    if not ruta.is_file():ruta=carpeta/'PNOA_2025_437_4573.laz'
    assert ficha['sha256']==sha(ruta)
    l=laspy.read(ruta)
    x=np.asarray(l.x)-437250
    y=np.asarray(l.y)-4572050
    z=np.asarray(l.z)-900
    for nombre,(x1,y1,x2,y2)in [('Boca',(-9,67,9,81)),('Jardin',(-39,78,-7,115))]:
        sel=(x>=x1)&(x<=x2)&(y>=y1)&(y<=y2)&~np.asarray(l.withheld,dtype=bool)
        rows=[['x','y','z','clase','retorno','total','tiempo_gps','origen','canal','angulo','intensidad','rojo','verde','azul','nir']]
        campos=[np.asarray(l[k])[sel] for k in ('classification','return_number','number_of_returns','gps_time','point_source_id','scanner_channel','scan_angle','intensity','red','green','blue','nir')]
        for v in zip(x[sel],y[sel],z[sel],*campos):
            rows.append([round(float(t),3) for t in v[:3]]+list(map(int,v[3:6]))+[float(v[6]),int(v[7]),int(v[8]),round(float(v[9])*.006,3)]+list(map(int,v[10:])))
        tabla(D/(nombre+'.csv'),rows)
        print(nombre,int(sel.sum()),sha(D/(nombre+'.csv')))
if __name__=='__main__':recortar(Path(sys.argv[1]))
