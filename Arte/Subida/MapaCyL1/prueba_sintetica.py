"""Prueba autocontenida de cálculo. No usa datos históricos ni medidas de campo."""
from contraste_privado import *
import tempfile,contextlib,io

def line(a):
 g=ogr.Geometry(ogr.wkbLineString)
 for x,y,z in a:g.AddPoint(x,y,z)
 return g

# Se usan rectas artificiales alrededor del origen de la escena y una cota inventada constante.
def xyz(x,y,z):return (437250+x,4572050+y,z)
def objeto(a):return line([xyz(*v) for v in a])
sintetica=[[50.0]*611 for i in range(611)]
guia=eje([xyz(i,0,0)[:2]for i in [0,5,10]])
unico=objeto([(2,-1,948),(2,1,950)])
varios=objeto([(3,-1,951),(3,1,951),(7,1,951),(7,-1,951)])
toca=objeto([(8,0,0),(8,1,0)])
solapa=objeto([(8.5,0,952),(9,0,952)])
lejos=objeto([(2,1.3,952),(9,1.3,952)])
externo=objeto([(2,3,953),(9,3,953)])
u=comparar(guia,[unico,varios,toca,solapa,lejos,externo],sintetica)
assert u['entidades_a_distancia_maxima_m']=={'0.00':4,'0.25':4,'0.50':4,'1.00':4,'1.90':5}
assert u['entidades_cruzan']==2 and u['otros_contactos']==2 and u['solapes_lineales']==1
assert u['entidades_con_varios_cruces']==1 and u['intersecciones_puntuales']==4
assert u['intersecciones_por_segmento_del_eje']==[2,2]
assert u['intersecciones_ang_min_60']==4 and u['intersecciones_con_z_nula_o_cero']==1
assert u['diferencia_z_de_linea_menos_malla_2025_m']==dict(n=3,p05=-.8,mediana=1.,p95=1.)
assert all(altura(sintetica,437250+x,4572050+y)==950 for x,y in [(0,0),(.07,.1),(.1,.4),(.45,.1)])
assert altura(sintetica,437000,4572050) is None
q=comparar(guia,[externo],sintetica)
assert q['diferencia_z_de_linea_menos_malla_2025_m']==dict(n=0) and q['intersecciones_puntuales']==0
for cases in [[],['imprevista.shp'],['a_edifcons_l.shp','b_edifcons_l.shp'],['../a_edifcons_l.shp']]:
 with tempfile.TemporaryDirectory() as td:
  archivo=Path(td)/'sintetico.zip'
  with zipfile.ZipFile(archivo,'w')as z:
   for c in cases:z.writestr(c,b'')
  try:datos(archivo)
  except ValueError:pass
  else:raise AssertionError(cases)
print('Correcto. Cruces, contactos, solapes, márgenes, cotas, cobertura y rechazo de entradas no válidas.')
