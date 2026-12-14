"""Dos páginas sobre las dos piezas de suelo activas. Ejecutar python lamina_subida.py nube.npz."""
import subprocess,sys,datetime,os
os.environ["SOURCE_DATE_EPOCH"]=str(int(datetime.datetime(2026,12,14,tzinfo=datetime.timezone.utc).timestamp()))
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import numpy as np
from pathlib import Path
import pie0530 as p
import medir_desembarco as m
R=p.R
patch=p.read(R/'Pie0530B.json');control=p.read(R/'control_0530b.json');diag=p.read(R/'contraste_0530b.json');pr=p.read(R/'prueba_0530b.json')
assert p.sha(R/'Pie0530B.json')==diag['sha256_malla']==control['sha256_malla']==pr['sha']['./Pie0530B.json']
dm=p.read(R/'Desembarco.json');dc=p.read(R/'control_desembarco.json');med=p.read(R/'medicion_desembarco.json');dt=p.read(R/'prueba_desembarco.json')
assert p.sha(R/'Desembarco.json')==dc['malla_sha256']==dt['sha_malla']
assert p.sha(sys.argv[1])==dc['nube_sha256']==control['sha256_recorte']
assert dt['control']['integrado'] and dt['control']['mismos_resultados'] and pr['integrado']['mismos_resultados']
W=1440;H=1000
for tag,file in [('r','DejaVuSans'),('b','DejaVuSans-Bold'),('s','DejaVuSerif')]:pdfmetrics.registerFont(TTFont(tag,'/usr/share/fonts/truetype/dejavu/'+file+'.ttf'))
C=canvas.Canvas(str(R/'Control_Subida.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
C.setTitle('Subida El Salvador · la esquina de 0530 y la llegada a la iglesia');C.setAuthor('SEPÚLVEDA — El peso del agua')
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
def heading(page,title,sub,desc):
 rect(0,0,W,H,paper);rect(0,0,W,121,ink)
 tx(44,40,'SEPÚLVEDA     /     SUBIDA EL SALVADOR     /     TERRENO DEL PROTOTIPO     /     0'+str(page),17,gold,'b')
 tx(44,95,title,44,white,'s')
 tx(W-44,89,'14 dic 2026',22,white,'b','end')
 tx(44,169,sub,25,ink,'b')
 tx(44,202,desc,19.5,dim,mw=1355)
 rect(44,224,550,483,white,13);rect(612,224,785,483,white,13)
def footer(items,a,b):
 rect(44,728,1353,106,pale,11)
 for j,(t,u,v) in enumerate(items):
  x=[63,505,961][j]
  if j:path([(x-26,743),(x-26,821)],line,1.2)
  tx(x,770,t,30,ink,'b');tx(x,796,u,17,dim,mw=403);tx(x,819,v,17,dim,mw=403)
 tx(45,867,a,20,ink,'b',mw=1352)
 tx(45,898,b,18,dim,mw=1352)
 path([(45,913),(1397,913)],line,1.3)
 tx(45,938,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 · IGN · CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.',14.7,dim,mw=1350)
 tx(45,960,'Dirección General del Catastro, 40227, edición INSPIRE CP y BU del 21 de agosto de 2026. Producto derivado sin carácter oficial.',14.7,dim)
 tx(45,981,'Ejes © colaboradores de OpenStreetMap · ODbL 1.0 · www.openstreetmap.org/copyright. Coordenadas en m desde (437250, 4572050, 900), ETRS89 / UTM 30N.',14.7,dim,mw=1350)
 C.showPage()
def clip(x,y,w,h):
 C.saveState();cp=C.beginPath();cp.rect(x,H-y-h,w,h);C.clipPath(cp,stroke=0,fill=0)
def tag(x,y,c,a,b,dash=0,point=False):
 if point:dot((x+9,y-4),c,6.0)
 else:path([(x,y-4),(x+18,y-4)],c,3,'',dash)
 tx(x+24,y,a,14.4,ink,'b',mw=105);tx(x+24,y+18,b,14.3,dim,mw=105)
def plan(bounds,mesh,scale,origin,xt,yt,title,xy_origin):
 xmin,ymin,xmax,ymax=bounds;X,Y=origin;k=scale;w=(xmax-xmin)*k;h=(ymax-ymin)*k
 def xy(q):return X+(q[0]-xmin)*k,Y+(ymax-q[1])*k
 def geo(vals,*args):path([xy(v) for v in vals],*args)
 tx(63,256,title,20,ink,'b')
 tx(574,256,'Norte arriba',16,dim,'r','end')
 clip(X,Y,w,h)
 rect(X,Y,w,h,'#F1F1E2')
 for i,j in mesh['celdas']:
  x,y=xy((j*.5-152.5,152.5-i*.5));rect(x,y,k*.5+.2,k*.5+.2,'#D6E8DF')
 for x in xt:geo([(x,ymin),(x,ymax)],'#BBC7BD',.7)
 for y in yt:geo([(xmin,y),(xmax,y)],'#BBC7BD',.7)
 C.restoreState()
 for x in xt:tx(xy((x,0))[0],Y+h+20,f(x,1),13.3,dim,'r','middle')
 for y in yt:tx(X-8,xy((0,y))[1]+4,f(y,1),13.3,dim,'r','end')
 tx(X+w/2,691,xy_origin,15,dim,'r','middle')
 clip(X,Y,w,h)
 return xy,geo
def graph(y0,hh,ys,xs,sub,series,vertical=(),dots=(),nd=1):
 x0=710;ww=652
 def coord(x,y):return x0+(x-xs[0])/(xs[-1]-xs[0])*ww,y0+hh-(y-ys[0])/(ys[-1]-ys[0])*hh
 for y in ys:
  path([coord(xs[0],y),coord(xs[-1],y)],line,.8)
  tx(x0-10,coord(0,y)[1]+5,f(y,nd),14.7,dim,'r','end')
 for x in xs:
  X1=coord(x,ys[0])[0]
  path([(X1,y0),(X1,y0+hh)],line,.8)
  tx(X1,y0+hh+20,f(x,2),14,dim,'r','middle')
 clip(x0,y0,ww,hh)
 for x,c in vertical:path([coord(x,ys[0]),coord(x,ys[-1])],c,1.45,'',4)
 for xx,zz,c in series:path([coord(x,z) for x,z in zip(xx,zz)],c,3)
 for x,z,c in dots:dot(coord(x,z),c,5.1)
 C.restoreState()
 tx(1038,y0+hh+43,sub,15.2,dim,'r','middle',mw=710)
def graph_title(text,labels):
 tx(635,257,text,20,ink,'b',mw=410)
 for c,x,t in labels:path([(x,251),(x+34,251)],c,3.1);tx(x+43,257,t,16.3,c,'b')
heading(1,'La esquina de los dos balcones','La calle y el recinto contiguo tienen cotas diferentes','El primer tramo de la linde mide 7,14 m. La superficie de juego conserva los 55 retornos de suelo dentro del recorte de 26 m².')
xy,geo=plan((-11,18.5,-1,29.5),patch,32.8,(108,284),[-11,-9,-7,-5,-3,-1],[19,21,23,25,27,29],'Recorte junto a 0530','X e Y locales en metros')
geo(p.G[530][1][0],gr,1,'#C9CFCA')
verts=np.array(patch['vertices'])[:,:2]
high=verts[control['vertices_lado_alto']];low=verts[control['vertices_lado_bajo']]
geo([*high,*low[::-1]],'#DE9F41',1.8,'#F3CC8F')
geo([p.O,p.F,(-10.5275,30.931)],ink,1.8,'',4)
geo([p.xy(.45,.35),p.xy(7.13,.35)],jade,2.4)
geo([p.xy(3.1,-.9),p.xy(3.1,.9)],blue,2.5)
for q in control['apoyos']:dot(xy(q),jade if q[2]>93 else blue,4.0)
tx(*xy((-3.9,19.48)),'0530',15,ink,'b')
tx(*xy((-10.62,21.7)),'CALLE',14,jade,'b')
tx(*xy((-5.62,26.6)),'RECINTO',14,blue,'b')
dot(xy(p.F),orange,5.8);a,b=xy(p.F);tx(a-13,b-7,'Giro',14,orange,'b','end')
C.restoreState()
for j,args in enumerate([(jade,'Calle','21 retornos',0,True),(blue,'Recinto','34 retornos',0,True),('#DE9F41','Unión','estimada'),(ink,'Linde','Catastro',5),(jade,'Paralela','a 35 cm'),(blue,'Corte','a 3,10 m')]):tag(451,312+j*59,*args)
graph_title('Altura sobre el nivel del mar · m',[(orange,1080,'Anterior'),(jade,1226,'Actual')])
tx(637,291,'Paralela a 35 cm de la linde por el lado de la calle',17,ink,'b')
q=np.linspace(.45,7.13,401);v=p.O+q[:,None]*p.T+.35*p.N
graph(308,104,[992,993,994,995,996],[.45,1.5,3.1,4.5,6,7.13],'Distancia desde el inicio de la linde hasta el giro · m',[(q,p.antigua(v)+900,orange),(q,p.nueva(v,patch)+900,jade)],[(3.1,blue)],nd=0)
tx(637,489,'Corte a 3,10 m del inicio de la linde',17,ink,'b')
q=np.linspace(-.9,.9,401);v=p.O+3.1*p.T+q[:,None]*p.N
graph(503,138,[991,992,993,994,995],[-.9,-.6,-.3,0,.3,.6,.9],'Recinto bajo     ←      distancia a la linde en metros      →     calle',[(q,p.antigua(v)+900,orange),(q,p.nueva(v,patch)+900,jade)],[(0,ink)],nd=0)
a,b=[pr[t]['controlCP'][4]['bloqueos']['carrera'] for t in ['regular','ampliacion']]
footer([(str(a)+' → '+str(b),'Frenadas al correr en las 20 pruebas','paralelas hasta el giro.'),(f(diag['sensibilidad']['total']['p95']*100,2)+' cm','Error del percentil 95 al retirar y','reconstruir un eco cada vez.'),('260 000','Consultas de altura en el motor sin','diferencias con el ensayo.')],'El control termina en el giro. En la linde siguiente escasean las observaciones de calle.','El enlace entre alturas es provisional. Falta medir la posición, la anchura y el material del cierre desde el espacio público.')
heading(2,'La llegada a El Salvador','La pendiente cambia hacia los 91,12 m del recorrido en planta','En los últimos metros de la calle, 68 retornos de suelo permiten ajustar la transición. La guía mantiene el mismo punto final.')
xy,geo=plan((-61,36,-54.5,42),dm,51,(109,302),[-61,-60,-59,-58,-57,-56,-55],[36,37,38,39,40,41,42],'Recorte de 17,75 m²','X e Y locales en metros')
allground=m.nube(sys.argv[1]);obs=allground[m.muestra(allground)];S,E=m.se(obs[:,:2]).T
geo([m.P,m.Q],ink,2,'',4)
geo([m.xy(87,0),m.B],orange,2.7)
cross=med['ajustes']['48']['corte_s_en_funcion_e']
geo([m.xy(cross[0]+e*cross[1],e) for e in (-1.35,1.35)],blue,2.7)
for q in obs:dot(xy(q[:2]),jade,4.1)
dot(xy(m.B),orange,6.2)
a,b=xy(m.B);tx(a-5,b-15,'Fin',14,orange,'b','end')
a,b=xy(m.xy(88.5,0));tx(a+10,b+42,'88,50 m',14,orange,'b')
C.restoreState()
for j,args in enumerate([(jade,'Suelo','68 retornos',0,True),(orange,'Eje','OSM'),(blue,'Cambio de','pendiente'),(ink,'Linde','Catastro',5),('#9FBDAC','Recorte','71 celdas')]):tag(455,340+j*60,*args)
graph_title('Altura sobre el nivel del mar · m',[(jade,1070,'Actual'),(blue,1218,'Cambio')])
tx(637,291,'Perfil por el centro de la calle',17,ink,'b')
q=np.linspace(88.5,m.L,501);v=m.B+(q[:,None]-m.L)*m.U;z=p.nueva(v,dm)
graph(308,104,[1005.5,1006,1006.5,1007,1007.5,1008],[88.5,89.25,90,90.75,91.5,92.25,92.83],'Distancia en planta desde el Teatro · m',[(q,z+900,jade)],[(cross[0],blue)])
tx(637,489,'Corrección de altura en el mismo perfil · cm',17,ink,'b')
graph(503,138,[-1,0,1,2,3,4],[88.5,89.25,90,90.75,91.5,92.25,92.83],'Distancia en planta desde el Teatro · m',[(q,(z-p.antigua(v))*100,jade)],[(cross[0],blue)],nd=0)
footer([('3,63 → 2,56 cm','Error cuadrático medio al retirar','bandas de 50 cm a lo largo del eje.'),('48 recorridos','Completados en ambos sentidos,','sin inversiones de cota ni contactos.'),('177 500','Consultas de altura en el motor sin','diferencias con el ensayo.')],'El ajuste conserva el ascenso. Falta comprobar en la calle la posición de cada tabica.','Los ensayos usan una sola campaña de vuelo. El mayor desplazamiento de cámara entre pasos creció 1,66 mm en este tramo.')
C.save()
for i,nm in enumerate(['Pie0530B','Desembarco'],1):
 subprocess.run(['pdftoppm','-png','-f',str(i),'-l',str(i),'-singlefile','-r','72',str(R/'Control_Subida.pdf'),str(R/'Capturas'/nm)],check=True)
