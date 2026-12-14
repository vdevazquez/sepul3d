"""Planos de diagnóstico del pretil y la calle inferior, generados con los recortes locales."""
from pathlib import Path
import subprocess,sys,datetime,os
os.environ['SOURCE_DATE_EPOCH']=str(int(datetime.datetime(2026,12,14,tzinfo=datetime.timezone.utc).timestamp()))
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import numpy as np
import pie_pretil as p
import medir_lateral as m
R=p.R
def load(name):return p.read(R/(name+'.json'))
raw=load('observaciones_pretil');reg=load('medicion_pretil');ctl=load('control_pretil');patch=load('PiePretil')
lt=load('medicion_lateral');tz=load('Calle_inferior_estudio');obs=load('observaciones_lateral')
game=load('prueba_pretil');guia=load('prueba_lateral');bl=load('prueba_pretil_blender')
assert ctl['sha256_malla']==p.sha(R/'PiePretil.json')==bl['archivo_cota_sha256']==game['sha']['./PiePretil.json']
assert ctl['sha256_medicion']==p.sha(R/'medicion_pretil.json')
assert lt['sha256_estudio']==p.sha(R/'Calle_inferior_estudio.json')==guia['sha']['./Calle_inferior_estudio.json']
assert game['coinciden_marchas_y_consultas'] and game['integrado'] and not tz['activo']
W=1440;H=1000
for tag,file in [('r','DejaVuSans'),('b','DejaVuSans-Bold'),('s','DejaVuSerif')]:pdfmetrics.registerFont(TTFont(tag,'/usr/share/fonts/truetype/dejavu/'+file+'.ttf'))
C=canvas.Canvas(str(R/'Control_Pretil.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
C.setTitle('El Salvador · dos niveles bajo el pórtico y el giro de la calle inferior')
C.setAuthor('SEPÚLVEDA — El peso del agua')
ink='#193936';dim='#435B59';jade='#12695D';orange='#AD4A28';gold='#F4C77D';pale='#E9F1EB';paper='#F9F6EE';line='#C7D3CA';white='#FFFFFF';blue='#28577B';gr='#7B8478';ochre='#BC7D27';purple='#754E7A'
col=HexColor
def tx(x,y,st,size=18,color=ink,f='r',anchor='start',mw=0):
 C.setFillColor(col(color));w=pdfmetrics.stringWidth(st,f,size)
 if mw and w>mw:size*=mw/w
 C.setFont(f,size);{'start':C.drawString,'middle':C.drawCentredString,'end':C.drawRightString}[anchor](x,H-y,st)
def rect(x,y,w,h,c,r=0):
 C.setFillColor(col(c));C.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def path(pts,stroke=ink,width=1,fill='',dash=0):
 q=C.beginPath()
 for j,(x,y) in enumerate(pts):
  if j:q.lineTo(x,H-y)
  else:q.moveTo(x,H-y)
 if fill:C.setFillColor(col(fill));q.close()
 C.setDash([dash,dash] if dash else []);C.setStrokeColor(col(stroke));C.setLineWidth(width)
 C.drawPath(q,stroke=1,fill=int(bool(fill)));C.setDash([])
def dot(pt,hue=ink,r=5,sw=1.4):
 x,y=pt;C.setStrokeColor(col(white));C.setFillColor(col(hue));C.setLineWidth(sw);C.circle(x,H-y,r,fill=1,stroke=1)
def f(q,n=2):return f'{q:.{n}f}'.replace('.',',').replace('-','−')
def heading(page,title,sub,desc):
 rect(0,0,W,H,paper);rect(0,0,W,115,ink)
 tx(44,40,'SEPÚLVEDA     /     SUBIDA EL SALVADOR     /     CAMINOS BAJO LA GALERÍA     /     0'+str(page),17,gold,'b')
 tx(44,92,title,44,white,'s')
 tx(W-44,86,'14 dic 2026',22,white,'b','end')
 tx(44,159,sub,25,ink,'b')
 tx(44,192,desc,19,dim,mw=1355)
def footer(items,a,b):
 rect(44,763,1353,84,pale,11)
 for j,(t,u) in enumerate(items):
  x=[63,505,961][j]
  if j:path([(x-26,777),(x-26,833)],line,1.2)
  tx(x,801,t,28,ink,'b',mw=403);tx(x,830,u,16.9,dim,mw=403)
 tx(45,875,a,19.5,ink,'b',mw=1352)
 tx(45,902,b,17,dim,mw=1352)
 path([(45,913),(1397,913)],line,1.3)
 tx(45,938,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 · IGN · CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',14.7,dim,mw=1350)
 tx(45,960,'Dirección General del Catastro, 40227, edición INSPIRE CP y BU del 21 de agosto de 2026. Producto derivado sin carácter oficial.',14.7,dim)
 tx(45,981,'Ejes © colaboradores de OpenStreetMap · ODbL 1.0 · www.openstreetmap.org/copyright. Coordenadas en m desde (437250, 4572050, 900), ETRS89 / UTM 30N.',14.7,dim,mw=1350)
 C.showPage()
def clip(x,y,w,h):
 C.saveState();cp=C.beginPath();cp.rect(x,H-y-h,w,h);C.clipPath(cp,stroke=0,fill=0)
def ley(x,y,c,text,symbol='line',size=15.4):
 if symbol=='dot':dot((x+10,y-5),c,5.4)
 else:path([(x,y-5),(x+22,y-5)],c,3.2,'',4 if symbol=='dash' else 0)
 tx(x+30,y,text,size,ink,'b')
def mapxy(left,top,x0,y1,k,w,h,grid):
 def xy(q):return left+(q[0]-x0)*k,top+(y1-q[1])*k
 def geo(a,*args):path([xy(v) for v in a],*args)
 clip(left,top,w,h)
 rect(left,top,w,h,'#FCFBF6')
 for x in range(-100,-45,grid):geo([(x,60),(x,20)],line,.8)
 for y in range(20,60,grid):geo([(-100,y),(-42,y)],line,.8)
 for i in [353,354,394,395,396,494,495]:geo(p.G[i][1][0],'#89998E',1.2,'#DFE4DD')
 return xy,geo
def graph(x0,top,w,h,xs,ys,caption,dx=1,dz=1):
 def at(x,z):return x0+(x-xs[0])/(xs[-1]-xs[0])*w,top+h-(z-ys[0])/(ys[-1]-ys[0])*h
 def plot(a,*args):path([at(*v) for v in a],*args)
 for z in ys:
  plot([[xs[0],z],[xs[-1],z]],line,.87);tx(x0-10,at(0,z)[1]+5,f(z,dz),14.7,dim,'r','end')
 for x in xs:
  plot([[x,ys[0]],[x,ys[-1]]],line,.87)
  tx(at(x,0)[0],top+h+19,f(x,dx),14,dim,'r','middle')
 tx(x0+w/2,top+h+42,caption,15.2,dim,'r','middle',mw=w+49)
 clip(x0,top,w,h)
 return at,plot
def legend_map(x,y,k,distance):
 rect(x-12,y-32,distance*k+24,44,white,5)
 for j in range(distance):rect(x+j*k,y-2,k,3,ink if j%2==0 else '#A8BCAE')
 tx(x,y-8,'0',13.5,ink,'b');tx(x+distance*k,y-8,str(distance)+' m',13.5,ink,'b','end')
def north(x,y):
 rect(x-16,y-36,32,55,white,6);path([(x,y),(x,y-25)],ink,2)
 path([(x-5,y-16),(x,y-27),(x+5,y-16)],ink,1.5)
 tx(x,y+13,'N',13,ink,'b','middle')
def label(pt,msg,c=ink,dx=0,dy=0):
 x,y=pt;w=pdfmetrics.stringWidth(msg,'b',14.3)
 rect(x+dx-w/2-5,y+dy-15,w+10,20,white,4)
 tx(x+dx,y+dy,msg,14.3,c,'b','middle')
def draw_pretil(geo):
 s=[p.toe,0,p.end,p.end,0,p.toe];geo(p.pos(s,[p.centre-p.half]*3+[p.centre+p.half]*3),ochre,1.3,'#EBC78C')
def route(i):return next(r[2] for r in m.ways if int(r[-1])==i)
heading(1,'Dos niveles al pie de El Salvador','El pretil separa el paso junto a la galería de la calle que baja a su lado','En 71 pulsos del láser se registran el remate y un punto más bajo. La diferencia vertical mediana entre esos impactos es 1,41 m.')
rect(44,211,1353,286,white,12)
xy,geo=mapxy(60,225,-98,45.46,24.,1062,255,5)
for i,j in patch['celdas']:
 x,y=xy((j*.5-152.5,152.5-i*.5));rect(x,y,12.1,12.1,'#CBE4D9')
geo(p.G[396][1][0],'#89998E',1.2,'#DFE4DD')
for i in [222653974,292662915]:geo(route(i),jade,2.7,'',4)
geo(m.road,purple,2.5,'',4)
draw_pretil(geo)
ww=np.array(raw['datos'])
for name,clr in [('coronacion',ochre),('alto',jade),('bajo',blue)]:
 z=ww[reg['perfiles'][name]['indices']+ctl['retorno'][name]['indices']]
 for v in p.xy(z[:,0],z[:,1]):dot(xy(v),clr,2.05,.42)
geo(p.xy(19.5,[-1.88,2.2]),orange,2.8)
label(xy((-89.3,44.1)),'PÓRTICO')
label(xy((-75.0,36.03)),'CALLE BAJA',blue)
label(xy((-66.3,41.1)),'PASO ALTO',jade)
label(xy((-56.35,40.5)),'SUBIDA',jade)
label(xy((-79.6,42.91)),'Corte a 19,5 m',orange)
label(xy((-91.0,37.52)),'Giro de la hoja 2',purple)
for s,msg,dx,dy in [(0,'P',4,-18),(p.L,'Q',-7,-15)]:
 q=xy(p.xy(s,0));dot(q,ink,4.6);label(q,msg,ink,dx,dy)
north(1087,267);legend_map(79,463,24.,5);C.restoreState()
tx(1144,245,'Vista en planta',18.5,ink,'b')
for i,(c,t,s) in enumerate([(ochre,'Remate del pretil','dot'),(jade,'Paso alto','dot'),(blue,'Calle baja','dot'),(jade,'Ejes peatonales','dash'),(purple,'Escalera lateral','dash'),(orange,'Corte transversal','line'),('#95C0AC','Recorte del terreno','line')]):ley(1144,280+31*i,c,t,s,15.0)
rect(44,511,661,236,white,12);rect(719,511,678,236,white,12)
tx(63,541,'De P a Q · cota en m',18.5,ink,'b')
ley(348,541,ochre,'Pretil');ley(446,541,jade,'Paso alto');ley(574,541,blue,'Calle baja')
at,plot=graph(105,565,570,123,[0,4,8,12,16,20,24,28,32],[1006,1007,1008,1009,1010,1011],'Distancia desde P hacia el oeste · m',0,0)
for k,c in [('coronacion',ochre),('alto',jade),('bajo',blue)]:
 t=np.linspace(0,p.end,320);z=p.fn(reg,k,t)
 plot(np.c_[t,z+900],c,2.5)
 a=ww[reg['perfiles'][k]['indices']]
 for s,_,z in a[:,:3]:dot(at(s,z+900),c,2.05,.4)
plot([(19.5,1006),(19.5,1011)],orange,1.8,'',4);C.restoreState()
tx(738,541,'Corte a 19,5 m · altura en metros',18.5,ink,'b')
ley(1101,541,orange,'Anterior');ley(1239,541,jade,'Actual')
at,plot=graph(807,565,553,123,[-1.5,-1,-.5,0,.5,1,1.5],[1007.5,1008,1008.5,1009,1009.5],'Hacia la galería     ←       distancia a la linde en m       →     hacia la calle')
e=np.linspace(-1.5,1.5,601);pts=p.xy(19.5,e)
cap=p.fn(reg,'coronacion',19.5)+900
plot([(-.316,1007.65),(-.316,cap),(.164,cap),(.164,1007.65)],ochre,1.5,'#F1D9AC')
plot(np.c_[e,p.antigua(pts)+900],orange,2.6)
plot(np.c_[e,p.nueva(pts,patch)+900],jade,3.1)
for k,c in [('coronacion',ochre),('alto',jade),('bajo',blue)]:
 a=ww[reg['perfiles'][k]['indices']]
 for s,ee,z in a[:,:3]:
  if abs(s-19.5)<.5:dot(at(ee,z+900),c,4.8)
C.restoreState()
footer([('32,23 m + 2,49 m','Recta y giro del pretil en planta.'),('91,56 → 2,19 cm','Error cuadrático medio en el pórtico.'),('0 de 692','Intentos que atraviesan la huella.')],'En el pórtico se comparan las dos mallas con los mismos 27 impactos altos. La corrección está activa en el prototipo.','En el corte se muestran los ecos a menos de 50 cm de la sección. El ancho de 48 cm, las juntas y las dimensiones de los extremos siguen en estudio.')
heading(2,'El giro que queda por medir','Las dos cámaras se detienen en el mismo sitio al bajar por la escalera lateral','El eje 292739246 de OpenStreetMap gira cerca de la iglesia. El vuelo de 2025 distingue el nivel bajo y deja sin resolver el paso hasta el giro.')
rect(44,211,667,536,white,12);rect(725,211,672,536,white,12)
tx(64,244,'Vista en planta · la trama azul cubre apoyos del nivel bajo',17.2,ink,'b')
xy,geo=mapxy(61,260,-97.75,43.82,27.7,632,410,2)
draw_pretil(geo);geo(route(222653974),jade,2.15,'',4)
verts=np.array(tz['vertices'])
for f0 in tz['caras']:geo(verts[f0,:2],'#80AAC3',.68,'#D6E4ED')
qraw=np.array(obs['datos'])
for k,c in [('calle_baja',blue),('camino_superior',jade),('banda_superior',ochre),('banda_intermedia',orange)]:
 for q0 in qraw[lt['bandas'][k]['indices']]:dot(xy(q0),c,2.55,.55)
geo(m.road,purple,2.7,'',4)
det=lt['perfil_incidencia'][6][1:3];loc=xy(det);dot(loc,orange,6.6)
path([loc,(loc[0]-49,loc[1]+46),(loc[0]-170,loc[1]+46)],orange,1.75)
label((loc[0]-111,loc[1]+41),'Detención',orange)
tri=next(v for v in lt['pulsos_entre_niveles'] if v['numero']==3);g=np.array(tri['xy_z_local'])
geo(g,ink,2);c0=xy(g[0]);path([c0,(c0[0]+37,c0[1]-64),(c0[0]+177,c0[1]-64)],ink,1.55)
label((c0[0]+110,c0[1]-68),'Pulso triple')
for pt,tag,dx,dy in [(m.A,'K',-5,24),(m.B,'L',-5,-16),(m.C,'M',0,24),(m.C+7.25*m.CD,'R',-20,7)]:
 c=xy(pt);dot(c,purple,5.1);label(c,tag,purple,dx,dy)
label(xy((-93.8,34.87)),'0354')
label(xy((-79.0,31.62)),'0494')
label(xy((-80.9,41.81)),'GALERÍA')
north(665,302);legend_map(81,652,27.7,4);C.restoreState()
for j,(c,title,symbol) in enumerate([(purple,'Eje OSM','dash'),(blue,'Suelo bajo','dot'),(jade,'Suelo alto','dot'),(ochre,'Banda alta','dot'),(orange,'Banda intermedia','dot')]):
 ley([60,167,289,412,533][j],709,c,title,symbol,13.2)
tx(62,733,'K, L, M y R son referencias de mapa para el reconocimiento a pie.',14.3,dim)
tx(746,244,'Descenso en el prototipo · cota en m',18.2,ink,'b')
at,plot=graph(809,270,553,120,[10.30,10.40,10.50,10.60,10.70,10.80],[1007.4,1007.7,1008,1008.3,1008.6],'Distancia en planta desde K · m',2,1)
a=np.array(lt['perfil_incidencia']);q0=a[6,0];q1=a[11,0]
plot([(q0,1007.4),(q0,1008.6)],orange,1.7,'',4)
plot([(q1,1007.4),(q1,1008.6)],gr,1.3,'',4)
plot(np.c_[a[:,0],a[:,5]+900],purple,2.8);plot(np.c_[a[6:12,0],a[6:12,5]+900],orange,3.4)
for j in [6,11]:dot(at(a[j,0],a[j,5]+900),orange,5.7)
label(at(10.667,1008.33),'−61,22 cm en 15 cm',orange);C.restoreState()
tx(746,467,'Un mismo pulso devuelve tres alturas · cota en m',18.2,ink,'b')
at,plot=graph(809,494,553,158,[0,.2,.4,.6,.8],[1005.5,1006.5,1007.5,1008.5,1009.5],'Distancia horizontal al primer impacto del pulso · m')
u=np.linalg.norm(g[:,:2]-g[0,:2],axis=1)
plot(np.c_[u,g[:,2]+900],dim,1.9,'',5)
for (x,z,c,dx,dy) in zip(u,g[:,2]+900,[ochre,orange,blue],[16,18,-16],[-11,-10,-27]):
 a,b=at(x,z);dot((a,b),c,6.1);tx(a+dx,b+dy+4,f(z,3)+' m',15.8,c,'b','start' if dx>0 else 'end')
C.restoreState()
tx(747,729,'Los tres impactos proceden de una trayectoria oblicua del láser.',15.5,dim)
footer([('164 apoyos','Ecos de suelo en 23,63 m² del nivel bajo.'),('1,20 m','Entre la malla de estudio y la detención.'),('32 de 32','Marchas completas dentro del nivel bajo.')],'Las tres alturas no identifican peldaños. La malla de estudio queda fuera del juego.','La zona que falta requiere vistas de ambas orillas, el primer y último canto, una escala y dos recuentos en sentidos opuestos.')
C.save()
for i,nm in enumerate(['Pretil_control','Escalera_lateral'],1):
 subprocess.run(['pdftoppm','-png','-f',str(i),'-l',str(i),'-singlefile','-r','72',str(R/'Control_Pretil.pdf'),str(R/'Capturas'/nm)],check=True)
