"""Contraste de las dos siluetas de septiembre de 2025 junto a la Barbacana.
Entrada permitida: tesela fuente o NPZ de Arte/Calzada/lectura.py.
No publica posiciones de vehículos en la capa del juego.
"""
from pathlib import Path
from datetime import datetime,timezone,timedelta
from tempfile import TemporaryDirectory
import hashlib,json,math,sys
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent
A=D.parents[3]/'Arte'
sys.path.insert(0,str(A/'Calzada'))
import lectura as l
def leer(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ficha=leer(A/'Precision/Teselas_2025.json')[0]
borde=A/'Precision/Barbacana/roturas.json'
r=leer(borde);O,T,N=map(np.array,[r['O_local'],r['T'],r['N']]);B=np.column_stack([T,N])
def local(uv):return np.asarray(uv)@B.T+O
def curvo(uv):return np.column_stack(l.proj(local(uv)))
def uv(xy):return (xy-O)@B
def perfil(k):return uv(np.array([s[k][:2]for s in r['secciones']]))
def wlinea(k,u):
 z=perfil(k)
 return np.interp(u,z[:,0],z[:,1])
def utc(gps):
 # Tiempo GPS ajustado de la cabecera LAS. En septiembre de 2025 GPS−UTC era 18 s.
 return (datetime(1980,1,6,tzinfo=timezone.utc)+timedelta(seconds=1e9+float(gps)-18)).isoformat()
def recorte(path):
 with TemporaryDirectory()as t:
  npz=Path(t)/'franja.npz'
  if path.suffix.lower()=='.laz':l.recortar(path,npz)
  else:npz=path
  p=np.load(npz)
  assert str(p['sha256'])==ficha['sha256']
  assert p['origen'].tolist()==r['origen']
  return p['d'].copy()
def foto(path):
 a,_,_,b,c,e=[float(s)for s in path.with_suffix('.jgw').read_text().splitlines()]
 assert a==.25 and b==-.25
 rgb=np.asarray(Image.open(path))
 i,j=np.mgrid[640:826,900:1040]
 en=np.c_[a*j.flatten()+c-r['origen'][0],b*i.flatten()+e-r['origen'][1]]
 return uv(en),rgb[i,j].reshape(-1,3).astype(float).mean(axis=1)
def rectangulo(p):
 # Envolvente de área mínima en las direcciones de los lados de la nube convexa.
 from scipy.spatial import ConvexHull
 hull=ConvexHull(p)
 aristas=np.diff(p[np.r_[hull.vertices,hull.vertices[0]]],axis=0)
 ang=np.arctan2(aristas[:,1],aristas[:,0])
 ang=(ang+np.pi/4)%(np.pi/2)-np.pi/4
 def buscar(t):
  m=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
  q=p@m;lo=np.min(q,axis=0);hi=np.max(q,axis=0)
  centro=(lo+hi)@m.T*.5
  esquinas=np.array([lo,[hi[0],lo[1]],hi,[lo[0],hi[1]]])@m.T
  return {'centro_uw':centro,'angulo_grados':np.degrees(t),'largo':hi[0]-lo[0],'ancho':hi[1]-lo[1],'esquinas_uw':esquinas}
 return min((buscar(t)for t in ang),key=lambda q:q['largo']*q['ancho'])
def ajustar_suelo(q,u,w,x,y):
 a=(q[:,8]==2)&(abs(u-x)<4.8)&(w>-5.9)&(w<-.86)&(q[:,2]<76.85)&(abs(q[:,5])<.12)
 M=np.c_[np.ones(len(u)),u-x,w-y,(w-y)**2]
 for _ in range(3):
  c=np.linalg.lstsq(M[a],q[a,2],rcond=None)[0]
  a&=abs(q[:,2]-M@c)<.095
 return q[:,2]-M@c,{'n':int(a.sum()),'parametros':c,'origen_uw':[x,y],'p90_error_m':np.percentile(abs(q[a,2]-M[a]@c),90)}
def vehiculo(q,pos,nom,x,y,iz,de,fotos):
 u,w=pos.T
 h,plano=ajustar_suelo(q,u,w,x,y)
 mask=(abs(u-x)<2.8)&(w>iz)&(w<de)&(h>.29)&(h<2.06)
 d=q[mask];p=pos[mask];h=h[mask]
 assert np.all(d[:,7]==7531)
 t=d[:,12];tc=t-np.mean(t)
 caja=rectangulo(p);c=caja['centro_uw'];a=local(c)
 eje=curvo(np.array([c]))[0]
 indices=np.argsort(t)
 lineas=np.cumsum(np.r_[0,np.diff(t[indices])>.00035])
 grupos=np.empty_like(lineas);grupos[indices]=lineas
 def medida(omitida):
  z=rectangulo(p[grupos!=omitida])
  return [*z['centro_uw'],z['angulo_grados'],z['largo'],z['ancho']]
 pruebas=np.array([medida(g)for g in np.unique(grupos)])
 # Se compensa un movimiento hipotético hacia u decreciente.
 # Una misma captura puede ser compatible con varios vehículos y velocidades.
 hipotesis=[]
 for kmh in (0,5,10,15,20,25,30):
  delta=kmh/3.6*tc
  z=rectangulo(p+np.c_[delta,np.zeros_like(delta)])
  hipotesis.append({'kmh':kmh,'desplazamiento_entre_extremos':np.ptp(delta),**z})
 comparacion={}
 for anio,(xy,brillo)in fotos.items():
  # Las dos imágenes tienen el mismo JGW y tamaño de píxel.
  u0,v0=(caja['esquinas_uw'][1]-caja['esquinas_uw'][0])/caja['largo']
  dd=(xy-c)@np.array([[u0,-v0],[v0,u0]])
  pixeles=(np.abs(dd[:,0])<caja['largo']/2)&(np.abs(dd[:,1])<caja['ancho']/2)
  zona=brillo[pixeles]
  comparacion[anio]={'pixeles':int(len(zona)),'media_rgb':np.mean(zona),'p95_rgb':np.percentile(zona,95),
   'sobre_90':int(sum(zona>=90)),'sobre_125':int(sum(zona>=125))}
 esquina=caja['esquinas_uw'];br=c[0]
 # La esquina más próxima al eje no tiene por qué ser la de mayor altura.
 def cotas(k):
  linea=perfil(k)
  # A lo largo de cada lado de la caja, el margen transversal firmado
  # es lineal entre esquinas y quiebros de la polilínea de referencia.
  # Si cambia de signo, hay cruce aunque ninguna esquina esté sobre el eje.
  extra=[]
  for a,b in zip(esquina,np.roll(esquina,-1,axis=0)):
   if abs(a[0]-b[0])<1e-7:continue
   for u0 in linea[:,0]:
    t0=(u0-a[0])/(b[0]-a[0])
    if 0<t0<1:extra.append(a+(b-a)*t0)
  caras=np.vstack([esquina,*extra])
  signo=1 if k=='eje'else -1
  margen=signo*(caras[:,1]-wlinea(k,caras[:,0]))
  puntos=signo*(p[:,1]-wlinea(k,p[:,0]))
  return {'margen_puntos':np.min(puntos),'margen_caja':np.min(margen),
   'min_caja':max(0.,np.min(margen)),'centro_firmado':c[1]-wlinea(k,c[0])}
 distancias={k:cotas(k)for k in ['pie','arranque','coronacion','eje']}
 z=np.column_stack([p,h,(t-t.min())*1000,d[:,8],grupos])
 return {'id':nom,'ventana':{'u':[x-2.8,x+2.8],'w':[iz,de],'altura':[.29,2.06]},
  'n':len(p),'utc':[utc(t.min()),utc(t.max())],'duracion_s':np.ptp(t),
  'pasadas':np.unique(d[:,7]).astype(int).tolist(),'modelo_piso':plano,
  'h_max':np.max(h),'h_p90':np.percentile(h,90),'h_mediana_primer_metro':np.median(h[p[:,0]<p[:,0].min()+1]),
  'h_mediana_central':np.median(h[abs(p[:,0]-br)<.68]),'caja_de_retornos':caja,
  'centro_local':a,'utm':a+np.array(r['origen'][:2]),'s_y_v_suavizados':eje,
  'distancias_a_lineas':distancias,'n_lineas':len(pruebas),'omitir_una_linea':['u','w','angulo','largo','ancho'],
  'minimos_sin_una_linea':pruebas.min(axis=0),'maximos_sin_una_linea':pruebas.max(axis=0),
  'hipotesis':hipotesis,'ortofotos':comparacion,
  'columnas':['u','w','altura_sobre_piso','milisegundos_relativos','clase_las','linea_de_barrido'],'puntos':z[indices]}
def serializar(x):
 if isinstance(x,np.ndarray):return serializar(x.tolist())
 if isinstance(x,(np.int64,np.int32)):return int(x)
 if isinstance(x,(np.float32,np.float64,float)):return round(float(x),7)
 if isinstance(x,dict):return {k:serializar(v)for k,v in x.items()}
 if isinstance(x,list):return list(map(serializar,x))
 return x
def ejecutar(path,destino):
 q=recorte(path);pos=uv(q[:,:2])
 jpg={'julio_2023':A/'Referencias/IGN/PNOA_2023_07_25cm.jpg','expedita_2025':A/'Subida/PNOA_expedita_2025.jpg'}
 assert sha(jpg['expedita_2025'])==leer(jpg['expedita_2025'].with_suffix('.json'))['sha256']
 fotos={k:foto(v)for k,v in jpg.items()}
 lotes=[vehiculo(q,pos,'A',8.2,-2.1,-3.55,-.97,fotos),vehiculo(q,pos,'B',18.7,-2.8,-4.30,-1.56,fotos)]
 sol=leer(A/'Geometria/objetos_pnoa.json')
 assert all(np.linalg.norm(np.array([x['x'],x['y']])-v['centro_local'])>6 for x in sol if x['tipo']=='vehiculo' for v in lotes)
 x={'uso':'Interpretación de una pasada. Los desplazamientos son supuestos de cálculo. No se ha observado una velocidad ni se ha asignado aparcamiento.',
  'sistema':r['crs'],'origen':r['origen'],'O':O,'T':T,'N':N,
  'fuentes':{'laser':{k:ficha[k]for k in ['nombre','url','sha256']},'lectura':sha(A/'Calzada/lectura.py'),'borde':sha(borde),
   'mapas':{k:sha(v)for k,v in jpg.items()},'capa_2023':sha(A/'Geometria/objetos_pnoa.json')},
  'credito':'Obra derivada de PNOA LiDAR y ortoimágenes del IGN y SCNE, CC BY 4.0 scne.es. Junta de Castilla y León, ITACyL. Eje © OpenStreetMap contributors, ODbL 1.0.',
  'u_w':{k:perfil(k)for k in ['eje','pie','arranque','coronacion']},
  'vehiculos':lotes}
 destino.write_text(json.dumps(serializar(x),ensure_ascii=False,indent=2)+'\n')
 for v in lotes:print(v['id'],v['n'],v['s_y_v_suavizados'],v['duracion_s'],v['ortofotos'])
if __name__=='__main__':ejecutar(Path(sys.argv[1]),Path(sys.argv[2])if len(sys.argv)>2 else D/'Medida.json')
