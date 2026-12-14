"""Lámina de control del doble nivel. Requiere ReportLab y pdftoppm además de pie0530.py."""
import os,subprocess,datetime
os.environ['SOURCE_DATE_EPOCH']=str(int(datetime.datetime(2026,12,14,tzinfo=datetime.timezone.utc).timestamp()))
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import numpy as np
from pathlib import Path
import pie0530 as p
R=p.R;patch=p.read(R/'Pie0530.json');control=p.read(R/'control_0530.json');diag=p.read(R/'contraste_0530.json');pr=p.read(R/'prueba_0530.json')
assert p.sha(R/'Pie0530.json')==diag['ensayo']['sha256_malla']==control['sha256_malla']==pr['sha']['./Pie0530.json']
W=1440;H=1000
for tag,file in [('r','DejaVuSans'),('b','DejaVuSans-Bold'),('s','DejaVuSerif')]:pdfmetrics.registerFont(TTFont(tag,'/usr/share/fonts/truetype/dejavu/'+file+'.ttf'))
C=canvas.Canvas(str(R/'Pie0530.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
C.setTitle('Subida El Salvador · dos niveles junto a la esquina de 0530');C.setAuthor('SEPÚLVEDA — El peso del agua')
ink='#193936';dim='#435B59';jade='#12695D';orange='#AD4A28';gold='#F4C77D';pale='#E9F1EB';paper='#F9F6EE';line='#C7D3CA';white='#FFFFFF';blue='#28577B';gr='#7B8478'
def col(c):return HexColor(c)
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
def dot(pt,hue=ink,r=5):
 x,y=pt;C.setStrokeColor(col(white));C.setFillColor(col(hue));C.setLineWidth(1.75);C.circle(x,H-y,r,fill=1,stroke=1)
def f(q,n=2):return f'{q:.{n}f}'.replace('.',',').replace('-','−')
rect(0,0,W,H,paper);rect(0,0,W,121,ink)
tx(45,40,'SEPÚLVEDA     /     SUBIDA EL SALVADOR     /     CONTACTO DE LA PARTE 0530',17,gold,'b')
tx(44,95,'La esquina entre dos niveles',45,white,'s')
tx(W-44,89,'Geometría de ensayo · 14 dic 2026',22,white,'b','end')
tx(44,168,'El suelo de la calle y el del recinto contiguo',25,ink,'b')
tx(44,201,'La malla de medio metro unía dos alturas separadas por más de 2 m. El ensayo conserva el desnivel y ajusta el borde.',20,dim,mw=1355)
rect(44,224,550,483,white,13);rect(612,224,785,483,white,13)
X=101;Y=282;k=146;side=2.5*k
def xy(Q):return X+(Q[0]+5.5)*k,Y+(21.5-Q[1])*k
def mapline(vals,*args):path([xy(v) for v in vals],*args)
tx(63,256,'Recorte de 2,50 × 2,50 m',20,ink,'b')
tx(574,256,'Norte arriba',16,dim,'r','end')
C.saveState();cp=C.beginPath();cp.rect(X,H-Y-side,side,side);C.clipPath(cp,stroke=0,fill=0)
rect(X,Y,side,side,'#F1F1E2')
mapline([p.O,p.F,p.F-5*p.N,p.O-5*p.N],blue,1,'#DFEAF0')
mapline(p.G[530][1][0],gr,1,'#D4DFD4')
vertices=np.array(patch['vertices'])[:,:2]
high=vertices[control['vertices_lado_alto']];low=vertices[control['vertices_lado_bajo']]
mapline([[-3.5,19],*high,[-5,21.5],*low[::-1]],'#F1C27B',1,'#F3CC8F')
for j in range(6):
 x=-5.50+j*.50;y=19+j*.50
 mapline([[x,19],[x,21.5]],'#BBC7BD',.7)
 mapline([[-5.5,y],[-3,y]],'#BBC7BD',.7)
mapline([p.A,p.B,p.C,p.D],ink,2.1)
mapline([p.O,p.F],ink,2.1,'',5)
mapline([p.xy(.59,-1.),p.xy(.59,.9)],blue,1.5,'',4)
mapline([p.A+3.3*p.U+.2751*p.V,p.A+5.25*p.U+.2751*p.V],jade,3.8)
tx(*xy([-5.34,19.5]),'CALLE',16,jade,'b')
tx(*xy([-3.53,19.46]),'0530',17,ink,'b')
for q in control['apoyos']:dot(xy(q),jade if q[2]>93 else blue,6.6)
C.restoreState()
for j in [0,2,4,5]:
 tx(X+.50*k*j,Y+side+21,f(-5.5+.5*j,1),14,dim,'r','middle')
 tx(X-9,Y+side-.50*k*j+5,f(19+.5*j,1),14,dim,'r','end')
tx(X+side/2,691,'X e Y locales en metros',15,dim,'r','middle')
for j,(c,a,b) in enumerate([(jade,'Calle','alta'),(blue,'Recinto','bajo'),('#DE9F41','Unión','estimada')]):
 y=311+j*77;dot((492,y),c,6.7);tx(507,y+4,a,15.2,c if j<2 else ink,'b',mw=80);tx(507,y+23,b,15,dim)
for j,(col0,a,b,dash) in enumerate([(ink,'Linde','Catastro',5),(jade,'Prueba','paralela',0),(blue,'Corte','entre lados',4)]):
 y=533+j*55;path([(485,y-1),(503,y-1)],col0,2.3,'',dash);tx(508,y+4,a,14.4,ink,'b');tx(508,y+22,b,14.2,dim,mw=78)
tx(635,257,'Altura sobre el nivel del mar · m',20,ink,'b')
for c,x,t in [(orange,1081,'Anterior'),(jade,1228,'Ensayo')]:
 path([(x,251),(x+34,251)],c,3.1);tx(x+43,257,t,16.3,c,'b')
def plot(y0,hh,xx,pp,ys,xs,sub,extra=False):
 x0=710;ww=652
 def coord(x,y):return x0+(x-xs[0])/(xs[-1]-xs[0])*ww,y0+hh-(y-ys[0])/(ys[-1]-ys[0])*hh
 for y in ys:
  path([coord(xs[0],y),coord(xs[-1],y)],line,.8)
  tx(x0-10,coord(0,y)[1]+5,f(y,1),15,dim,'r','end')
 for x in xs:
  X1=coord(x,ys[0])[0]
  path([(X1,y0),(X1,y0+hh)],line,.8)
  tx(X1,y0+hh+20,f(x,2 if not extra else 1),14,dim,'r','middle')
 if extra:
  x1=coord(0,ys[0])[0];path([(x1,y0),(x1,y0+hh)],ink,1.5,'',4)
 C.saveState();cp=C.beginPath();cp.rect(x0,H-y0-hh,ww,hh);C.clipPath(cp,stroke=0,fill=0)
 for h,c in [(p.antigua(pp),orange),(p.nueva(pp,patch),jade)]:
  path([coord(x,z+900) for x,z in zip(xx,h)],c,3)
 if extra:
  for q in control['apoyos']:
   a,b=p.se(np.array(q[:2]))
   if abs(a-.59)<=.14:dot(coord(b,q[2]+900),ink,5.4)
 C.restoreState()
 tx(1038,y0+hh+43,sub,15.2,dim,'r','middle',mw=710)
tx(637,291,'A 27,51 cm del frente de la casa',17,ink,'b')
ss=np.linspace(3.,5.25,401)
plot(308,104,ss,p.A+ss[:,None]*p.U+.2751*p.V,[993.4,993.6,993.8,994.0],[3,3.45,3.90,4.35,4.80,5.25],'Distancia desde el primer vértice del frente · m')
tx(637,489,'Corte a 59 cm del inicio de la linde',17,ink,'b')
tx(1371,489,'Puntos a ±14 cm del corte',15,dim,'r','end')
ee=np.linspace(-1,.9,401)
plot(503,138,ee,p.O+.59*p.T+ee[:,None]*p.N,[991,992,993,994,995],[-1,-.5,0,.5,.9],'Recinto bajo     ←      distancia a la linde en metros      →     calle',True)
rect(44,728,1353,106,pale,11)
d=diag['ensayo']['retirar_un_eco_cada_vez']['total']
for j,(x,t,a,b) in enumerate([(63,'7 → 0','Frenadas al correr en las 14 pruebas','paralelas al muro.'),(486,'15 ecos','Usados como vértices. Se mantienen','los 20 tramos del perímetro.'),(919,f(d['p95']*100,2)+' cm','Error del percentil 95 al retirar y','reconstruir un eco cada vez.')]):
 if j:path([(x-26,743),(x-26,821)],line,1.2)
 tx(x,770,t,30,ink,'b');tx(x,796,a,17,dim);tx(x,819,b,17,dim)
tx(45,869,'Los puntos respaldan dos niveles. La anchura del enlace entre ambos sigue pendiente de medición.',20,ink,'b',mw=1352)
tx(45,900,'Las pruebas usan una sola campaña y un motor de marcha. Falta comprobar en la calle la posición, el material y la forma del cierre.',18,dim,mw=1352)
path([(45,921),(1397,921)],line,1.3)
tx(45,948,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 · CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',15,dim,mw=1350)
tx(45,974,'Dirección General del Catastro, 40227, edición INSPIRE CP y BU del 21 de agosto de 2026. Producto derivado sin carácter oficial.',15,dim)
C.showPage();C.save()
subprocess.run(['pdftoppm','-png','-singlefile','-r','72',str(R/'Pie0530.pdf'),str(R/'Capturas/Pie0530')],check=True)
