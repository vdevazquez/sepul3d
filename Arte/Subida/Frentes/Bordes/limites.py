"""Contraste de las huellas suministradas con INSPIRE CP sin conservar referencias de parcela."""
from pathlib import Path
import numpy as np
import sys,json
from shapely import Polygon
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parents[1]))
import medir as M
from enlace_dgc import read,local
CP="93b5bec20949ade8cf597b66c5ed4b7870129e590d86e04a665a4acf5fa2d465"
def limites(archivo):
  r=read(archivo,'.cadastralparcel.gml',CP)
  result={}
  for n in r.iterfind('.//{*}CadastralParcel'):
    p=local(n.find('.//{*}exterior//{*}posList').text)[:-1]
    if not any(-45<x<-15 and 19<y<31 or -4<x<16 and 0<y<7 for x,y in p):continue
    a=Polygon(p)
    for i,adj in [(506,507),(514,515)]:
      h=Polygon(M.huella(i))
      if not a.contains(h.representative_point()):continue
      # Solo el linde exterior del tramo analizado.
      coords=np.array(p)
      if i==506:
        ini,fin=(-37.546,27.051),(-17.878,20.761)
      else:
        ini,fin=(-.408,6.571),(6.032,.52)
      def indice(pt):return int(np.argmin(np.linalg.norm(coords-pt,axis=1)))
      tramo=np.roll(coords,-indice(ini),axis=0)
      corte=tramo[:(indice(fin)-indice(ini))%len(tramo)+1]
      assert np.linalg.norm(corte[0]-ini)<.002 and np.linalg.norm(corte[-1]-fin)<.002
      assert len(corte)==(20 if i==506 else 3),corte
      result[i]=dict(linde=corte.round(4).tolist(),partes=[dict(id=j,area_m2=round(Polygon(M.huella(j)).area,5),interseccion_cp_m2=round(Polygon(M.huella(j)).intersection(a).area,5)) for j in (i,adj)])
  assert len(result)==2
  return dict(fecha='2026-08-21',sha256_CP=CP,fuente='Dirección General del Catastro, producto derivado sin carácter oficial. EPSG 25830, restar 437250 y 4572050 m.',datos=result)
if __name__=='__main__':
  d=limites(sys.argv[1])
  print(d['datos'][506]['partes'],d['datos'][514]['partes'])
  if '--guardar' in sys.argv:(B/'Limites.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
