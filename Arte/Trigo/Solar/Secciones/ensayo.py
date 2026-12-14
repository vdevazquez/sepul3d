"""Fondo de estudio de 0543. Colisión y cotas de tránsito se conservan.
Se separa la superficie de presentación de las muestras y las caras del control.
Ejecutar en la raíz del proyecto con SciPy y Shapely 2.1.
"""
import json,sys,hashlib
from pathlib import Path
import numpy as np
from scipy.linalg import solve
from scipy.spatial import cKDTree,distance_matrix
from shapely import contains_xy,distance,points,union_all
carpeta=Path(__file__).resolve().parent
sys.path.insert(0,str(carpeta.parent))
import estratos as e
from residuos import P,H,X,D,piso,huellas,terreno,pieza,abierto,ruta
leer=lambda p:json.loads(p.read_bytes())
bases=leer(ruta/'estratos.json')
bajos=np.array(bases['inferiores'])
suelo=e.clase==2
exceso=H-piso(X)
def kernel(d,r):
 return np.exp(-.5*(d/r)**2)
def calcular(entrenar,r=.390,ajuste=.040,suelo_aj=.009):
 # Correcciones sobre la malla original. Se ponderan más los ecos
 # clasificados como suelo, sin convertir la clase 3 en terreno firme.
 a=kernel(D[np.ix_(entrenar,entrenar)],r)
 v=exceso[entrenar]
 w=solve(a+np.diag(np.where(suelo[entrenar],suelo_aj,ajuste)),v,assume_a='pos')
 return lambda q: np.clip(kernel(distance_matrix(q,X[entrenar]),r)@w,0,max(v))
def estructura(margen=.65):
 # La transición sólo es visible dentro de la parte y a distancias cortas
 # de las caras originales. El límite filtrado se sumerge bajo el apoyo
 # peatonal existente, sin crear un frente vertical en el perímetro medido.
 u=union_all(huellas(bajos)).buffer(margen,quad_segs=5)
 v=u.intersection(abierto.buffer(-.012)).simplify(.008)
 assert v.geom_type=='Polygon' and not v.interiors and v.covered_by(abierto)
 return v
def altura(q,poly,f,rampa=.475,rebaje=.05):
 d=distance(points(q),poly.boundary)
 # La transición se adapta al perímetro que sí tiene apoyo. Dejar un
 # margen más corto junto a los ecos próximos al extremo del frente
 # oriental evita apartarlos decenas de centímetros de su cota.
 u=X[bajos[exceso[bajos]>.16]]
 margen=distance(points(u),poly.boundary)
 local=np.minimum(rampa,np.min(.99*margen+distance_matrix(q,u)*.59,axis=1))
 x=np.where(contains_xy(poly,q[:,0],q[:,1]),np.minimum(1,d/local),0)
 t=x*x*(3-2*x)
 # El borde oculto no debe influir en el suelo de marcha ni la colisión.
 return piso(q)+t*(f(q)+rebaje)-rebaje
def crear(poly,params,paso=.125,rampa=.475):
 p=pieza(poly,bajos,paso)
 f=calcular(bajos,*params)
 t=np.array(p['techo'])
 q=t[:,:2]
 t[:,2]=altura(q,poly,f,rampa)
 t[np.unique(p['extremos']),2]=piso(q[np.unique(p['extremos'])])-.05
 j,z=cKDTree(q).query(X[bajos])
 assert j.max()<.000002 and len(set(z))==len(bajos)
 p['techo']=t.round(6).tolist()
 p['base']=np.minimum(piso(q)-.178,t[:,2]-.077).round(6).tolist()
 return [p],np.maximum(piso(q[z]),t[z,2])-H[bajos]
def percentil(a):
 return np.percentile(abs(np.array(a)),[50,75,90,95,100]).round(6).tolist()
def comparar(config):
 au=[]
 for i in bajos:
  # Se vuelve a separar la nube sin el punto de prueba. Ni el nivel ni
  # la clase del punto retirado se utilizan en el ajuste de las curvas.
  k,_,_=e.separar(np.delete(np.arange(len(X)),i))
  q=X[i:i+1]
  au.append(np.array([0.,terreno(q,P[k])[0]-piso(q)[0],*[calcular(k,*cfg)(q)[0]for cfg in config]])-exceso[i])
 z=np.array(au)
 return [dict(todos=percentil(y),suelo=percentil(y[suelo[bajos]]),otros=percentil(y[~suelo[bajos]]))for y in z.T]
