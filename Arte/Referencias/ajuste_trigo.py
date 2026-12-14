"""Intersección de las bandas de pavimento del Trigo y la entrada a España.
python ajuste_trigo.py PNOA_2025_437_4573.laz PNOA_2025_437_4572.laz ../../BaseOriginal
Solo ajusta la apariencia. Se comparan las bandas con el eje OSM al final.
"""
from lectura_moviles import *
from scipy.optimize import minimize
from shapely import Point,Polygon,LineString,union_all
from ajuste_p04 import borde

T=np.array([.88,.475]);T/=np.linalg.norm(T);N=np.array([-T[1],T[0]])
A=np.array([8.5,-44.])
def uv(q):
 a=np.array(q)-A
 return np.stack((a@T,a@N),axis=-1)
def xy(u,v):return A+T*u+N*v
kn=np.array([0,2.5,5,7.5,10,12.5,15,20,24,27,30,33,36,39,42,45])
prior_r=np.array([-2.3,-3.8,-5.0,-6.0,-6.8,-7.3,-7.55,-7.75,-7.55,-7.4,-7.12,-6.65,-6.12,-5.46,-4.40,-3.4])
prior_l=np.array([1.7,.3,-1.0,-2.05,-2.88,-3.36,-3.6,-3.75,-3.63,-3.5,-3.15,-2.8,-2.15,-1.46,-.4,.6])

def preparar(paths):
 import laspy
 f=[]
 for path in paths:
  d=laspy.read(path)
  x,y,z=(np.asarray(a)-k for a,k in zip([d.x,d.y,d.z],[437250,4572050,900]))
  m=(x>5)&(x<61)&(y>-62)&(y<-20)
  f.append(np.c_[x[m],y[m],z[m],d.intensity[m],d.point_source_id[m]])
  del d
 a=np.vstack(f)
 b=a[abs(a[:,2]-piso(*a[:,:2].T))<.09]
 assert np.all(b[:,4]==7531),'Vuelos distintos. Vuelva a calibrar el contraste.'
 return *uv(b[:,:2]).T,b[:,3]

def perfil(datos,side):
 u,v,I=datos
 pr=prior_l if side>0 else prior_r
 dx=v-np.interp(u,kn,pr)
 mask=(u>0)&(u<45)&(abs(dx)<1.17)
 U,V,C=u[mask],v[mask],I[mask]
 x=np.column_stack([np.interp(U,kn,v)for v in np.eye(len(kn))])
 def ajuste(indice,umbral=5950):
  pres=(C>umbral)*2.-1
  def fun(w):
   d=side*(V-x@w)
   return np.sum((1-np.tanh(d/.127)*pres)[indice])+np.sum((w-pr)**2)*1.5+17*np.sum(np.diff(np.diff(w)/np.diff(kn))**2)
  r=minimize(fun,pr,bounds=[(h-.91,h+.91)for h in pr])
  return r.x
 q=ajuste(slice(None))
 d=side*(V-x@q)
 # Las cinco particiones son controles internos. No miden la fecha ni la precisión absoluta.
 rng=np.random.default_rng(815)
 particion=rng.permutation(len(C))%5
 ciego=np.empty_like(d)
 for k in range(5):
  h=particion==k
  ciego[h]=side*(V[h]-x[h]@ajuste(~h))
 secciones=[]
 for j in range(len(kn)-1):
  m=(U>=kn[j])&(U<kn[j+1])
  grupos=[C[k] for k in [m&(d<0),m&(d>=0)]]
  secciones.append(dict(inicio_fin_u_m=kn[j:j+2].tolist(),n_por_lado=list(map(len,grupos)),
   mediana_intensidad=[int(np.median(g))if len(g)else None for g in grupos],
   acierto_fuera_ajuste=round(np.mean((ciego[m]>0)==(C[m]>5950)),3)if m.any()else None,
   bilateral=bool(min(map(len,grupos))>=3)))
 obs=U<27 if side>0 else U>=0
 q_xy=np.array([xy(s,g)for s,g in zip(kn,q)])
 return dict(lado='izquierda' if side>0 else 'derecha',secciones=secciones,
  ventana_centro_v_m=pr.tolist(),u_m=kn.tolist(),v_m=q.round(4).tolist(),
  v_umbral_5550_m=ajuste(slice(None),5550).round(3).tolist(),v_umbral_6350_m=ajuste(slice(None),6350).round(3).tolist(),
  xy_m=q_xy.round(3).tolist(),n_evaluados=int(np.sum(obs)),acierto_cinco_particiones=round(np.mean((ciego[obs]>0)==(C[obs]>5950)),4),
  limite='Desde u=27 no se ve el segundo lado. El ajuste allí solo suaviza el extremo y no delimita pavimento.' if side>0 else 'El extremo se enlaza con la transición transversal de P03.')

