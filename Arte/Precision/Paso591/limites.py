"""Contraste local del lado alto entre la puerta y la iglesia. Sin identificadores de fincas."""
from base import *
from zipfile import ZipFile
from xml.etree import ElementTree as ET
def recorte(ruta):
    caja=sh.box(-33,78.5,-8.60,104)
    x0,y0,x1,y1=caja.bounds
    partes={k:sh.Polygon(a[0],a[1:]) for k,(_,a)in enumerate(parts)if min(np.linalg.norm(np.array(a[0])-[-20,92],axis=1))<40}
    piezas=[]
    with ZipFile(ruta)as z:
        gml=next(n for n in z.namelist()if n.lower().endswith('.cadastralparcel.gml'))
        for _,e in ET.iterparse(z.open(gml)):
            if not e.tag.endswith('}CadastralParcel'):continue
            for q in e.findall('.//{*}PolygonPatch'):
                rings=[np.fromstring(a.text,sep=' ').reshape((-1,2))-[437250,4572050] for a in q.findall('.//{*}posList')]
                a,b=rings[0].min(axis=0);u0,v0=rings[0].max(axis=0)
                if a>x1 or b>y1 or u0<x0 or v0<y0:continue
                p=sh.Polygon(rings[0],rings[1:])
                if p.intersection(caja).area<.01:continue
                ids=[k for k,f in partes.items()if f.intersection(p).area>.65*f.area]
                piezas.append((p,ids))
            e.clear()
    p,= [p for p,ids in piezas if p.contains(sh.Point(-18,91))]
    camino=p.boundary.intersection(sh.box(-27.6,79.7,-8.25,99))
    print('SHA',sha(ruta),len(piezas))
    print(sh.get_coordinates(camino).round(5).tolist())
    return p
if __name__=='__main__':recorte(Path(sys.argv[1]))
