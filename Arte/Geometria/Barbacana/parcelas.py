"""Contraste con Parcelas DGC INSPIRE 40227, sin publicar identificadores ni polígonos.
Entrada opcional por CLI, descarga local CP de agosto de 2026.
"""
import zipfile,xml.etree.ElementTree as ET
import numpy as np
from shapely.geometry import Polygon,LineString,box
from pathlib import Path
import json,csv,hashlib,sys
root=Path(__file__).parent.resolve().parent
r=json.loads((root.parent/'Precision'/'Barbacana'/'roturas.json').read_text(encoding="utf-8"))
line=lambda k:LineString([s[k][:2]for s in r['secciones']if s['integrar']])
lines={k:line(k)for k in ['pie','arranque','coronacion','banda']}
t=lines['arranque']
areas=[];count=0;patches=0
parts={}
with (root/'Tramos_DGC.csv').open(encoding='utf-8-sig',newline='')as f:
    for row in csv.DictReader(f,delimiter=';'):
        if row['anillo']!='0':continue
        k=int(row['parte'][-4:]);parts.setdefault(k,[]).append((float(row['local_X0']),float(row['local_Y0'])))
parts={k:Polygon(co).buffer(0) for k,co in parts.items() if Polygon(co).distance(t)<50}
def part(p):return [k for k,a in parts.items() if a.intersection(p).area/a.area>.70]
src=Path(sys.argv[1])
x0,y0,x1,y1=t.buffer(16).bounds
with zipfile.ZipFile(src) as z:
    gml=next(name for name in z.namelist()if name.lower().endswith('.cadastralparcel.gml'))
    for _,e in ET.iterparse(z.open(gml)):
        if not e.tag.endswith('}CadastralParcel'):continue
        count+=1
        for q in e.findall('.//{*}PolygonPatch'):
            patches+=1
            rings=[np.fromstring(a.text,sep=' ').reshape((-1,2))-[437250,4572050] for a in q.findall('.//{*}posList')]
            a,b=rings[0].min(axis=0);u,v=rings[0].max(axis=0)
            if a>x1 or b>y1 or u<x0 or v<y0:continue
            p=Polygon(rings[0],rings[1:]);d=t.distance(p)
            if d<15:areas.append((d,p))
        e.clear()
areas.sort(key=lambda x:x[0])
test=[]
for d,p in areas[:4]:
    test.append(dict(partes_asociadas=part(p),distancia_arranque_m=round(d,5),
      longitud_interseccion_m={k:round(p.intersection(line).length,5)for k,line in lines.items()}))
out={'fuente':'Dirección General del Catastro, 40227. INSPIRE CP, producto derivado sin carácter oficial.',
     'sha256_archivo':hashlib.sha256(src.read_bytes()).hexdigest(),'parcelas':count,'piezas':patches,
     'piezas_a_menos_de_15m':len(areas),
     'cruces_con_arranque':sum(d==0 for d,_ in areas),'comparacion':test,
     'resultado':'No se puede asociar el arranque a una parcela con imagen de frente. El material del paño queda sin determinar.' if areas and areas[0][0]>0 else 'Revisar intersecciones.'}
print(out)
(root/'Barbacana/control_parcelas.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
