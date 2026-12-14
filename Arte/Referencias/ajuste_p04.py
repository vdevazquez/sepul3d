"""Contraste de cambios de acabado en la Plaza de España.
Uso: python ajuste_p04.py PNOA_2025_437_4573.laz
Escribe un archivo de propuesta. Nunca modifica el trazado ni la rasante.
"""
from lectura_moviles import *
from scipy.optimize import minimize
from shapely import Polygon,union_all

A=np.array([56.5,-22.25]); B=np.array([83.,-34.])
t=(B-A)/np.linalg.norm(B-A); n=np.array([t[1],-t[0]])
esquinas_anteriores=[[56.5,-22.25],[60.5,-13.25],[87.25,-25],[83,-34]]
sur_anterior=[[67.50,-31.25],[73.65,-33.95],[81.81,-36.68]]
def uv(q):
 a=np.array(q)-A
 return np.stack((a@t,a@n),axis=-1)
def preparar(path):
 import laspy
 d=laspy.read(path)
 x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
 m=(x>45)&(x<95)&(y>-49)&(y<2)
 a=np.c_[x[m],y[m],z[m],d.intensity[m],d.point_source_id[m]]
 b=a[abs(a[:,2]-piso(*a[:,:2].T))<.09]
 assert np.all(b[:,4]==7531),'Vuelos distintos. Vuelva a calibrar el contraste.'
 p90=np.percentile(b[:,3],90)
 u,v=uv(b[:,:2]).T
 return u,v,b[:,3]/p90,p90

def borde(datos,nombre,coord,x0,x1,inicio,fin,direccion,margen=.90):
 u,v,I,_=datos
 U,V=(u,v)if coord=='v'else(v,u)
 referencia=inicio+(U-x0)/(x1-x0)*(fin-inicio)
 m=(U>=x0)&(U<x1)&(V>=referencia-margen)&(V<referencia+margen)
 x,y,c=U[m],V[m],I[m]
 # Se ajusta el cambio entre valores bajos y altos por un segmento. El umbral solo es local.
 def sep(q):return y-q[0]-(x-x0)/(x1-x0)*(q[1]-q[0])
 def prueba(indice,umbral):
  obs=np.sign(c-umbral)
  def residuo(q):
   lado=np.tanh(.5*sep(q)*direccion/.045)
   return np.sum((1-obs*lado)[indice])+(.50/margen**2)*((q[0]-inicio)**2+(q[1]-fin)**2)
  r=minimize(residuo,[inicio,fin],bounds=[(inicio-margen*.65,inicio+margen*.65),(fin-margen*.65,fin+margen*.65)])
  return r.x
 q=prueba(slice(None),.54)
 s=sep(q)*direccion
 clases=[c[s<0],c[s>=0]]
 rng=np.random.default_rng(814)
 disp=np.std([prueba(rng.integers(len(c),size=len(c)),.54)for i in range(32)],axis=0)
 return dict(limite=nombre,eje_perpendicular=coord,desde_hasta_m=[x0,x1],semiancho_ventana_m=margen,
   n=len(c),m_inicio_fin=q.round(3).tolist(),n_baja_alta=list(map(len,clases)),
   medianas_I_P90=[round(float(np.median(g)),3)for g in clases],
   coincidencia_umbral=round(np.mean((c>.54)==(s>0)),4),
   desviacion_remuestreo_m=disp.round(3).tolist(),
   limite_umbral_050_m=prueba(slice(None),.50).round(3).tolist(),
   limite_umbral_058_m=prueba(slice(None),.58).round(3).tolist())

def piezas():
 # Esquinas redondeadas según los cambios de intensidad. Se enlazan con vértices DGC y firmes existentes.
 c1=[57.00,-22.56];c2=[61.06,-13.51];c3=[87.4,-24.91];c4=[83.29,-34.31]
 e=[84.6,-35.55];w=[59.28,-27.25]
 banda=[[60.33,-27.18],[69.89,-31.51],[77.18,-34.81],[84.3,-38.05]]
 sur=[[59.5,-29.43],[63.91,-31.44],[72.93,-38.23],[82.69,-42.28]]
 p=dict(P01=[c1,c2,c3,c4],
  P02=[[50.69,-11.28],[52.46,-7.77],[59.56,-9.08],[63.83,-9.81],[71.36,-10.84],[77.21,-11.64],[77,-15.58],[83.1,-19.5],[89.4,-22.4],e,c4,c3,c2,c1,[50.31,-25.61],[47.35,-20.64]],
  P03=[[47.35,-20.64],[50.31,-25.61],[46.98,-24.83],[44.48,-26.91],[41.53,-28.82],[39.53,-28.32]],
  P04=[[50.31,-25.61],c1,c4,e,*banda[::-1],w,[55.76,-26.39],[55.24,-26.32]],
  P05=banda+sur[::-1],
  P06=[w,banda[0],*sur,banda[-1],e,[86.41,-37.89],[85.57,-39.72],[84.81,-41.46],[83.94,-43.44],[80.28,-45.1],
       [72.36,-40.77],[71.43,-39.3],[67.03,-35.89],[63.22,-33.16],[60.47,-32.11],[57.99,-31.16],[58.37,-30.19]])
 ps=[Polygon(vs)for vs in p.values()]
 total=union_all(ps)
 assert all(g.is_valid for g in ps) and not len(total.interiors)
 assert abs(sum(g.area for g in ps)-total.area)<.001
 return [dict(id=k,tipo='adoquin_plaza' if k in ['P01','P05']else 'losa_clara',
   azimut=24 if k in ['P01','P05']else 135 if k=='P03' else 114,puntos=vs,
   m2_previos_al_recorte=round(Polygon(vs).area,3))for k,vs in p.items()]

