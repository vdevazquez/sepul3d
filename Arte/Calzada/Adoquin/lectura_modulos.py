"""Calibración de las hiladas visibles en abril de 2015. Solo resultados numéricos.
Los fotogramas DGC no se incluyen ni se utilizan como texturas.
"""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw
import json,sys,hashlib
carpeta=Path(__file__).parent.resolve()
datos=json.loads((carpeta.parents[1]/'Geometria/Techos/control_barbacana.json').read_text())
frentes={q['numero']:q for q in datos}
# Cada segmento [x0,y0,x1,y1] se lee sobre una vista de 450 × 800.
# Horizontales de cornisa, imposta, balcón, ventana y verticales de jamba
# o esquina. Los polígonos delimitan la porción de calzada sin oclusión.
observaciones={
 1:([[-58,14,2],
  [[44,289,38,571],[76,249,75,308],[81,502,81,565],[106,472,110,605],[134,464,139,605],[169,472,176,645],[212,457,224,651],[248,15,289,702],[192,239,197,362],[92,504,92,565],[71,506,71,568]],
  [[39,282,209,0],[44,470,261,356],[76,366,82,354],[135,397,176,366],[135,220,174,163],[171,472,211,456],[69,506,94,496],[106,477,133,461],[136,174,176,122]],
  [[7,611],[43,611],[306,795],[7,795]],
  [[38,595,286,699],[177,647,223,659]]]),
 3:([[-34,11,0],
  [[61,327,58,626],[101,544,105,635],[121,539,126,638],[158,535,163,643],[185,531,190,645],[267,518,272,651],[316,511,319,660],[375,501,384,660],[420,495,425,665],[409,107,418,328]],
  [[54,332,415,80],[58,516,393,443],[67,496,397,413],[102,540,121,534],[66,306,402,82],[165,339,192,326],[265,364,299,348]],
  [[7,677],[113,662],[424,734],[447,795],[7,795]],
  [[69,635,404,671],[265,662,319,670]]]),
 4:([[-38,10,0],
  [[76,492,77,616],[111,492,113,619],[148,492,153,628],[196,493,202,632],[233,493,244,644],[300,493,311,653],[229,291,237,437],[282,274,291,431],[219,70,226,161],[269,40,276,156],[375,24,414,435],[125,365,129,494],[177,142,180,210]],
  [[0,193,201,1],[0,341,406,147],[1,471,411,444],[78,492,299,493],[180,211,278,155],[177,142,269,77],[41,281,86,260],[41,237,85,207],[229,291,280,275],[229,433,288,430],[77,387,109,377],[72,191,97,170]],
  [[4,646],[62,643],[229,674],[442,744],[444,795],[6,795],[6,713],[60,699],[3,674]],
  [[0,602,403,687],[238,641,311,654]]]),
 8:([[-40,12,0],
  [[6,496,5,638],[43,501,42,646],[161,519,160,601],[201,519,200,608],[253,504,251,681],[352,506,359,723],[108,283,106,389],[163,264,163,372],[315,183,321,345],[400,145,407,310]],
  [[0,181,164,1],[0,352,397,155],[0,469,420,441],[0,495,44,495],[246,505,354,503],[267,536,349,535],[166,521,200,521],[272,392,421,342],[313,181,398,144],[108,289,163,263],[158,80,209,39]],
  [[5,685],[99,709],[360,792],[4,792]],
  [[4,643,357,730],[260,689,356,719]]]),
 12:([[-30,10,0],
  [[70,409,72,626],[114,494,114,624],[151,495,150,632],[197,495,195,649],[257,496,260,660],[360,432,367,518],[401,425,408,510],[286,247,299,478],[116,314,117,393],[162,280,166,382]],
  [[73,212,301,0],[70,443,447,373],[98,492,253,496],[194,496,255,497],[117,430,185,411],[115,305,153,278],[283,236,319,218],[292,282,320,273],[359,432,403,426]],
  [[5,642],[66,653],[439,779],[442,795],[5,795]],
  [[73,630,381,694],[194,646,259,663]]])
}
def ejes(v):
 a,b,r=np.deg2rad(v)
 ca,cb,cr=np.cos([a,b,r]);sa,sb,sr=np.sin([a,b,r])
 d=np.array([sa*cb,ca*cb,sb])
 h=np.array([ca,-sa,0])
 u=np.cross(h,d)
 return np.array([cr*h+sr*u,-sr*h+cr*u,d])
def pendiente(n):
 g=frentes[n]
 return (g['rasante_a_40cm_m'][2]-g['rasante_a_40cm_m'][0])/g['ancho_m']
def lineas(z):
 a=np.array(z,dtype=float).reshape(-1,2,2)-[225,400]
 b=a[:,1]-a[:,0]
 return np.c_[-b[:,1],b[:,0],b[:,1]*a[:,0,0]-b[:,0]*a[:,0,1]],a.mean(axis=1)
def proyectar(p,v,f,h=1.575,gx=0,gy=0):
 r=np.array(p).reshape(-1,2)-[225,400]
 a=np.c_[r[:,0]/f,-r[:,1]/f,np.ones(len(r))]@ejes(v)
 c=-(a@np.array([-gx,-gy,1]))
 return (a.T*h/c).T
