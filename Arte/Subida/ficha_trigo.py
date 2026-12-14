"""Ficha de campo A4 con acroformularios, sin red ni scripts de visor.
Construcción con /usr/bin/python3 ficha_trigo.py, pyproj y ReportLab, DejaVu Sans y Serif.
Los puntos son controles del croquis. La posición de los bordes se mide sobre el terreno.
"""
from pathlib import Path
from math import hypot,atan2,cos,sin,pi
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
ext={int(via[-1]):via[2] for via in v};eje=ext[292662910][::-1]
assert eje==load(p/'control_escalera.json')['eje']['puntos']
U,V=eje;A,B=h[547][1][0][:2];s=[y-x for x,y in zip(A,B)];M=[(a+b)/2 for a,b in zip(A,B)]
f=sum((m-u)*d for m,u,d in zip(M,U,s))/sum((v-u)*d for v,u,d in zip(V,U,s))
L=[u+(v-u)*f for u,v in zip(U,V)]
assert 0<f<1 and abs(sum((l-m)*d for l,m,d in zip(L,M,s)))<.00001
w=Transformer.from_crs(25830,4326,always_xy=True).transform
geo=Geod(ellps='GRS80')
def lonlat(q):return w(q[0]+437250,q[1]+4572050)
def ref(name,xy,target,detalle):
 lon,lat=lonlat(xy);az=(geo.inv(lon,lat,*lonlat(target))[0]+360)%360
 return dict(punto=name,x_local_m=round(xy[0],4),y_local_m=round(xy[1],4),lat=round(lat,7),lon=round(lon,7),rumbo_verdadero_deg=round(az,2),observacion=detalle)
pts=[ref('P',U,V,'Nudo inferior de la escalera con las vías peatonales.'),ref('M',L,M,'Encuentro del eje con la normal al punto medio de F0547-00-000.'),ref('Q',V,U,'Nudo de la escalera con el eje de la calle del Conde.')]
credit=['Huellas derivadas de la Dirección General del Catastro, 40227. Producto derivado sin carácter oficial.',
        'Ejes © colaboradores de OpenStreetMap · ODbL 1.0 · www.openstreetmap.org/copyright.']
diag=dict(titulo='Trigo 3 · enlace desde Los Fueros al Conde',via_osm=292662910,epsg_local=25830,origen_local=[437250,4572050],epsg_geografico=4326,referencias=pts,objetivo_M_local=M,longitud_proyectada_m=round(hypot(V[0]-U[0],V[1]-U[1]),5),aviso='Referencias de mapa, ajenas a medidas en campo y a la posición del arranque y el desembarco reales.',credito=credit)
(p/'Trigo3_referencias.json').write_text(json.dumps(diag,ensure_ascii=False,indent=2)+'\n','utf8')
W,H=A4;mm=W/210
for symbol,file in [('r','DejaVuSans'),('b','DejaVuSans-Bold'),('s','DejaVuSerif')]:
 pdfmetrics.registerFont(TTFont(symbol,'/usr/share/fonts/truetype/dejavu/'+file+'.ttf'))
C=canvas.Canvas(str(p/'Trigo3_campo.pdf'),pagesize=A4,invariant=1,pageCompression=1)
C.setTitle('SEPÚLVEDA · Trigo 3 · ficha de medición de la escalera')
C.setAuthor('SEPÚLVEDA — El peso del agua')
C.setSubject('Comprobar el enlace entre Los Fueros y el Conde · OSM 292662910')
ink='#193936';dim='#425955';jade='#12695D';orange='#AB4726';gold='#F4C77D';pale='#E9F1EB';paper='#F9F6EE';line='#C7D3CA';white='#FFFFFF'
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
def header(n,title,desc):
 rect(0,0,W,92,ink)
 tx(29,24,'SEPÚLVEDA    /    TRIGO 3    /    ESCALERA DEL CONDE',9,'b',gold)
 tx(W-30,24,f'CAMPO     {n} / 2',9,'b',gold,'end')
 tx(28,55,title,23,'s',white)
 tx(29,77,desc,9.3,'r',white)
def footer(n):
 ln((29,797),(W-29,797))
 for j,t in enumerate(credit):tx(29,811+j*12,t,7.8,'r',dim,maxwidth=475)
 tx(W-29,821,f'{n} / 2',9,'b',jade,'end')
 C.showPage()
