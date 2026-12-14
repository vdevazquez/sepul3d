"""Comparación cinemática de tres tomas de escaleras. No altera ni los modelos ni la escala del tramo."""
from pathlib import Path
import numpy as np
from scipy.signal import savgol_filter
from scipy.ndimage import binary_closing,binary_opening,label
import ezc3d,sys,os,hashlib,json
D=Path(__file__).resolve().parent
SAL=Path(os.environ.get('RECTA_OUT',D))
ORIG=Path(os.environ.get('CMU',SAL)).resolve()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def norma(x):return np.linalg.norm(x,axis=-1)
def mediana(x):return np.median(x,axis=0)
def numero(x):return float(x)
def serie(x):return [float(q)for q in x]
def sentido(m):return np.array([-1.,0.,0.]) if m=='143_17' else np.array([0.,0.,-1.])
class Toma:
 def __init__(self,m):
    self.m=m
    self.npz=ORIG/f'{m}.npz'
    self.c3d=ORIG/f'{m}.c3d'
    self.d=dict(np.load(self.npz,allow_pickle=False))
    self.c=ezc3d.c3d(str(self.c3d))
    par=self.c['parameters']['POINT']
    self.F=float(self.c['header']['points']['frame_rate'])
    self.inicio=int(self.c['header']['points']['first_frame'])
    self.n=len(self.d['root'])
    pts=self.c['data']['points'][[1,2,0]].transpose(1,2,0)/1000.
    assert pts.shape[1]==self.n
    assert self.F==float(par['RATE']['value'][0]) and par['UNITS']['value'][0]=='mm'
    labels=[k.split(':')[-1] for k in par['LABELS']['value']]
    self.p=dict(zip(labels,pts))
    self.u=sentido(m)
    self.lateral=np.cross(np.array([0.,1.,0.]),self.u)
    self.nv=(round(self.F*.125)//2)*2+1
 def filtrar(self,x,i=0):
    return savgol_filter(x,self.nv,3,delta=1/self.F,deriv=i,axis=0)
 def velocidad(self,l):
    partes=['ANK','HEE','MT5','TOE']
    return np.median(np.stack([norma(self.filtrar(self.p[l+k],1)) for k in partes]),axis=0)
 def estancias(self,umbral=.13):
    lista=[]
    for l in ['L','R']:
       v=self.velocidad(l)
       basta=round(.105*self.F)
       constante=binary_closing(v<=umbral,np.ones(round(.075*self.F)))
       constante=binary_opening(constante,np.ones(basta))
       etiqueta,n=label(constante)
       prev=None
       for i in range(1,n+1):
         j=np.flatnonzero(etiqueta==i)
         pos=mediana(self.d[l.lower()+'tibia'][j])
         if prev and j[0]-prev[-1][-1]<.29*self.F and norma(pos-prev[2])<.055:
           prev[-1]=np.r_[prev[-1],j]
           prev[2]=mediana(self.d[l.lower()+'tibia'][prev[-1]])
         else:
           prev=[int(j[0]),l,pos,j]
           lista.append(prev)
    return sorted(lista,key=lambda p:(p[0],p[1]))
 def probar(self):
    print(self.m,self.F,'/ s')
    for j,(a,l,p,q) in enumerate(self.estancias()):
       z=self.p[l+'ANK']
       print(j,l,q[0],q[-1],len(q),*[round(float(x),3) for x in (p@self.u,p[1],mediana(z[q])@self.u,mediana(z[q])[1])])
if __name__=='__main__' and '--probar' in sys.argv:
 for m in ['83_27','83_35','143_17']:Toma(m).probar()

# Solo se compara el paso entre la primera y la segunda huella de cada ascenso
# y, en los de tres, el de la segunda a la tercera. Quedan aparte el arranque,
# el regreso de espaldas de 143_17 y el apoyo de los dos pies en el último plano.
TRAMOS={'83_27':[(6,7),(7,8)],'83_35':[(6,7),(7,8)],'143_17':[(1,2),(8,9)]}
def cuant(x):return serie(np.quantile(np.asarray(x),[0,.05,.5,.95,1]))
def angulo(a,b):
 return np.rad2deg(np.arccos(np.clip(np.sum(a*b,axis=-1)/(norma(a)*norma(b)),-1.,1.)))
def analizar(t,h):
 d=t.d
 est=t.estancias(h)
 med=[]
 for i,j in TRAMOS[t.m]:
   a,l,u,q=est[i];b,r,v,z=est[j]
   assert l!=r and .075<v[1]-u[1]<.25 and .1<(v-u)@t.u<.55
   dt=(b-a)/t.F
   apoyo=np.intersect1d(q,z)
   y=mediana(t.p[l+'ANK'][q])
   x=mediana(t.p[r+'ANK'][z])
   def rodilla(p):
      cadera=d[p.lower()+'hipjoint'][a:b+1]
      rod=d[p.lower()+'femur'][a:b+1]
      pie=d[p.lower()+'tibia'][a:b+1]
      return angulo(rod-cadera,pie-rod)
   intervalo=slice(a,b+1)
   pierna=d[r.lower()+'tibia'][intervalo]
   tronco=d['thorax'][intervalo]-d['root'][intervalo]
   lateral=d['root'][intervalo]@t.lateral
   rod_apoyo,rod_vuelo=rodilla(l),rodilla(r)
   arriba=pierna[:,1]-v[1]
   mov=t.filtrar(d[r.lower()+'tibia'],1)[intervalo]
   contacto=max(0,min(q[-1],z[-1])-max(q[0],z[0])+1)
   registro=dict(frames=[a,b],extremos=[a+t.inicio,b+t.inicio],lado=l+r,delta_s=dt,cadencia=60./dt,
       avance_m=numero((v-u)@t.u),alza_m=numero(v[1]-u[1]),ancho_m=numero(abs((v-u)@t.lateral)),
       marcador_m=[numero((x-y)@t.u),numero(x[1]-y[1])],
       velocidad_m_s=numero((v-u)@t.u/dt),doble_apoyo_s=len(apoyo)/t.F,
       rodilla_apoyo_grados=cuant(rod_apoyo),rodilla_vuelo_grados=cuant(rod_vuelo),
       rodilla_vuelo_maximo_grados=numero(np.max(rod_vuelo)),instante_maximo_rodilla=numero(np.argmax(rod_vuelo)/(b-a)),
       giro_tronco_grados=cuant(np.rad2deg(np.arctan2(tronco@t.u,tronco[:,1]))),
       oscilacion_lateral_m=numero(np.ptp(lateral)),paso_de_cadera_m=numero(d['root'][b,1]-d['root'][a,1]),
       excursion_de_tobillo_m=numero(np.max(arriba)),instante_maximo_tobillo=numero(np.argmax(arriba)/(b-a)),
       velocidad_tobillo_m_s=cuant(norma(mov)))
   med.append(registro)
 return med
def describir(t):
  h=.13
  nominal=analizar(t,h)
  prueba=[]
  for v in [.085,.1,.115,.13,.145,.16,.18,.2]:
    res=analizar(t,v)
    prueba.append(dict(umbral_m_s=v,
         frames=[x['frames']for x in res],tiempos=[x['delta_s']for x in res],
         cadencias=[x['cadencia']for x in res],alzados=[x['alza_m']for x in res],avances=[x['avance_m']for x in res]))
  muestra={}
  for l in ['L','R']:
     x=t.p[l+'ANK'];y=t.d[l.lower()+'tibia']
     assert np.isfinite(x).all()
     corr=[]
     for j in range(-4,5):corr.append(numero(np.median(norma(np.roll(x,j,axis=0)[4:-4]-y[4:-4]))))
     muestra[l]=dict(desfase_mas_bajo_frames=int(np.argmin(corr)-4),desfases_m=corr,distancia_vertical_m=cuant(x[:,1]-y[:,1]))
  return dict(toma=t.m,fuentes={n:sha(ORIG/n)for n in [t.m+'.c3d',t.m+'.amc',t.m.split('_')[0]+'.asf']},
       origen=np.round(t.inicio,4).item(),n=t.n,hz=t.F,coincide_reloj=t.F==float(t.d['hz']),
       norma_angular='Grados de flexión desde extensión completa. El tronco es el segmento raíz a tórax y su avance proyectado hacia la escalera. Los instantes son fracciones entre dos inicios de apoyo.',
       eje_frontal=serie(t.u),comprobacion=muestra,subida=nominal,sensibilidad=prueba)
def resumir():
  datos={k:describir(Toma(k))for k in TRAMOS}
  perfil=json.loads(((SAL/'Perfil_recta.json')if(SAL/'Perfil_recta.json').is_file()else D/'Perfil_recta.json').read_text())
  m=perfil['modulos']['10']
  tiempos=[x['delta_s']for x in datos['143_17']['subida']]
  dur=[s for serie in datos['143_17']['sensibilidad']for s in serie['tiempos']]
  salida=dict(fuente='CMU Graphics Lab Motion Capture Database, http://mocap.cs.cmu.edu/. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.',
       criterio='Tiempos de las cabeceras C3D, verificados con POINT RATE. Velocidad mediana de cuatro marcadores C3D de pie y tobillo con derivada Savitzky–Golay cúbica de 15 muestras a 120 Hz o 9 a 60 Hz. Apoyo si es menor que 0,13 m/s, cierre de huecos de 75 ms y mínimo de 105 ms. Reunir dos estancias separadas menos de 290 ms si distan menos de 55 mm. Lectura vertical y horizontal sobre medianas de la posición del tobillo digital en cada estancia. Marco Y superior. El marcador lateral de tobillo ANK se contrasta por separado. Su desviación incluye el espesor de la pierna.',
       alcance='Solo dos apoyos sucesivos por ejercicio. Son referencias cinemáticas de laboratorio. No aportan evidencia del número o geometría de los escalones de Sepúlveda. El regreso de espaldas y la salida se excluyen de la estimación de descenso. Las velocidades indican la frecuencia de apoyo sobre una huella por paso. Cuantiles mínimo, p5, mediana, p95 y máximo.',
       control=datos,comparacion=dict(hipotesis=10,huella_m=m['huella'],alza_m=m['contrahuella'],
          velocidad_equivalente_m_s=[m['huella']/q for q in tiempos],sensibilidad_m_s=cuant(m['huella']/np.array(dur)),
          velocidades_de_ensayo=[dict(vel_m_s=v,cadencia_min=60*v/m['huella'],duracion_nivel=m['huella']/v)for v in (.35,.65,.76,1.15,1.36)]))
  (SAL/'Pasos_CMU.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
  for k,t in datos.items():
    print(k,t['hz'],t['coincide_reloj'])
    for s in t['subida']:
        print(' '.join(str(s[u])if isinstance(s[u],list)else str(round(s[u],3))for u in ['frames','cadencia','avance_m','alza_m','doble_apoyo_s','rodilla_vuelo_maximo_grados','instante_maximo_rodilla','excursion_de_tobillo_m','instante_maximo_tobillo','oscilacion_lateral_m']))
  print(salida['comparacion'])
if __name__=='__main__' and '--probar' not in sys.argv:resumir()

