"""Contraste local de las aristas al sur de Los Fueros. Sin identificadores de fincas."""
from base import *
from zipfile import ZipFile
from xml.etree import ElementTree as ET
def recorte(ruta):
    caja=sh.box(-20,-55,25,-38)
    x0,y0,x1,y1=caja.bounds
    partes={k:sh.Polygon(a[0],a[1:]) for k,(_,a)in enumerate(parts)if min(np.linalg.norm(np.array(a[0])-[4,-44],axis=1))<40}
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
    print('SHA',sha(ruta),len(piezas))
    for p,ids in piezas:
        linea=p.boundary.intersection(caja)
        print(ids,sh.get_coordinates(linea).round(5).tolist())
if __name__=='__main__':recorte(Path(sys.argv[1]))
