"""Escalera 292662910 del acceso al Conde, junto a Trigo 3.
No es la Subida El Salvador 292662915. Este estudio permanece fuera del juego.
Puede repetirse con python medir_enlace.py /tmp/nube.npz. Requiere NumPy, SciPy y Shapely.
"""
from pathlib import Path
import numpy as np,sys,json,hashlib
from itertools import combinations
from scipy.optimize import least_squares
from shapely import contains_xy
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
import medir as m
src=m.src
v=292662910
eje=np.array(next(q[2][::-1] for q in m.leer(src/'BaseOriginal/Base_Sepulveda/Calles_OSM.json') if int(q[-1])==v))
assert np.linalg.norm(eje[0]-[-5.27,-32.15])<.001
A,B=m.huella(547)[:2]
U=(B-A)/np.linalg.norm(B-A);V=np.array([-U[1],U[0]])
def calle(s,e):return A+s*U+e*V
def coord(xy):return np.array([(xy-A)@U,(xy-A)@V]).T
def indices(grade,heights):
 order=np.argsort(grade);D=grade[order];Z=heights[order]
 results=[]
 # Dos observadores distinguieron tres tabicas en el recorte inferior. Solo se ensayan esos tres cambios.
 # Se dejan al menos dos ecos en cada grupo y se prueba toda partición ascendente.
 for cuts in combinations(range(2,len(D)-1),3):
  breaks=[0,*cuts,len(D)]
  if np.min(np.diff(breaks))<2:continue
  gs=[Z[a:b] for a,b in zip(breaks,breaks[1:])]
  levels=np.array([np.mean(val) for val in gs])
  if min(np.diff(levels))<=0:continue
  delta=np.concatenate([val-h for val,h in zip(gs,levels)])
  err=float(np.sqrt(np.mean(delta**2)))
  gaps=np.array([[D[i-1],D[i]] for i in cuts])
  shape=dict(rmse_local_m=round(err,5),cotas_locales_m=levels.round(5),intervalos_entre_ecos_m=gaps.round(5),bordes_intermedios_m=gaps.mean(axis=1).round(5),muestras_por_grupo=np.diff(breaks))
  results.append((err,shape))
 if not results:raise ValueError('Datos insuficientes para el estudio.')
 return [r[1] for r in sorted(results,key=lambda t:t[0])]