def plan():
 # 1:150 a tamaño real en la hoja A4. El norte de cuadrícula apunta arriba.
 k=1000*mm/150;ox=29;oy=113;xmin=-13.6;ymax=-21.8;dw=17.2*k;dh=17.4*k
 def xy(q):return (ox+(q[0]-xmin)*k,oy+(ymax-q[1])*k)
 def path(u):
  a=C.beginPath()
  for j,q in enumerate(u):
   x,y=xy(q)
   if j==0:a.moveTo(x,H-y)
   else:a.lineTo(x,H-y)
  return a
 rect(ox,oy,dw,dh,paper)
 C.saveState();cp=C.beginPath();cp.rect(ox,H-oy-dh,dw,dh);C.clipPath(cp,stroke=0,fill=0)
 for i in [372,373,374,375,492,493,543,544,545,546,547]:
  C.setStrokeColor(col('#A5B0A4'));C.setFillColor(col('#D2E5DA' if i==547 else '#E3E4D9'))
  a=path(h[i][1][0]);a.close();C.drawPath(a,fill=1,stroke=1)
 for e in [35913295,292662908,1080409811,1080409813]:
  C.setDash([4,3]);C.setLineWidth(1.3);C.setStrokeColor(col('#829087'));C.drawPath(path(ext[e]),fill=0,stroke=1)
 C.setDash([])
 ln(xy(U),xy(V),jade,3);ln(xy(A),xy(B),orange,3.8)
 direction(xy(L),xy(M),orange,1.8,6)
 for obj,xy0 in zip(pts,[U,L,V]):
  x,y=xy(xy0);C.setFillColor(col(orange if xy0==L else jade));C.setStrokeColor(col(white));C.setLineWidth(2)
  C.circle(x,H-y,9.8,fill=1,stroke=1)
  tx(x,y+3.6,obj['punto'],10,'b',white,'middle')
 def label(pt,st,r=0,size=8.5,color=dim):
  x,y=xy(pt);C.saveState();C.translate(x,H-y);C.rotate(r);C.setFont('b',size);C.setFillColor(col(color));C.drawCentredString(0,0,st);C.restoreState()
 label([-9.7,-25.6],'Calle del Conde',0,8.5)
 label([-9.1,-37.4],'Los Fueros',10,8.5)
 label([-.75,-28.3],'TRIGO 3',0,9.5,orange)
 label([.26,-31.25],'Trigo 4',-37,8)
 for q,t in [(A,'A'),(B,'B')]:
  x,y=xy(q);tx(x+5,y+2,t,8,'b',orange)
 x,y=xy([-6.1,-29.75]);direction((x,y+11),(x+3.4,y-20),jade,1.7)
 x,y=xy([-12.55,-23.25]);rect(x-9,y-20,28,44,white,None,5);direction((x+4,y+2),(x+4,y-15),ink,1.35)
 tx(x+4,y+15,'N',8.5,'b',ink,'middle')
 x,y=xy([-.4,-38.45]);rect(x-7,y-23,3*k+14,31,white,None,5)
 for j in range(3):rect(x+j*k,y-2,k,3,ink if j!=1 else pale,ink)
 tx(x,y-8,'0',7.9,'b');tx(x+3*k,y-8,'3 m',7.9,'b',ink,'end')
 C.restoreState()
 tx(ox,oy+dh+14,'Escala 1:150 en A4 al 100 %    ·    N de cuadrícula    ·    Eje de mapa en verde',8.15,'r',dim,maxwidth=dw)
header(1,'De Los Fueros a la calle del Conde','Junto al n.º 3 de la plaza del Trigo · vía OSM 292662910 · la Subida El Salvador comienza más adelante.')
plan()
tx(370,125,'Referencias de mapa',12,'b')
tx(370,143,'Latitud y longitud WGS84',9,'r',dim)
tx(370,157,'Rumbos desde el norte verdadero',9,'r',dim)
for j,(q,tag,detail) in enumerate(zip(pts,['Pie del eje','Vista transversal','Enlace con el Conde'],['Mira hacia el Conde.','Encuadra el frente de Trigo 3.','Mira hacia el pie de la escalera.'])):
 y=181+70*j
 tx(370,y,q['punto']+'   '+tag,10,'b',orange if j==1 else jade)
 tx(370,y+16,f"{q['lat']:.7f}   {q['lon']:.7f}",9.3)
 tx(370,y+32,f"{q['rumbo_verdadero_deg']:05.1f}°   ".replace('.',',')+detail,8.8,'r',dim,maxwidth=195)
tx(370,394,'6,559 m en planta',10,'b')
tx(370,410,'P y Q son cruces del eje. Busca los',8.8)
tx(370,424,'bordes reales en la calle. El GPS del',8.8)
tx(370,438,'móvil solo orienta en este tramo.',8.8)
tx(29,484,'Registro del recorrido',14,'b')
for name,lab,x,w,n in [('fecha','Fecha y hora local',29,123,20),('pase','Sentido del pase',162,93,15),('cuenta','Tabicas',265,55,7),('mesetas','Mesetas',330,58,8),('serie','Serie de fotos',398,168,26)]:
 tx(x,504,lab,8.8,'b',dim);field(name,lab,x,510,w,n=n)