def foto():
 # Cámara auxiliar. Aprovecha bancos y la esquina de P01. No usar como validación independiente de esos mismos puntos.
 from scipy.optimize import brentq
 def cruzar(pose,px):
  p,f,c=pose
  X,Y,Z,az,el,bank=p
  R=Rotation.from_euler('ZYX',[az,bank,el]).as_matrix()
  a,b=(np.array(px)-c)/f
  r=np.array([a,1,-b])@R.T
  def dif(s):
   x,y,z=p[:3]+s*r
   return z-piso(x,y)
  s=next(j*.1 for j in range(1,501)if dif(j*.1)<0)
  return p[:3]+brentq(dif,s-.1,s)*r
 lectura=leer(raiz/'Lectura_moviles.json')
 cam=lectura['norte']
 x,y=esquinas_anteriores[-1]
 obj=np.r_[cam['control_xyz_m'],[b['asiento_xyz_m']for b in lectura['bancos']],[[x,y,piso(x,y)]]]
 marcas=np.r_[cam['control_xy_px'],cam['asientos_xy_px'],[[783,565]]]
 exterior=[(243,540),(310,554),(460,577),(630,606),(830,635),(955,654)]
 pos=[]
 def altura(p):return p[2]-piso(*p[:2])
 for k in cam['poses']:
  f=k['focal_px']
  def res(p):
   e=proyectar(p,obj,f,[480,360])-marcas
   return np.r_[e[:12].ravel()/9,e[12:].ravel()/10,(altura(p)-1.60)/.20]
  p=least_squares(res,cam['poses'][0]['pose'],loss='soft_l1').x
  err=np.linalg.norm(proyectar(p,obj,f,[480,360])-marcas,axis=1)
  suelo=np.array([cruzar((p,f,[480,360]),pix)for pix in exterior])
  error=np.linalg.norm(proyectar(p,suelo,f,[480,360])-exterior,axis=1)
  assert error.max()<.5
  pos.append(dict(focal_px=f,pose=p.round(8).tolist(),altura_m=round(altura(p),3),
    mediana_max_ajuste_px=np.percentile(err,[50,100]).round(2).tolist(),cruces_uv_m=uv(suelo[:,:2]).round(3).tolist()))
 return dict(fuente='Fotografias/norte.jpg · Rowanwindwhistler · 18/08/2012 · CC BY-SA 3.0 · enlaces en Fotografias.csv',
  metodo='12 referencias de edificios y 7 asientos de Lectura_moviles.json más la antigua esquina SE de P01 en (783,565) px. Banda exterior ajena al ajuste. La cámara para contrastar asientos se resuelve por separado solo con edificios.',
  pixeles_banda_exterior=exterior,variantes=pos)
def elaborar(path):
 datos=preparar(path)
 franjas=[('P01 oeste','u',-9,-1,.7,.7,-1,1.25),('P01 este','u',-9,-1,29,29,1,1.25),
  ('P01 norte','v',1.2,28.8,-10,-10,-1,1.25),('P01 sur','v',.5,29.3,0,0,1,1.25),
  ('P04 sur completo','v',4.5,31.9,3,3,-1),('P04 sur mitad oriental','v',18,29,3,3,-1),
  ('P05 sur oeste','v',5.5,11,5.5,5.5,1),('P05 sur centro','v',10,22,5.5,7.8,1),
  ('P05 sur este','v',21,31,7.8,7.8,1),('P05 este','u',3.5,7.8,32,32,1)]
 return dict(titulo='Banda meridional de la Plaza de España · propuesta de apariencia sin cambios de altura ni colisión',
  fuente=leer(raiz/'Lectura_moviles.json')['credito'],vuelo='437-4573, 13/09/2025, pasada 7531',
  ejes='Metros locales X=E−437250, Y=N−4572050, Z=H−900. EPSG:25830. Ejes auxiliares u y v desde A, v aumenta hacia la acera sur.',
  A=A.tolist(),u=t.round(9).tolist(),v=n.round(9).tolist(),
  metodo='Retornos a menos de 0,09 m de suelo2025, 45<X<95 y −49<Y<2. Intensidad de un solo vuelo normalizada por percentil 90 local. Corte 0,54. Ajuste robusto de una recta en ventanas alrededor de las transiciones. Se repite 32 veces por remuestreo con reemplazo y a dos umbrales distintos.',
  advertencia='Muestras del mismo vuelo. La dispersión no incluye error sistemático ni constituye precisión topográfica. Intensidad sensible al material y ángulo. Sombras del vuelo óptico, coches, terrazas y zonas sin eco. P05 oeste, P06 y uniones redondeadas son especialmente provisionales. No se deduce despiece, bordillo, peralte, rampa ni escalón. P03 y extremos exteriores de P02 se conservan. Recortar contra Catastro.',
  n_en_banda=len(datos[0]),P90=datos[-1],p01_anterior=esquinas_anteriores,p04_anterior_ribete=sur_anterior,
  distancias_previas_al_canto_largo_m=uv(sur_anterior)[:,1].round(3).tolist(),
  cambios=[borde(datos,*s)for s in franjas],contraste_2012=foto(),propuesta=piezas())
if __name__=='__main__':
 resultado=elaborar(Path(sys.argv[1]))
 (raiz/'Ajuste_P04.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Retornos, segmentos y polígonos',resultado['n_en_banda'],len(resultado['cambios']),len(resultado['propuesta']))