def guardar(p,a,tab=1):
 (carpeta/p).write_text(json.dumps(a,ensure_ascii=False,indent=tab,allow_nan=False)+'\n',encoding='utf-8')
def relieve(p):
 # Solo se cuentan los triángulos por encima del terreno. Se separan las
 # superficies de cierre para evitar atribuir al láser paredes de modelo.
 z=np.array(p[0]['techo'])
 f=np.array(p[0]['caras'])
 v=z[f]
 n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 a=np.rad2deg(np.arctan2(np.linalg.norm(n[:,:2],axis=1),n[:,2]))
 h=z[:,2]-piso(z[:,:2])
 activo=np.max(h[f],axis=1)>0
 bordes=z[np.unique(p[0]['extremos'])]
 reborde=bordes[:,2]-piso(bordes[:,:2])
 # Error en las aristas exteriores, incluidos ambos lados de los quiebros
 # de la malla de 50 cm.
 u=z[np.array(p[0]['extremos'])]
 k=np.concatenate([(u[:,0]*s+u[:,1]*(1-s))for s in np.linspace(0,1,17)])
 trans=k[:,2]-piso(k[:,:2])
 return dict(caras=len(a),umbral_m=0,area_con_vertices_emergentes_m2=round(n[activo,2].sum()*.5,5),
    area_proyectada_mayor_de_60_grados_m2=round(n[activo&(a>60),2].sum()*.5,5),
    dientes_de_perimetro_sobre_malla_m=round(float(max(trans)),5),inclinacion_maxima=round(float(max(a[activo])),3),
    extremos_reborde_m=np.round([min(reborde),max(reborde)],6).tolist(),altura_max_m=round(float(max(h)),5))
def preparar():
 configs=[(.325,.04,.009),(.390,.040,.009),(.455,.04,.009),(.390,.105,.009),(.455,.12,.12)]
 ajustes=comparar(configs)
 poly=estructura()
 tabla=[]
 for i,cfg in enumerate(configs):
  g,errores=crear(poly,cfg)
  if i==1:
   guardar('Continuo.json',g,None)
   elegida=g
  tabla.append(dict(parametros=cfg,validacion=ajustes[i+2],rasgos=relieve(g),
    error_ajuste_m=percentil(errores),error_suelo_m=percentil(errores[suelo[bajos]])))
 fuente=['inferior.json','estratos.json','pulsos.json','../retornos_bajos.json','../../Nube/suelo2025.json']
 huellas={n:hashlib.sha256((ruta/n).read_bytes()).hexdigest()for n in fuente}
 datos=dict(epsg=25830,origen_m=[437250,4572050,900],parte=543,anillo_de_transicion_max_m=.475,extension_max_desde_el_soporte_m=.65,fuentes=huellas,
    cubierta_continua='Sin confirmar en septiembre de 2025',paso_m=.125,
    metodo='Predicción del exceso de altura sobre la misma malla de suelo que usaba el control. Retirada sucesiva de cada uno de los 89 ecos inferiores. Nuevo ajuste de la selección y cálculo del núcleo sin el punto retirado. Ensayo interno sin independencia del suelo de referencia. El ajuste a la propia muestra se mide después de recortar por la parte y de hundir debajo del suelo el borde neutro.',
    seleccionados=int(len(bajos)),clasificados_suelo=int(suelo[bajos].sum()),no_incorporados=sorted(set(range(len(P)))-set(bajos.tolist())),
    percentiles=[50,75,90,95,100],parametros=['radio_gaussiano_m','regularizacion_otros','regularizacion_suelo'],
    base=dict(prediccion_malla_m=ajustes[0],prediccion_interpolador_m=ajustes[1],rasgos=relieve(leer(ruta/'inferior.json'))),
    candidatos=tabla,elegido=1,geometria=e.geometrica(elegida),
    salvedad='El anillo que oculta el canto de la superficie no representa un objeto. Se conserva la malla de referencia exacta y los ecos originales. La topografía recorrible y las huellas nunca se sustituyen.')
 guardar('Resultados.json',datos)
 print(datos['base'])
 for r in tabla:print(r['parametros'],r['validacion']['todos'],r['rasgos'],r['error_ajuste_m'],flush=True)
 assert max(abs(altura(X[bajos],poly,calcular(bajos))-H[bajos]))<.16
 assert datos['geometria']['fuera_del_solar_m2']<1e-6
 assert tabla[1]['rasgos']['dientes_de_perimetro_sobre_malla_m']<-.01
if __name__=='__main__':preparar()