tx(29,546,'Haz un pase por hoja. Repite en sentido contrario sin mirar el recuento previo. Si dudas, escribe «?».',9,'r',dim)
tx(29,568,'Primer y último borde reconocibles, cambios de firme y obstáculos',9.4,'b')
field('extremos','Primer y último borde reconocibles, cambios de firme y obstáculos',29,575,537,21,92)
rect(29,610,537,112,pale,None,8)
tx(41,631,'Tomas en ambos sentidos',11.3,'b',jade)
for j,t in enumerate([
 'Recorre la vía pública. Detente para fotografiar, sin caminar hacia atrás ni bloquear el paso.',
 'Desde cada extremo encuadra el acceso y ambas orillas. Añade laterales y un perfil del tubo.',
 'Solapa el 70–80 % de cada toma con la siguiente. Incluye una regla en el plano medido si es seguro.',
 'Cuenta cada cara vertical del paso público una vez. Anota aparte el umbral privado. Evita rostros,',
 'matrículas e interiores. Conserva los originales en el dispositivo y registra los nombres de archivo.']):
 tx(41,648+14*j,t,9.15,'r',ink,maxwidth=513)
tx(29,745,'Datos de control',10,'b')
tx(29,762,'Las letras A y B identifican los extremos del frente de Trigo 3. Anota dónde cambie respecto al croquis.',9.15)
tx(29,779,'Guarda una copia por pase y comprueba que conserva los datos. Si el lector no admite campos, imprime la ficha.',8.85,'r',dim)
footer(1)
header(2,'Peldaños, descansos y pasamanos','Medidas en centímetros · guarda una copia por tramo · repite esta página las veces que haga falta.')
for name,lab,x,w,n in [('hoja','Hoja y serie de fotos',29,145,22),('origen','Origen local y dirección de medida',184,280,47),('error','Precisión estimada',474,92,14)]:
 tx(x,116,lab,8.7,'b',dim);field(name,lab,x,122,w,n=n)
tx(29,165,'Perfil en sentido de subida',13,'b')
for j,t in enumerate([
 'Fija el cero en el primer borde público comprobado y dibújalo en una foto. Sigue una sola línea de medida.',
 'Avanza en horizontal desde el borde anterior. Mide el desnivel en vertical y el ancho libre entre obstáculos.',
 'Numera también las mesetas. Anota el tipo y el archivo de foto en cada fila. Deja en blanco lo que falte.']):
 tx(29,183+j*14,t,9.15,'r',dim,maxwidth=537)
def table(y0,heads,rows,step,prefix):
 rect(29,y0,537,22,ink,None,3);x=29
 assert sum(col[2] for col in heads)==537
 for j in range(rows):
  x=29
  for id,label,w,tip,n in heads:
   if j==0:tx(x+w/2,y0+15,label,8.4,'b',white,'middle',w-5)
   field(prefix+'_'+str(j+1)+'_'+id,tip+' · fila '+str(j+1),x+.6,y0+24+j*step,w-1.2,step-1.5,n)
   x+=w
table(228,[('n','N.º',34,'Número de elemento',5),('tipo','Tipo',77,'Tabica, descanso u otro',12),('avance','Avance',65,'Distancia horizontal desde la anterior',9),('alto','Desnivel',65,'Diferencia vertical',9),('ancho','Ancho libre',74,'Ancho libre al borde',10),('foto','Foto',86,'Archivo de foto del perfil',14),('obs','Material y estado',136,'Material, deterioro y observaciones',22)],10,19,'perfil')
tx(29,469,'Pasamanos y apoyos',13,'b')
for j,t in enumerate([
 'Anota cada apoyo, giro y remate. Sitúalo por su distancia horizontal al cero, medida a lo largo del perfil.',
 'Mide desde la orilla derecha al eje del tubo mirando cuesta arriba. Toma la altura hasta la cara superior.',
 'Indica si el tubo falta o está interrumpido. Fotografía cada unión sin acceder a portales ni invadir la calzada.']):
 tx(29,487+j*14,t,9.15,'r',dim,maxwidth=537)
table(531,[('punto','Elemento',97,'Apoyo, giro, remate u otro',15),('d','Desde el cero',89,'Distancia horizontal acumulada',12),('e','A la derecha',89,'Distancia del eje del tubo al borde derecho',12),('h','Altura',74,'Altura al borde superior del tubo',10),('dext','Ø exterior',74,'Diámetro exterior del tubo, si es circular',10),('foto','Foto',114,'Archivo de foto del elemento',17)],5,22,'tubo')
tx(29,688,'Incidencias, cambios de línea, croquis y archivos de contraste',9.6,'b')
for j in range(3):field('observacion_'+str(j+1),'Incidencias y anexos · línea '+str(j+1),29,695+j*22,537,20,92)
tx(29,778,'Cuenta de nuevo si los pases difieren. Conserva ambos resultados y señala lo que no se pudo comprobar.',9.1,'r',dim)
footer(2);C.save()
