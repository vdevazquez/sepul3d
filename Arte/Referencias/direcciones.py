"""Cruce independiente de direcciones y partes INSPIRE DGC con los contornos recibidos.
Cuatro vías del encargo y portales de contraste contiguos. No se exportan identificadores de parcela ni titulares.
Ejecutar con Python estándar y los dos ZIP municipales INSPIRE de la edición indicada en el cuaderno.
"""
from pathlib import Path
import math,csv,hashlib,zipfile,sys,json,collections
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parent
def archivo(path,sufijo,digest):
    path=Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('Edición distinta del ZIP. Revisar correspondencias.')
    with zipfile.ZipFile(path) as z:
        nombre=next(x for x in z.namelist() if x.endswith(sufijo))
        return ET.fromstring(z.read(nombre))
def ident(x):
    return next(v for k,v in x.attrib.items() if k.endswith('}id'))
AD=archivo(sys.argv[1],'.gml','a0615b0bab1b7bf13f0005cf245edb81f8a7b4b19151e10681863621ec9c1812')
BU=archivo(sys.argv[2],'.buildingpart.gml','a1d4017149a98479ffdacb9f02e9c7bf9a4d6c204a27d999ca654ceed41b83c6')
src=Path(sys.argv[3])
P=json.loads((src/'Base_Sepulveda/Volumenes_Catastro.json').read_text(encoding='utf-8'))
vias={ident(i).split('.')[-1]:i.find('.//{*}text').text.strip() for i in AD.iterfind('.//{*}ThoroughfareName')}
nombres=['PZ TRIGO','PZ ESPAÑA','CL BARBACANA','CL SUBIDA SALVADOR']
extras={'CL FERNAN GONZALEZ':{'8','10','12'},'CL SANTOS JUSTO Y PASTOR':{'1','2','2A','8'},'TR CABALLEROS PARDOS':{'2'},'CL ALFONSO VI':{'1'}}
nombres.extend(extras)
idx=collections.defaultdict(list)
for i,(_,pol) in enumerate(P):
    idx[len(pol[0])].append(i)
partes=collections.defaultdict(list)
def convertir(pts):
    it=iter(map(float,pts.split()))
    return [(e-437250,n-4572050)for e,n in zip(it,it)]
def iguales(A,B):
    return len(A)==len(B) and all(min(math.dist(a,b) for b in B)<.009 for a in A)
pendientes=[]
for node in BU.iterfind('.//{*}BuildingPart'):
    key=ident(node).split('.')[-1].split('_')[0]
    pos=node.find('.//{*}exterior//{*}posList')
    if pos is None:continue
    puntos=convertir(pos.text)[:-1]
    if not any(abs(x)<160 and abs(y)<160 for x,y in puntos):continue
    n=[i for i in idx[len(puntos)] if math.dist(puntos[0],P[i][1][0][0])<.009 and iguales(puntos,P[i][1][0])]
    if not n:n=[i for i in idx[len(puntos)] if iguales(puntos,P[i][1][0])]
    if len(n)==1:partes[key].append(n[0])
    else:pendientes.append(key)
def distancia(x,y,a,b):
    vx=b[0]-a[0];vy=b[1]-a[1]
    k=min(1.,max(0.,((x-a[0])*vx+(y-a[1])*vy)/max(1e-8,vx*vx+vy*vy)))
    return math.hypot(x-a[0]-k*vx,y-a[1]-k*vy)
filas=[]
for node in AD.iterfind('.//{*}Address'):
    _,_,_,_,_,vid,num,key=ident(node).split('.')
    via=vias[vid]
    if via not in nombres or (via in extras and num not in extras[via]):continue
    (x,y),=convertir(node.find('.//{*}pos').text)
    if math.hypot(x,y)>130 and via not in extras and not (via=='PZ ESPAÑA' and num=='13'):continue
    tipo=node.find('.//{*}specification').text
    candidatos=sorted(partes[key])
    mejor=(1e9,None)
    for i in candidatos:
        poly=P[i][1][0]
        for j,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
            mejor=min(mejor,(distancia(x,y,a,b),f'F{i:04d}-00-{j:03d}'))
    filas.append([via,num,round(x+437250,4),round(y+4572050,4),round(x,4),round(y,4),tipo,
         ' '.join(f'{i:04d}' for i in candidatos),mejor[1] or '',round(mejor[0],3) if candidatos else '',
         'parcial' if key in pendientes else 'sin cruce' if not candidatos else 'contornos cotejados'])
filas.sort(key=lambda f:(nombres.index(f[0]),int(f[1]) if f[1].isdigit() else 1e5))
print(len(filas),collections.Counter(r[-1] for r in filas))
with (root/'Direcciones.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f,delimiter=';')
    out.writerow(['via_DGC','numero','Este_25830_m','Norte_25830_m','X_local','Y_local','tipo_DGC','partes_DGC_mismo_inmueble','segmento_mas_cercano','distancia_segmento_m','resultado'])
    out.writerows(filas)
