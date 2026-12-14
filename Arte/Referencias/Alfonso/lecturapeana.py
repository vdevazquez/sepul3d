"""Mide la zona ocupada por la base a la entrada de Alfonso VI. El objeto elevado se reserva.
Lee las dos teselas originales para comprobar intensidades. El recorte de juego basta para un contraste centimétrico.
"""
from base import D,P,leer,guardar,campanas,ocupacion,sha,suelo,niveles,res,r
from pathlib import Path
from shapely.geometry import Polygon, Point, MultiPoint
from PIL import Image
import numpy as np
import sys,json
def foto(nombre,h):
 p=Path(nombre)
 dx,_,__,dy,e,n=map(float,p.with_suffix('.jgw').read_text().split())
 assert (dx,dy,e,n)==(.25,-.25,437025.125,4572274.875)
 # Análisis radiométrico de centros de píxel. Las fotos externas no se incorporan a la malla.
 e-=437250;n-=4572050
 A=MultiPoint(lectura['comprobacion_alta']['puntos']).convex_hull
 cuadro=h.buffer(1.05).difference(h.buffer(.28))
 med=[[],[],[]]
 with Image.open(p)as img:
  for i in range(927,958):
   for j in range(582,612):
    q=Point(e+i*dx,n+j*dy)
    k=0 if A.contains(q)else 1 if h.contains(q)else 2 if cuadro.contains(q)else -1
    if k>=0:med[k].append(img.getpixel((i,j)))
 salida=dict(archivo=p.name,sha256=sha(p))
 for k,v in zip(['reserva_alta','peana_sin_reserva','banda_28_a_105_cm'],med):
  I=np.mean(np.array(v,dtype=float),axis=1)
  salida[k]=dict(pixeles=len(v),mediana_RGB=res(np.median(v,axis=0)),brillo_mediano_sRGB=r(np.median(I)),media_RGB_inferior_a_100=int((I<100).sum()))
 return salida
lectura=leer(D/'Ocupacion.json')['ocupacion']
def generar(g,anterior,meta):
 v=ocupacion(g,anterior)
 original=g.shape[1]>=8
 if original:assert v==lectura
 H=np.array(lectura['reserva_observacional']['intermedio']['puntos'][::-1])
 h=Polygon(H)
 assert h.exterior.is_ccw and h.convex_hull.equals(h)
 x,y,z,c=g[:,:4].T
 m=(x>9.65)&(x<12.3)&(y>74.7)&(y<77.99)
 dz=z-suelo(x,y)
 bajos=g[m&(c==3)&(dz>.18)&(dz<.8)]
 altos=g[m&(c==4)&(dz>.9)]
 sueloPts=g[m&(c==2)&(dz<.12)]
 assert len(bajos)==15 and len(altos)==5 and len(sueloPts)==(29 if original else 28)
 # Ensayo de discriminación local. Las 3 devoluciones más elevadas de C3 también son
 # las tres de menor intensidad. Se excluyen del ajuste de la cara superior.
 if original:
  cubo=bajos[np.argsort(bajos[:,7])]
  cara=cubo[3:]
  assert min(cubo[:3,2])>max(cara[:,2])
  serie=dict(criterio='Separación por orden de intensidad en esta ventana. El corte local no identifica materiales.',
    intensidad_3_superiores=res(cubo[:3,7]),intensidad_12_restantes=res(cubo[3:,7]),
    intensidad_c4=res(np.sort(altos[:,7])),intensidad_C2=niveles(sueloPts[:,7]),
    cota_separada=niveles(cubo[:3,2]))
  serie['intensidad_C2']['min_med_max']=serie['intensidad_C2'].pop('min_med_max_m')
 else:
  serie=None
  cara=bajos[np.argsort(bajos[:,2])[:-3]]
 top=.001*round(1000*max(cara[:,2]))
 if original:assert abs(top-76.391)<1e-6
 # El criterio de máxima cota despejada se fija en los pulsos originales, sin promediar
 # con el recorte redondeado. La parte enterrada deja holgura bajo el plano interpolado.
 Z=76.391
 base=75.60
 cont=[dict(id='Peana',elemento='Peana de Alfonso VI · 1',puntos=H.tolist(),Zsuperior=Z,Zinferior=base,alto=r(Z-base),Zcorona=[Z]*len(H))]
 def perfiles(A):
  return dict(n=len(A),dentro=sum(h.covers(Point(*u))for u in A[:,:2]),margen_al_borde_m=r(h.exterior.distance(MultiPoint(A[:,:2]))))
 eje=np.array([11,76])
 zt=cara[:,2];A=np.c_[cara[:,:2]-eje,np.ones(len(cara))]
 plano=np.linalg.lstsq(A,zt,rcond=None)[0]
 lados=np.vstack([(1-u)*a+u*b for a,b in zip(H,np.roll(H,-1,axis=0)) for u in np.linspace(0,1,80,endpoint=False)])
 piso=suelo(*lados.T)
 assert min(piso)>base and max(piso)<Z
 datos={**meta,'sistema':'ETRS89 / UTM 30N. Coordenadas relativas a E 437250, N 4572050 y H 900 m.',
  'lectura':'Zona elevada nueva ante el número 1, compatible con la instalación de agosto de 2024. Se modela solo la base. No se digitaliza la obra ni se ocupa el espacio aéreo en colisión.',
  'vinculos':{k:sha(D/k)for k in ['Ocupacion.json','PrismasPeana.json']},
  'intensidades':serie,'criterio_altura':'Máximo observado en el conjunto inferior de doce pulsos. El contorno de colisión y la tapa comparten cota. Aristas y bisel de la representación provisionales.',
  'encaje_xy_m':dict(sondas_elevadas=perfiles(bajos),sondas_superiores=perfiles(altos),sondas_suelo=perfiles(sueloPts),area_m2=r(h.area),centro=res(h.centroid.coords[0]),expansion_m=lectura['reserva_observacional']['intermedio']['expansion_m'],ejes_OSM=lectura['reserva_observacional']['intermedio']['ejes']),
  'cotas_m':dict(z_laz_interpretada_m=Z,maximo_actual_m=r(top),cara=niveles(zt),error_abs_med_p95_max_m=res(np.quantile(np.abs(zt-Z),[.50,.95,1])),
    puntos_sobre_rejilla=niveles(zt-suelo(*cara[:,:2].T)),altura_visible_contorno=niveles(Z-piso),
    plano_afín_coeficientes_relativos_11_76=res(plano),error_abs_medio_plano_m=r(np.mean(np.abs(A@plano-zt))),
    error_abs_medio_mediana_m=r(np.mean(np.abs(np.median(zt)-zt)))),
  'ortos':[foto(f,h)for f in [D.parent/'IGN/PNOA_2023_07_25cm.jpg',D.parents[1]/'Subida/PNOA_expedita_2025.jpg']],
  'limites':'Señal temporal y radiometría solo indicativas. Dos ortofotos de 25 cm por píxel con sombras y posible paralaje. Falta contraste de los lados con fotografías de campo autorizadas.'}
 if anterior is not None:datos['2018']=v['2018']
 return datos,cont
if __name__=='__main__':
 if len(sys.argv)not in (1,2,4):raise SystemExit('Uso python lecturapeana.py [437_4573.laz 436_4574.laz] [LecturaPeana.json]')
 datos,cont=generar(*campanas(sys.argv[1:]))
 assert cont==leer(D/'PrismasPeana.json')
 if len(sys.argv)>1:guardar(sys.argv[-1],datos)
 else:print(json.dumps(datos,ensure_ascii=False,indent=1))