def camara(n,fijo=None):
 ang,z,x,rec,control=observaciones[n]
 lz= lineas(z);lx=lineas(x)
 def residuos(w):
  v=w[:3]
  f=w[3] if fijo is None else fijo
  a=ejes(v)
  def hz(LM,vector):
   L,M=LM
   p=(a@vector)*np.array([f,-f,1])
   dif=p[None,:2]-M*p[2]
   return L@p/np.linalg.norm(dif,axis=1)
  return np.r_[hz(lz,[0,0,1]),hz(lx,[1,0,0]),hz(lineas(control[:1]),[1,0,pendiente(n)])/4.,(f-640)/65, v[2]/3]
 x0=ang+[610.] if fijo is None else ang
 lim=([-85,0,-12,350],[0,43,12,1300])
 k=least_squares(residuos,x0,bounds=tuple(a[:len(x0)]for a in lim),loss='soft_l1',f_scale=1.35)
 v=k.x[:3];f=k.x[3] if fijo is None else fijo
 return v,float(f),np.percentile(abs(k.fun[:-3]),[50,90])
alero={1:[[41,595,46,278],[76,606,82,220],[123,621,121,152],[190,655,180,52]],
 3:[[61,629,57,323],[176,641,169,245],[310,666,296,156],[414,688,395,93]],
 4:[[3,601,1,199],[100,617,85,123],[168,632,151,60]],
 8:[[9,647,6,171],[137,675,126,42]],
 12:[[76,630,74,212],[131,643,121,179],[223,668,201,101]]}
def altura(n,v,f):
 z=frentes[n]
 Y=proyectar(np.array(alero[n])[:,:2],v,f,h=1.0,gx=pendiente(n))
 U=np.array(alero[n])[:,2:]-[225,400]
 ray=np.c_[U[:,0]/f,-U[:,1]/f,np.ones(len(U))]@ejes(v)
 r=ray[:,2]*Y[:,1]/ray[:,1]-Y[:,2]
 # El alero sobresale de la pared. Tomar su intersección sobre la pared
 # sin conocer el vuelo puede sesgar la escala. Se varía h por separado.
 h0=np.mean(z['alero_Z_local'])-np.mean(z['rasante_a_40cm_m'])
 h=h0/r
 return h
from scipy.ndimage import map_coordinates,maximum_filter,distance_transform_edt
def tramo(n,p,v,f,h,gy=0):
 # Invertir el plano local para cada muestra sobre una rejilla de 1 cm.
 gx=pendiente(n)
 region=observaciones[n][3]
 m=Image.new('L',(450,800));ImageDraw.Draw(m).polygon([tuple(t)for t in region],fill=1)
 fuente=np.array(Image.open(p).convert('L'),dtype=float)
 assert fuente.shape==(800,450)
 mask=np.array(m)
 # Las imágenes de partida tienen viñeteo, sombras, luces y una compresión
 # que no son homogéneas. Limitar el peso de los cambios bruscos de brillo.
 y0=fuente-gaussian_filter(fuente,2.1)
 d=y0/np.sqrt(2.5**2+gaussian_filter(y0**2,4.0))
 borde=proyectar(region,v,f,h,gx,gy)
 x,y=np.mgrid[round(min(borde[:,0])*100):round(max(borde[:,0])*100),round(min(borde[:,1])*100):round(max(borde[:,1])*100)]/100.
 T=ejes(v)
 objetos=np.array([x,y,gx*x+gy*y-h])
 u,y,z=np.einsum('ij,jkl->ikl',T,objetos)
 coords=np.array([400-f*y/z,225+f*u/z])
 interior=map_coordinates(mask,coords,order=0)>0
 w=map_coordinates(d,coords,order=1)
 return w*np.clip(distance_transform_edt(interior)/.14e2,0,1),float(np.count_nonzero(interior)/10000)