def propuesta(ri,li):
 # Los tramos u<5 de la izquierda y u<15 de la derecha quedan fuera de la propuesta.
 # P03 enlaza con el paño P02 y el cambio transversal en u≈43–45.
 right=ri['xy_m'];left=li['xy_m']
 F=[49.67,-25.75];X=[50.31,-25.61];Q=[38.53,-37.95]
 return dict(P03=[[47.35,-20.64],X,F,[46.07,-23.72],[44.94,-23.08]],
  T01=[[28.66,-49.45],[40.77,-41.27],Q,*right[6:11][::-1],[26.53,-46.30]],
  T02=[[13.97,-39.7],[21.85,-32.48],[26.02,-28.65],[27.53,-28.4],[33.98,-32.56],[33.84,-34.10],*left[2:9][::-1]],
  T03=[Q,*right[10:-1],F,X,[48.66,-27.93],[46.46,-30.99],[44.49,-33.77],[43.55,-35.08],[42.75,-34.74],[41.15,-35.66]])

def controles(pisos,ri,li,base):
 rutas=leer(base/'Calles_OSM.json')
 via=LineString([xy for id in (292739224,32451203,32451172)for d in rutas if int(d[5])==id for xy in d[2]])
 edificios=leer(base/'Volumenes_Catastro.json')
 d=union_all([Polygon(r[0],r[1:]) for i,(_,r)in enumerate(edificios)if i in (541,542,543,549,550,551,552,747,748,749,750)])
 plaza=leer(raiz/'Ajuste_P04.json')['propuesta']
 G=[Polygon(h['puntos'])for h in plaza if h['id']!='P03']
 out=[]
 for i,vs in pisos.items():
  g=Polygon(vs)
  assert g.is_valid and g.intersection(d).area<.001 and g.intersection(union_all(G)).area<.001
  G.append(g)
  out.append(dict(id=i,tipo='losa_clara',azimut=dict(P03=135,T01=56,T02=48,T03=36)[i],
   puntos=vs,m2_previos_al_recorte=round(g.area,3),margen_eje_m=round(via.distance(g),4)))
 cruce=via.intersection(Polygon(pisos['P03']))
 anchos=[]
 for j in range(5,26,2):
  c=np.array(via.interpolate(j).coords[0])
  r=np.array(via.interpolate(j+1).coords[0])-np.array(via.interpolate(j-1).coords[0])
  rn=np.array([-r[1],r[0]])/np.linalg.norm(r)
  sec=LineString([c-5*rn,c+5*rn])
  ancho=np.array([Point(*c).distance(sec.intersection(LineString(l['xy_m'])))for l in (ri,li)])
  assert np.all(np.isfinite(ancho))
  anchos.append(dict(s_m=j,derecha_izquierda_m=ancho.round(3).tolist(),ancho_aparente_m=round(sum(ancho),3),
   centro_respecto_eje_m_positivo_izquierda=round((ancho[1]-ancho[0])/2,3)))
 return out,anchos,[round(via.project(Point(*v)),3)for v in cruce.coords]

