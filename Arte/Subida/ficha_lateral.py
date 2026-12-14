"""Lámina A4 para tomar notas en el lugar. /usr/bin/python3 ficha_lateral.py."""
from pathlib import Path
from math import hypot,atan2,cos,sin
from pyproj import Transformer,Geod
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import json,os,datetime
os.environ['SOURCE_DATE_EPOCH']=str(int(datetime.datetime(2026,12,14,tzinfo=datetime.timezone.utc).timestamp()))
p=Path(__file__).resolve().parent
b=p.parents[1]/'BaseOriginal/Base_Sepulveda'
def load(q):return json.loads(q.read_text('utf8'))
v=load(b/'Calles_OSM.json');h=load(b/'Volumenes_Catastro.json')
ext={int(via[-1]):via[2] for via in v};eje=ext[292739246]
assert eje==load(p/'medicion_lateral.json')['xy_juego']
K,L,M,D=eje
R=[x+7.25*(y-x)/hypot(D[0]-M[0],D[1]-M[1]) for x,y in zip(M,D)]
w=Transformer.from_crs(25830,4326,always_xy=True).transform
geo=Geod(ellps='GRS80')
def lonlat(q):return w(q[0]+437250,q[1]+4572050)
def ref(name,xy,target,detalle):
 lon,lat=lonlat(xy);az=(geo.inv(lon,lat,*lonlat(target))[0]+360)%360
 return dict(punto=name,x_local_m=round(xy[0],4),y_local_m=round(xy[1],4),lat=round(lat,7),lon=round(lon,7),rumbo_verdadero_deg=round(az,2),observacion=detalle)
pts=[ref('K',K,L,'Encuentro occidental con el eje peatonal 222653974.'),ref('L',L,M,'Cambio de dirección al sur del extremo occidental del pretil.'),ref('M',M,L,'Giro del eje de mapa hacia el suroeste. El paso completo está por comprobar.'),ref('R',R,M,'Corte de control a 7,25 m del giro M, hacia el sur.')]
credit=['Huellas derivadas de la Dirección General del Catastro, 40227. Producto derivado sin carácter oficial.',
        'Ejes © colaboradores de OpenStreetMap · ODbL 1.0 · www.openstreetmap.org/copyright.']
diag=dict(titulo='El Salvador · giro de la calle inferior',via_osm=292739246,epsg_local=25830,origen_local=[437250,4572050],epsg_geografico=4326,referencias=pts,aviso='Controles de mapa. Comprobar la continuidad de cada tramo desde el espacio público. El GPS del teléfono solo sirve de orientación.',credito=credit)
(p/'Lateral_referencias.json').write_text(json.dumps(diag,ensure_ascii=False,indent=2)+'\n','utf8')
W,H=A4;mm=W/210
for symbol,file in [('r','DejaVuSans'),('b','DejaVuSans-Bold'),('s','DejaVuSerif')]:
 pdfmetrics.registerFont(TTFont(symbol,'/usr/share/fonts/truetype/dejavu/'+file+'.ttf'))
C=canvas.Canvas(str(p/'Lateral_campo.pdf'),pagesize=A4,invariant=1,pageCompression=1)
C.setTitle('SEPÚLVEDA · El Salvador · giro de la calle inferior')
C.setAuthor('SEPÚLVEDA — El peso del agua')
ink='#193936';dim='#425955';jade='#12695D';orange='#AB4726';gold='#F4C77D';pale='#E9F1EB';paper='#F9F6EE';line='#C7D3CA';white='#FFFFFF';purple='#754E7A'
col=HexColor
def rect(x,y,w,h,fill=white,stroke=None,r=0):
 C.setFillColor(col(fill));C.setLineWidth(.6)
 if stroke:C.setStrokeColor(col(stroke))
 C.roundRect(x,H-y-h,w,h,r,fill=1,stroke=int(bool(stroke)))
def tx(x,y,st,size=10,font='r',color=ink,anchor='start',maxwidth=None):
 C.setFillColor(col(color));w=pdfmetrics.stringWidth(st,font,size)
 if maxwidth and w>maxwidth:size*=maxwidth/w
 C.setFont(font,size)
 fn={'start':C.drawString,'middle':C.drawCentredString,'end':C.drawRightString}[anchor]
 fn(x,H-y,st)