def medir(ruta):
 n=np.load(ruta)
 K=(n['x']>-10)&(n['x']<1)&(n['y']>-35)&(n['y']<-21)
 x,y,z,c=(n[t][K].astype(float) for t in 'xyzc');xy=np.column_stack([x,y])
 S,E=coord(xy).T
 t=(eje[1]-eje[0]);L=np.linalg.norm(t);t=t/L
 d=(xy-eje[0])@t;b=(xy-eje[0])@np.array([t[1],-t[0]])
 u=(d>=0)&(d<=L)&(abs(b)<1.9)&(c==2)
 profile=np.linspace(0,L,80)
 XX=eje[0]+profile[:,None]*t
 G=m.suelo(XX)
 k=(S>1.75)&(S<2.66)&(E>=0)&(E<2.4)&(c==2)
 planes=np.column_stack([np.ones(len(S)),S,E])
 coefs=np.linalg.lstsq(planes[k],z[k],rcond=None)[0]
 landing=dict(n=int(k.sum()),p10_mediana_p90_m=np.quantile(z[k],[.10,.50,.90]).round(4),coeficientes=coefs.round(6),centro_puerta_local_z_lectura_210_m=round(float(coefs@[1,2.1,0]),4),lectura='Clase 2 en ventana 1,75 < S < 2,66 y 0 ≤ E < 2,40 m desde la esquina con la fachada. Plano local Z = c + a·S + b·E. La entrada de Trigo 3 se representa como control en S = 2,10 m.')
 # Tendencia de orientación del tramo inferior. Un eje OSM no fija la orientación de las juntas.
 q=(E>=0)&(E<2.82)&(S>.3)&(S<1.6)&(c==2)
 sol=np.linalg.lstsq(planes[q],z[q],rcond=None)[0]
 H=least_squares(lambda r:planes[q]@r-z[q],sol,loss='soft_l1',f_scale=.045).x
 factor=float(H[2]/H[1]);D=S+factor*E
 r=(E>=0)&(E<2.82)&(D>=.70)&(D<2.70)&(c==2)
 cov=np.flatnonzero(r)[np.argsort(D[r])]
 assert len(cov)>=12
 R=indices(D[r],z[r]);a1=R[0];b1=R[1]
 checks=[]
 for i in cov:
  keep=r.copy();keep[i]=False
  h=indices(D[keep],z[keep])[0]
  checks.append(h['bordes_intermedios_m'])
 span=np.array([np.min(checks,axis=0),np.max(checks,axis=0)]).T
 # En las dos opciones se mide cuánto corta la propuesta a la superficie de juego.
 for study in [a1,b1]:
  P=[];H0=[];interval=[.7,*study['bordes_intermedios_m'],2.7]
  for j,(d0,d1) in enumerate(zip(interval,interval[1:])):
   for d0x in np.linspace(d0+.001,d1-.001,15):
    for ee in np.linspace(.075,2.31,15):
     P.append(calle(d0x-ee*factor,ee));H0.append(study['cotas_locales_m'][j])
  err=np.array(H0)-m.suelo(np.array(P))
  study['comparacion_malla_juego_m']=dict(n=len(err),minimo=round(float(err.min()),4),maximo=round(float(err.max()),4),p95_abs=round(float(np.quantile(abs(err),.95)),4),marcas_sobre_7cm=int((abs(err)>.07).sum()))
 # Registrar la coincidencia del trazo con las masas vecinas y con la altura provisional del suelo.
 huellas=unary_union([Polygon(m.huella(i)) for i in [373,374,492,493,544,546,547]])
 ancho_muestra=2.34
 tira=Polygon([calle(Y-factor*e,e) for Y,e in [(.70,.03),(2.70,.03),(2.70,ancho_muestra),(.70,ancho_muestra)]])
 tubo=[calle(Y-factor*1.41,1.41) for Y in [.70,2.63]]
 topologia=dict(soporte_muestra_m2=round(tira.area,4),solape_muestra_adyacentes_m2=round(tira.intersection(huellas).area,5),margen_tubo_eje_m=round(LineString(eje).distance(LineString(tubo)),4),ancho_de_exhibicion_m=ancho_muestra,lectura='La banda de visualización se corta dentro de la franja estudiada. La posición del tubo es un recurso de estudio centrado en 2,82 m de recorte. Falta medir su eje, anchura, secciones, anclajes y altura.')
 assert tira.intersection(huellas).area<.001
 output=dict(via_osm=v,nombre='Enlace de Los Fueros con el Conde, frente a Trigo 3',fecha_revision='2026-12-14',proyecto='Estudio aislado. No insertar en tránsito ni colisión.',nube_sha256=hashlib.sha256(Path(ruta).read_bytes()).hexdigest(),credito=m.leer(m.aqui/'control.json')['credito']+' Eje © OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright',xy_local_origen=[437250,4572050,900],eje=dict(puntos=eje,longitud_m=round(float(L),5),n_ecos_c2_a_menos_de_190cm=int(u.sum()),ultimo_apoyo_c2_m=round(float(max(d[u])),5),tramo_superior_sin_apoyo_de_suelo_m=round(float(L-max(d[u])),5),cota_local_malla_m=G[[0,-1]].round(4)),fachada=dict(id='F0547-00-000',origen=A,direccion_s=U,direccion_e=V),meseta=landing,orientacion=dict(coeficientes_plano=H.round(7),factor=factor,n=int(q.sum()),lectura='Franja S 0,30–1,60 m y E 0–2,82 m. Tendencia lineal robusta. Distancia parametrizada D = S + factor·E. E positiva hacia la calle. El plano orienta el recorte, sin imponer huellas ni tabicas.'),visual=dict(hecho='Dos lecturas independientes de una misma vista DGC del 13/04/2015 reconocen tres tabicas claras antes de la meseta de la puerta, cinco claras después y tubo oscuro con retorno curvo. El comienzo sale del encuadre y el tramo superior tiene ocultaciones.',limite='Se representan únicamente tres cambios como análisis de sensibilidad entre D 0,70 y 2,70 m. Los extremos de la muestra no son juntas comprobadas. La mitad superior y el total permanecen abiertos.'),banda_inferior=dict(n=int(r.sum()),intervalo_D=[.7,2.70],intervalo_E=[0,2.82],resumen='Particiones ascendentes de cuatro grupos con dos observaciones por grupo como mínimo. Se retienen los dos menores errores locales, con bordes a mitad del vacío entre observaciones. Las cotas son medias del grupo. La proporción de las huellas y contrahuellas es una hipótesis de estudio.',alternativa_a=a1,alternativa_b=b1,intervalos_retirando_un_eco_m=span.round(5),amplitud_max_m=round(float(np.max(span[:,1]-span[:,0])),5),apoyos_s_e_d_z=np.column_stack([S[cov],E[cov],D[cov],z[cov]]).round(5)),solapes=topologia,conclusion='Al retirar una sola observación cambian las aristas de forma material. Ninguna de las dos alternativas se ha aceptado para el juego. La continuidad del paso y los puntos del pasamanos deben comprobarse en calle.')
 m.grabar('control_escalera.json',output)
 print('Sitio',output['eje']);print('Meseta',landing);print('Cambios tentativos',a1,b1);print('Variación',span);print('Solapes',topologia)
if __name__=='__main__':medir(sys.argv[1])