def foto(li):
 k=leer(geom/'control_carcel.json')['variantes'][1]
 vs=li['xy_m'][3:10]
 px=proyectar(k['pose'],np.c_[vs,piso(*np.array(vs).T)],k['focal_px'],[640,480])
 marca=np.array([[199,958],[480,930],[688,895],[840,863],[1021,823],[1092,800],[1127,788]])
 return dict(credito='Benjamín Núñez González, 02/07/2016 · CC BY-SA 4.0 · Fotografias/carcel.jpg. Enlaces en Fotografias.csv.',
   criterio='Transición clara a oscura en perspectiva sobre imagen de 1280 × 960 px. Miniatura local de 330 × 247 px. Mayor duda en el punto inferior y donde el elemento amarillo oculta el borde. El modelo no usa el trazo de la foto como entrada.',
   proyeccion_px=px.round(2).tolist(),lectura_aproximada_px=marca.tolist(),
   diferencia_vertical_px=(px[:,1]-marca[:,1]).round(2).tolist())

def historial():
 info=leer(raiz.parent/'Calles/Atributos_OSM.json')
 casos=[]
 for id,primera,n in [(292739224,3,8),(32451203,6,10)]:
  q=next(m for m in info['vias']if m['id']==id)
  assert q['version']==n and q['etiquetas']['surface']=='asphalt'
  casos.append(dict(eje=id,historial=f'https://api.openstreetmap.org/api/0.6/way/{id}/history.json',
   asfaltado_desde_version=primera,version_revisada=n,fecha_version=q['fecha_edicion']))
 return dict(autor='© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright',
  consulta_historia='2026-12-14',calzadas=casos,
  lectura='Ambas vías figuran como asphalt desde el 27/01/2021. Versiones anteriores sin etiqueta de superficie y ninguna versión con width. Se desconoce la fecha real del pavimento. La foto de 2016 muestra juntas del pavimento oscuro. Se reserva una franja sin dibujo de juntas y se ajustan solo los paños claros. El eje OSM sirve de contraste longitudinal y no interviene en la separación por intensidad.')

if __name__=='__main__':
 U,V,I=preparar(sys.argv[1:3])
 r=perfil((U,V,I),-1);l=perfil((U,V,I),1)
 tr=borde((U,V,I/(5550/.54),None),'Trigo-P03','u',-3,0,45,43.5,1,1.9)
 out,anchos,cruce=controles(propuesta(r,l),r,l,Path(sys.argv[3])/'Base_Sepulveda')
 detalle=dict(titulo='Prueba de los cambios de pavimento en Trigo y en la entrada a España',
  vuelo='13/09/2025 · 437-4572 y 437-4573 · pasada 7531',fuente=leer(raiz/'Lectura_moviles.json')['credito'],
  referencia='E−437250, N−4572050, H−900, en metros. Las abscisas u y v parten de A. La distancia s parte del eje 292739224 y sigue por 32451203. s y u no son intercambiables.',
  A=A.tolist(),u=T.round(9).tolist(),v=N.round(9).tolist(),n_suelo=len(U),
  criterio='Retornos a menos de 9 cm de suelo2025. Envolvente X 5 a 61, Y −62 a −20. Para cada lado se mide un cambio de intensidad en una ventana de ±1,17 m, con umbral bruto local 5950. Se favorece la continuidad entre segmentos y se repite a 5550 y 6350. El cambio final de P03 se normaliza contra 5550/0,54 por la transición a menor brillo de la plaza. Ningún cambio de cota ni de colisión.',
  limites='Las mediciones de prueba y de ajuste provienen de un único vuelo. Las marcas de intensidad no permiten identificar el material, la junta ni el color. No hay observación bilateral ante el muro de la Cárcel en u≥27. P03 y T03 tienen remates provisionales. T03 excluye el pretil entre Trigo 8 y 9. El ancho central indicado solo es aparente. A la izquierda en u=5–10 la separación es débil. A la derecha del eje al inicio no se superpone ninguna banda a la zona de retornos ambiguos.',
  margen_izquierdo=l,margen_derecho=r,transicion_final=tr,observacion_2016=foto(l),osm=historial(),
  anchuras_sobre_normales_osm=anchos,tramo_eje_cruzado_por_P03_m=cruce,propuesta=out)
 (raiz/'Ajuste_Trigo.json').write_text(json.dumps(detalle,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Reflejos',len(U),'Acierto interno derecha e izquierda',r['acierto_cinco_particiones'],l['acierto_cinco_particiones'])
 print('P03 cubre',cruce,[(i['id'],i['m2_previos_al_recorte'],i['margen_eje_m'])for i in out])