def ln(a,b,color=line,w=.9,dash=0):
 C.setDash([dash,dash] if dash else []);C.setStrokeColor(col(color));C.setLineWidth(w);C.line(a[0],H-a[1],b[0],H-b[1]);C.setDash([])
def direction(a,b,color=jade,line=1.6,size=5):
 ln(a,b,color,line)
 t=atan2(a[1]-b[1],a[0]-b[0])
 for q in [t-.5,t+.5]:ln(b,(b[0]+cos(q)*size,b[1]+sin(q)*size),color,line)
def field(name,title,x,t,w,h=19,n=18):
 C.acroForm.textfield(name=name,tooltip=title,x=x,y=H-t-h,width=w,height=h,fillColor=col('#FBFCF9'),textColor=col(ink),borderColor=col('#97AEA4'),borderWidth=.6,fontName='Helvetica',fontSize=9,maxlen=n,annotationFlags='print',forceBorder=True)
rect(0,0,W,90,ink)
tx(29,23,'SEPÚLVEDA    /    EL SALVADOR    /    CALLE INFERIOR',9,'b',gold)
tx(W-30,23,'CAMPO     1 / 1',9,'b',gold,'end')
tx(28,53,'Comprobar el giro bajo el pórtico',23,'s',white)
tx(29,76,'El eje OSM 292739246 es una referencia de mapa. Falta comprobar si la escalera enlaza ambos niveles.',9.25,'r',white)
k=1000*mm/150;ox=29;oy=110;xmin=-98.1;ymax=44.4;dw=17.4*k;dh=15.0*k
def xy(q):return (ox+(q[0]-xmin)*k,oy+(ymax-q[1])*k)
def shape(u):
 a=C.beginPath()
 for j,q in enumerate(u):
  x,y=xy(q)
  if j==0:a.moveTo(x,H-y)
  else:a.lineTo(x,H-y)
 return a
rect(ox,oy,dw,dh,paper)
C.saveState();cp=C.beginPath();cp.rect(ox,H-oy-dh,dw,dh);C.clipPath(cp,stroke=0,fill=0)
for i in [353,354,394,396,494]:
 C.setStrokeColor(col('#A5B0A4'));C.setFillColor(col('#D2E5DA' if i==396 else '#E3E4D9'))
 a=shape(h[i][1][0]);a.close();C.drawPath(a,fill=1,stroke=1)
for e,clr,thick,dash in [(222653974,jade,1.3,3),(292739246,purple,2.1,4)]:
 C.setDash([dash,2]);C.setLineWidth(thick);C.setStrokeColor(col(clr));C.drawPath(shape(ext[e]),fill=0,stroke=1)
C.setDash([])
for obj,xy0 in zip(pts,[K,L,M,R]):
 x,y=xy(xy0);C.setFillColor(col(purple));C.setStrokeColor(col(white));C.setLineWidth(2)
 C.circle(x,H-y,9.3,fill=1,stroke=1)
 tx(x,y+3.45,obj['punto'],9.7,'b',white,'middle')
def label(pt,st,size=8.5,color=dim):
 x,y=xy(pt);tx(x,y,st,size,'b',color,'middle')