def angulos(m,ancho_min=.07,ancho_max=.27):
 # El pico de hilada repetida da una estimación; no presupone tamaño de pieza.
 n=2048
 F=np.fft.fftshift(np.abs(np.fft.rfft2(m,s=(n,n))),axes=0)
 x,y=np.ogrid[-n//2:n//2,0:n//2+1]
 longitud=n*.01/np.maximum(np.hypot(x,y),1e-8)
 ang=np.rad2deg(np.arctan2(y,x))
 zona=(longitud>ancho_min)&(longitud<ancho_max)&(abs(np.cos(np.deg2rad(ang)))>.84)
 picos=zona&(F==maximum_filter(F,size=17))
 ind=np.argwhere(picos)
 ord=np.argsort(F[picos])[::-1][:6]
 base=np.sqrt(np.mean(F[zona]**2))
 return [[round(float(longitud[i,j]),4),round(float((ang[i,j]+90)%180-90),1),round(float(F[i,j]/base),1)]for i,j in ind[ord]]
def diagnostico_lateral(m,grado):
 from scipy.signal import fftconvolve
 from scipy.ndimage import rotate
 a=rotate(m,-grado,order=3)
 q=np.diff(gaussian_filter(a,.92),axis=1)
 d=fftconvolve(q,q[::-1,::-1],mode='full')
 x,y=(np.array(d.shape)-1)//2
 perfil=d[x,y:y+42]/d[x,y]
 return perfil
def color(imagen,region):
 f=Image.open(imagen).convert('RGB')
 m=Image.new('L',f.size);ImageDraw.Draw(m).polygon([tuple(t)for t in region],fill=1)
 x=np.array(f,dtype=float);k=np.array(m)>0
 y=np.mean(x,axis=2)
 r=y-gaussian_filter(y,4)
 return [round(float(z),2)for z in [*np.median(x[k],axis=0),*np.percentile(y[k],[5,95]),np.std(r[k]),np.std(r[k])/np.median(y[k])]]
def prueba(n,imagen,focal,gy=0,altura_relativa=1):
 v,f,e=camara(n,focal)
 h=np.median(altura(n,v,f))*altura_relativa
 a,b=proyectar([observaciones[n][4][0]],v,f,h,gx=pendiente(n),gy=gy)
 m,superficie=tramo(n,imagen,v,f,h,gy)
 picos=angulos(m)
 k=diagnostico_lateral(m,picos[0][1])
 lateral=sorted([i for i in range(13,38)if k[i]==max(k[i-3:i+4])],key=lambda i:-k[i])
 return dict(focal_px=round(f,1),v_grados=v.round(2).tolist(),h_m=round(h,3),pendiente_transversal=gy,
  error_segmentos_px_p50_p90=e.round(3).tolist(),desajuste_base_m=round(float(b[1]-a[1]),3),
  superficie_observada_m2=round(superficie,2),picos_paso_m_giro_grados_intensidad=picos,
  picos_transversales_cm_correlacion=[[int(i),round(float(k[i]),3)]for i in lateral[:3]])
def main():
 import argparse
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('directorio',type=Path,help='Directorio privado con B1.jpg, B3.jpg, B4.jpg, B8.jpg y B12.jpg')
 p.add_argument('--salida',type=Path,default=carpeta/'Estimacion.json')
 a=p.parse_args()
 d={'modelo':'Cámara de perspectiva, centro de imagen fijo, dos familias de líneas y escala aproximada por la cornisa. Sin corrección de lente. La rasante longitudinal proviene del frente de estudio. Altura y focal no medidas. Cada foto es un contraste, no una calibración absoluta.',
 'fecha':'Fotografías exteriores de DGC de abril de 2015. Ver Arte/Referencias/Alfonso/Indice.csv.',
 'hipotesis':'f de 650 px como centro de un barrido. Se ensayan también 560, 620, 675 y 835 px, ±10 % de altura y ±3 % de caída transversal. El intervalo no constituye una incertidumbre estadística.',
 'regla':'Omite en el cálculo central los paños con error de línea p90 mayor que 8 px o deriva de base mayor que 1 m en la solución de 650 px. No se elimina ninguna lectura del archivo.',
 'muestras':{}}
 pasos=[];var=[];giros=[];auxiliares=[]
 for n in observaciones:
  path=a.directorio/('B%d.jpg'%n)
  centro=prueba(n,path,650)
  valido=bool(centro['error_segmentos_px_p50_p90'][1]<=8 and abs(centro['desajuste_base_m'])<=1)
  escenarios=[prueba(n,path,f)for f in [560,620,675,835]]+[prueba(n,path,650,gy,ca)for gy,ca in [(-.03,1),(.03,1),(0,.9),(0,1.1)]]
  d['muestras'][str(n)]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'incluida':valido,
   'rgb_p50_gris_p05_p95_contraste_4px_absoluto_relativo':color(path,observaciones[n][3]),
   'central':centro,'variantes':escenarios}
  auxiliares.append(centro['picos_paso_m_giro_grados_intensidad'][0][0])
  if valido:
   pi=centro['picos_paso_m_giro_grados_intensidad'][0]
   pasos.append(pi[0]);giros.append(pi[1])
   var.extend([e['picos_paso_m_giro_grados_intensidad'][0][0]for e in escenarios])
  print(n,valido,centro['picos_paso_m_giro_grados_intensidad'][0],centro['picos_transversales_cm_correlacion'][:1],flush=True)
 assert pasos
 d['resumen']={'frentes_admitidos':len(pasos),'paso_cinco_fotos_m_min_mediana_max':np.percentile(auxiliares,[0,50,100]).round(5).tolist(),
  'paso_m_min_mediana_max':np.percentile(pasos,[0,50,100]).round(5).tolist(),
  'giro_grados_min_mediana_max':np.percentile(giros,[0,50,100]).round(2).tolist(),
  'paso_m_sensibilidad_p05_p50_p95':np.percentile(var,[5,50,95]).round(5).tolist(),
  'ancho_m_nominal_de_estudio':.135,'largo_m_medio_de_estudio':.216,
  'limite':'Se ve despiece transversal con desfase. La correlación en sentido transversal no identifica una longitud única. Tamaño, color y aparejo siguen siendo hipótesis.'}
 print(d['resumen'])
 a.salida.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
if __name__=='__main__':main()
