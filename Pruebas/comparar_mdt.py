"""Contraste estadístico. No redistribuye ni instala datos de la Junta en el videojuego."""
import json,math,sys,hashlib
import numpy as np
from pathlib import Path
from PIL import Image
url='https://idecyl.jcyl.es/geoserver/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=relieve__mdt_cyl_2008_2011&subset=E(437000,437500)&subset=N(4571800,4572300)&format=image/tiff'
# Guardar la respuesta oficial fuera del juego. Comprobar licencia www.jcyl.es/licencia-IGCYL-NC.
folder=Path(__file__).resolve().parent
src=folder.parent/'BaseOriginal/Base_Sepulveda'
roads={r[-1]:r[2] for r in json.loads((src/'Calles_OSM.json').read_text())}
ign=np.array(json.loads((src/'MDT05.json').read_text()))
im=Image.open(sys.argv[1])
m=im.tag_v2[34264]
assert im.tag_v2[34735][-1]==25830 and m[0]==5 and m[5]==-5
cyl=np.array(im)
def read(grid,x,y):
 i,j=math.floor(x),math.floor(y)
 assert 0<=i<grid.shape[1]-1 and 0<=j<grid.shape[0]-1
 a,b=x-i,y-j
 return (1-b)*((1-a)*grid[j,i]+a*grid[j,i+1])+b*((1-a)*grid[j+1,i]+a*grid[j+1,i+1])
def delta(x,y):
 z=read(ign,(x+747.5)/5,(747.5-y)/5)
 q=read(cyl,(x+437250-m[3])/5-.5,(m[7]-4572050-y)/5-.5)
 return z-q
def values(path):
 l=list(zip(path,path[1:]))
 r=[0]+list(np.cumsum([math.dist(a,b) for a,b in l]))
 def point(s):
  j=min(len(l)-1,np.searchsorted(r,s,side='right')-1)
  a,b=l[j]
  return [(1-(s-r[j])/(r[j+1]-r[j]))*x+(s-r[j])/(r[j+1]-r[j])*y for x,y in zip(a,b)]
 d=np.array([delta(*point(s)) for s in [*range(math.ceil(r[-1])),r[-1]]])
 return dict(n=len(d),m=round(r[-1],3),sesgo=round(float(d.mean()),3),MAE=round(float(abs(d).mean()),3),p95_abs=round(float(np.percentile(abs(d),95)),3),max_abs=round(float(abs(d).max()),3),pk_max_m=int(abs(d).argmax()),delta_desnivel=round(float(d[-1]-d[0]),3))
out={'Junta de Castilla y León':url,'sha256':hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),'transformacion':m,'uso':'Control privado. Producto 2008-11. No se integra en el escenario. www.jcyl.es/licencia-IGCYL-NC','metodo':'Diferencia IGN menos CyL, cota bilineal en centros de píxel. Un punto por metro de eje y extremo. Dos rejillas de 5 m con orígenes distintos. No son mediciones de campo ni se acredita independencia del vuelo fuente.'}
for k,i in [('Plaza del Trigo','292739224'),('Plaza de España','32451203'),('Barbacana','32451172'),('Santos Justo y Pastor','31729919'),('Subida','292662915')]:
 a=roads[i]
 out[k]=values(a[:6] if i=='31729919' else a[::-1] if i=='292662915' else a)
print(json.dumps(out,ensure_ascii=False,indent=2))