label([-86.6,42.85],'Galería de El Salvador',8.4,jade)
label([-94.35,35.88],'Esquina 0354')
label([-82.78,31.42],'0494')
x,y=xy([-81.8,42.2]);rect(x-9,y-20,20,42,white,None,5);direction((x+1,y+2),(x+1,y-15),ink,1.35)
tx(x+1,y+15,'N',8.5,'b',ink,'middle')
x,y=xy([-97.1,30.23]);rect(x-7,y-23,3*k+14,31,white,None,5)
for j in range(3):rect(x+j*k,y-2,k,3,ink if j!=1 else pale,ink)
tx(x,y-8,'0',7.9,'b');tx(x+3*k,y-8,'3 m',7.9,'b',ink,'end')
C.restoreState()
tx(ox,oy+dh+15,'Escala 1:150 en A4 al 100 %    ·    N de cuadrícula    ·    Eje de interés en morado',8.2,'r',dim,maxwidth=dw)
tx(370,123,'Referencias de mapa',12,'b')
tx(370,141,'WGS84 · norte verdadero',9,'r',dim)
for j,(q,tag,detail) in enumerate(zip(pts,['Cruce al oeste','Primer giro','Codo por verificar','Tramo inferior'],['Mira hacia L.','Mira hacia M.','Busca L desde abajo.','Mira hacia el codo M.'])):
 y=166+55*j
 tx(370,y,q['punto']+'   '+tag,10,'b',purple)
 tx(370,y+14,f"{q['lat']:.7f}   {q['lon']:.7f}",9.2)
 tx(370,y+28,f"{q['rumbo_verdadero_deg']:05.1f}°   ".replace('.',',')+detail,8.8,'r',dim,maxwidth=196)
tx(370,374,'Los puntos orientan. El GPS del móvil',8.7,'r',dim)
tx(370,388,'carece de precisión para fijar bordes.',8.7,'r',dim)
tx(370,402,'Los números identifican volúmenes.',8.7,'r',dim)
rect(29,424,537,112,pale,None,8)
tx(41,443,'Verifica primero si hay continuidad',11.3,'b',jade)
for j,t in enumerate([
 'Comprueba desde las vías públicas si la escalera continúa entre L y M o gira antes. Si no se distingue,',
 'anota hasta dónde llega lo visible desde cada lado. Evita invadir portales o colocarte junto al borde.',
 'Fotografía en ambos sentidos, desde parado. Incluye ambos márgenes y solapa las tomas un 70–80 %.',
 'Anota aparte los accesos privados. Cuenta solo las caras verticales en el trayecto público comprobado.',
 'Guarda los originales en el dispositivo. Evita rostros, matrículas e interiores. Escribe «?» si hay dudas.']):
 tx(41,461+14*j,t,9.15,'r',ink,maxwidth=513)
tx(29,560,'Un registro por tramo y por sentido',13.2,'b')
for name,lab,x,w,n in [('fecha','Fecha y hora',29,103,18),('entre','De / a',139,57,9),('continuo','¿Paso continuo?',203,85,13),('caras','Tabicas',295,49,6),('pausas','Mesetas',351,54,7),('serie','Serie de fotos',412,154,25)]:
 tx(x,580,lab,8.55,'b',dim);field(name,lab,x,587,w,n=n)
tx(29,625,'Cero de medida, orillas, pasamanos, cambios de firme y posición de los cierres',9.4,'b')
for j in range(2):field('observacion_'+str(j+1),'Observaciones y referencia del origen',29,632+21*j,537,19,92)
tx(29,695,'Perfil en cm · repite la hoja si hace falta. Registra huellas, tabicas y descansos en orden.',9.4,'b')
rect(29,704,537,18,ink,None,3)
for j in range(3):
 x=29
 for id,label,width,tip,n in [('tipo','N.º y tipo',97,'Número y tipo de elemento',14),('avance','Avance',65,'Distancia horizontal desde el anterior',9),('alto','Desnivel',65,'Diferencia vertical',9),('ancho','Ancho libre',74,'Ancho libre al borde',10),('foto','Foto',86,'Archivo de foto del perfil',14),('obs','Material y estado',150,'Material, deterioro y observaciones',24)]:
  if j==0:tx(x+width/2,716.5,label,8.3,'b',white,'middle',width-5)
  field('perfil_'+str(j+1)+'_'+id,tip+' · fila '+str(j+1),x+.6,723+j*17.6,width-1.2,16.3,n)
  x+=width
tx(29,791,'Guarda una copia, vuelve a abrirla y comprueba los datos. Si el lector no admite campos, imprime la hoja.',9,'r',dim)
ln((29,797),(W-29,797))
for j,t in enumerate(credit):tx(29,811+j*12,t,7.8,'r',dim,maxwidth=475)
tx(W-29,821,'1 / 1',9,'b',jade,'end')
C.showPage();C.save()
