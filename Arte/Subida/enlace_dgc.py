"""Cruce auxiliar de portales de Conde y Fernán González. Se omiten todos los identificadores de parcela.
python enlace_dgc.py DIRECTORIO_ZIP_DIRECCIONES DIRECTORIO_ZIP_EDIFICIOS
"""
from pathlib import Path
import math,csv,hashlib,zipfile,sys,json
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parent
def read(f,suffix,key):
 p=Path(f);assert hashlib.sha256(p.read_bytes()).hexdigest()==key,'Cambió la edición municipal'
 with zipfile.ZipFile(p) as z:return ET.fromstring(z.read(next(u for u in z.namelist() if u.endswith(suffix))))
def cod(n):return next(v for k,v in n.attrib.items() if k.endswith('}id')).split('.')
def local(x):
 c=iter(map(float,x.split()))
 return [(e-437250,n-4572050)for e,n in zip(c,c)]
def dist(p,a,b):
 vx,vy=b[0]-a[0],b[1]-a[1]
 t=max(0,min(1,((p[0]-a[0])*vx+(p[1]-a[1])*vy)/max(vx*vx+vy*vy,1e-10)))
 return math.dist(p,(a[0]+t*vx,a[1]+t*vy))
def produce(direcciones,edificios):
 A=read(direcciones,'.gml','a0615b0bab1b7bf13f0005cf245edb81f8a7b4b19151e10681863621ec9c1812')
 B=read(edificios,'.buildingpart.gml','a1d4017149a98479ffdacb9f02e9c7bf9a4d6c204a27d999ca654ceed41b83c6')
 nombres={cod(n)[-1]:n.find('.//{*}text').text.strip() for n in A.iterfind('.//{*}ThoroughfareName')}
 seleccion={'PZ TRIGO':set('345'),'CL FERNAN GONZALEZ':set('1234'),'CL CONDE SEPULVEDA':set('12'),'CL BAJADA SAN ESTEBAN':{'2'},'CL VICTORIANO DE LA SERNA':set('13')}
 activos=[]
 for n in A.iterfind('.//{*}Address'):
  vid,num,ref=cod(n)[-3:];nombre=nombres[vid]
  if num in seleccion.get(nombre,[]):
   activos.append((nombre,num,ref,local(n.find('.//{*}pos').text)[0]))
 refs={r:[] for _,_,r,_ in activos}
 partes=json.loads((root.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json').read_text('utf8'))
 for n in B.iterfind('.//{*}BuildingPart'):
  r=cod(n)[-1].split('_')[0]
  if r not in refs:continue
  p=local(n.find('.//{*}exterior//{*}posList').text)[:-1]
  matches=[i for i,(_,a) in enumerate(partes) if len(a[0])==len(p) and all(min(math.dist(q,v) for v in a[0])<.009 for q in p)]
  assert len(matches)==1
  refs[r]+=matches
 rows=[]
 for name,num,r,pt in sorted(activos):
  indices=sorted(refs[r]); nearest=[]
  for i in indices:
   p=partes[i][1][0]
   nearest.extend((dist(pt,v,w),f'F{i:04d}-00-{j:03d}') for j,(v,w) in enumerate(zip(p,p[1:]+p[:1])))
  d,seg=min(nearest)
  rows.append([name,num,round(pt[0],4),round(pt[1],4),' '.join(f'{i:04d}' for i in indices),seg,round(d,3)])
 with (root/'Enlace_direcciones.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,delimiter=';');w.writerow(['via_DGC','portal_exterior','X_local','Y_local','partes_mismo_inmueble','segmento_mas_cercano','distancia_m']);w.writerows(rows)
 print(len(rows),'direcciones de contraste. DGC 40227, edición de 21/08/2026. Producto derivado sin carácter oficial.')
if __name__=='__main__':produce(sys.argv[1],sys.argv[2])
