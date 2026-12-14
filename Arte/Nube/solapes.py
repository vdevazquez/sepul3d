"""Comprobar el contacto suelo/cubierta de las partes 0566 y 0585 sin cambiar ninguna rasante.
Requiere Shapely 2.2 y NumPy. Los índices devueltos se refieren a suelo2025.json.
"""
from pathlib import Path
import numpy as np,json
from shapely import Polygon,STRtree,constrained_delaunay_triangles
from shapely.ops import unary_union
R=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8'))
d=read(R.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
dem=np.array(read(R/'suelo2025.json'))
def plano(tri):
 return np.linalg.solve(np.column_stack([tri[:,:2],np.ones(3)]),tri[:,2])
def estudio(parte,fichero):
 ficha=read(fichero)[str(parte)]
 zona=Polygon(d[parte][1][0],d[parte][1][1:])
 assert zona.is_valid
 roof=np.array(ficha['puntos'])[np.array(ficha['tri'])]
 huellas=[Polygon(a[:,:2]) for a in roof]
 indice=STRtree(huellas)
 assert unary_union(huellas).symmetric_difference(zona).area<.001
 planos=np.array([plano(t) for t in roof])
 return zona,huellas,indice,planos
def recortar(coords,A):
 # Retiene la porción convexa de terreno a una cota superior a la cubierta.
 h=coords@A[:2]+A[2]
 if h.max()<=0:return None
 puntos=[]
 for i,p in enumerate(coords):
  if h[i]*h[i-1]<0:
   a=-h[i-1]/(h[i]-h[i-1]);puntos.append((1-a)*coords[i-1]+a*p)
  if h[i]>=0:puntos.append(p)
 if len(puntos)<3:return None
 g=Polygon(puntos)
 return g.area if not g.is_empty else None
def controles(zona,huellas,indice,planos):
 limites=zona.bounds
 grupos={'todos':[],'interiores':[],'borde':[],'incertidumbre':[]}
 malla=[];cortes=[];delta_total=0.
 for j in range(int((limites[0]+152.5)*2),int((limites[2]+152.5)*2)+1):
  for i in range(int((152.5-limites[3])*2),int((152.5-limites[1])*2)+1):
   for lado,orden in enumerate([[(0,0),(1,0),(0,1)],[(1,0),(1,1),(0,1)]]):
    tri=np.array([[-152.5+(j+y)*.5,152.5-(i+x)*.5,dem[i+x,j+y]] for x,y in orden])
    g=Polygon(tri[:,:2])
    if not zona.intersects(g):continue
    identificador=2*(610*i+j)+lado
    interna=zona.covers(g)
    corte=0.;solape=0.;maximo=-np.inf
    for t in indice.query(g,predicate='intersects'):
     recorte=g.intersection(huellas[t])
     if recorte.area<=1.e-9:continue
     xy=np.array(recorte.exterior.coords)[:-1]
     delta=plano(tri)-planos[t]
     maximo=max(maximo,(xy@delta[:2]+delta[2]).max())
     corte+=recortar(xy,delta) or 0
     solape+=recortar(xy,delta+np.array([0,0,.03])) or 0
    if maximo==-np.inf:continue
    # Retirar únicamente triángulos enteros en el interior privado que se vean o
    # puedan producir interferencias a menos de 3 cm de la cara superior.
    if interna and maximo>=-.03:malla.append(identificador)
    elif maximo>=-.03:
     exterior=g.difference(zona)
     coef=plano(tri)
     clip=[];area=0
     for cara in constrained_delaunay_triangles(exterior).geoms:
      coords=list(cara.exterior.coords)[:3]
      if not cara.exterior.is_ccw:coords.reverse()
      clip.append([[round(x,9),round(y,9),round(x*coef[0]+y*coef[1]+coef[2],9)] for x,y in coords])
      area+=cara.area
      assert cara.intersection(zona).area<1.e-7
     assert abs(area-exterior.area)<1.e-7
     delta_total+=abs(area-exterior.area)
     cortes.append(dict(indice=identificador,triangulos=clip))
    r=(maximo,corte,solape)
    grupos['todos'].append(r)
    grupos['interiores' if interna else 'borde'].append(r)
    if not interna or maximo<-.03:grupos['incertidumbre'].append(r)
 def suma(items):
  a=np.array(items)
  return dict(triangulos=len(a),sobre_cubierta=int((a[:,0]>0).sum()),area_sobre_cubierta_m2=round(a[:,1].sum(),5),
   area_a_menos_de_3_cm_o_sobre_m2=round(a[:,2].sum(),5),salida_max_m=round(a[:,0].max(),5))
 return sorted(malla),sorted(cortes,key=lambda c:c['indice']),{k:suma(v) for k,v in grupos.items()},delta_total
def guardar(parte,fichero):
 zona,huellas,indice,planos=estudio(parte,fichero)
 malla,cortes,informe,delta_total=controles(zona,huellas,indice,planos)
 print(len(malla),len(cortes),sum(len(c["triangulos"]) for c in cortes),delta_total)
 out=dict(parte=parte,n_mascara=len(malla),n_cortes=len(cortes),id_orden='2*(610*fila+columna)+lado. Desde NO, filas al sur. 0 NO-SO-NE, 1 SO-SE-NE.',
     criterio=f'Terreno de presentación solo en ensayo. Triángulos completos dentro de las partes 0566 y 0585, excluido el patio, que rebasan o quedan a menos de 0,03 m de la cubierta de ensayo. Los triángulos de borde se recortan por la huella y se conserva la porción exterior con su plano exacto. No se toca ninguna cota exterior, física ni la referencia.',
     area_DGC_m2=round(zona.area,4),control=informe,error_area_exterior_m2=delta_total,indices=malla,cortes=cortes)
 (R/f'bajo{parte:04d}.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')

 return set(malla)|set(c['indice']for c in cortes)
if __name__=='__main__':
 anterior=set()
 sustituidos={tuple(cell) for path in ('Borde.json','Pie0584.json','../Subida/Pie0530B.json') for cell in read(R/path)['celdas']}
 for parte,fichero in [(566,'Referencias/Techo_cruce.json'),(585,'Geometria/Techos/Remate.json')]:
  indices=guardar(parte,R.parent/fichero)
  assert len(anterior&indices)==0
  assert not sustituidos.intersection((i//1220,i//2%610)for i in indices)
  anterior.update(indices)
