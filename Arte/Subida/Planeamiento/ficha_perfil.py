"""Ficha de campo A4. Generar con /usr/bin/python3 -B ficha_perfil.py"""
from datos_subida import *
from pyproj import Transformer,Geod
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import csv,os,datetime
os.environ['SOURCE_DATE_EPOCH']=str(int(datetime.datetime(2026,12,14,tzinfo=datetime.timezone.utc).timestamp()))
proj=Transformer.from_crs(25830,4326,always_xy=True).transform
geo=Geod(ellps='GRS80')
def lonlat(p):
    return proj(437250+p[0],4572050+p[1])
def az(a,b):
    return (geo.inv(*lonlat(a),*lonlat(b))[0]+360)%360

def ref(key,s,e=0.):
    q=mundo(s,e)
    lon,lat=lonlat(q)
    return dict(punto=key,pk_m=round(float(s),3),E_izquierda_m=e,
        x_m=round(q[0],5),y_m=round(q[1],5),lat=round(lat,7),lon=round(lon,7),
        ascenso_deg=round(az(q,q+T[-1]),2),bajada_deg=round(az(q,q-T[-1]),2))
datos=leer(R/'Tramo_alto.json')
pos=datos['modelo']['centros_m']
anclas=[ref(k,s)for k,s in [('EF1',75.00),('EF2',82.),('EF3',87.75),('EF4',90.),('F',S[-1])]]
with (P/'Tomas.csv').open(encoding='utf-8-sig')as f:
    filas={r[0]:r for r in csv.reader(f,delimiter=';')}
for a in anclas:
    original=filas[a['punto']]
    assert abs(float(original[2])-a['pk_m'])<.001 and abs(float(original[5])-a['lat'])<.0000002
tramo=[ref('P'+str(i+1),s,1.15)for i,s in enumerate(pos)]
guardar('Referencias_campo.json',dict(
    aviso='Referencias para orientar las tomas. Las coordenadas calculadas no fijan los cantos físicos.',
    crs_utm='EPSG:25830',origen_local=[437250,4572050],crs_geo='EPSG:4326',
    eje='© colaboradores de OpenStreetMap · ODbL 1.0 · vía 292662915',
    nube=leer(R/'Procedencia.json')['suelo']['credito'],anclas=anclas,comprobaciones=tramo))

for simbolo,nombre in [('r','DejaVuSans'),('b','DejaVuSans-Bold'),('s','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(simbolo,'/usr/share/fonts/truetype/dejavu/'+nombre+'.ttf'))
C=canvas.Canvas(str(R/'Ficha_perfil.pdf'),pagesize=A4,invariant=1,pageCompression=1)
C.setTitle('Subida El Salvador · recuento y medidas de contraste')
C.setAuthor('SEPÚLVEDA — El peso del agua')
W,H=A4
tinta='#16383A'
suave='#47635F'
naranja='#A7462C'
verde='#12695D'
oro='#F4C77D'
palido='#EBF1EA'
papel='#F7F2E9'
borde='#C9D3CA'
col=HexColor

def rect(x,y,w,h,fill):
    C.setFillColor(col(fill))
    C.rect(x,H-y-h,w,h,fill=1,stroke=0)
def tx(x,y,txt,size=9,font='r',color=tinta,alinear='inicio',maximo=None):
    if maximo is not None:
        tam=pdfmetrics.stringWidth(txt,font,size)
        if tam>maximo:size*=maximo/tam
    C.setFont(font,size)
    C.setFillColor(col(color))
    {'inicio':C.drawString,'fin':C.drawRightString,'centro':C.drawCentredString}[alinear](x,H-y,txt)
def line(a,b,color=borde,w=.8):
    C.setLineWidth(w);C.setStrokeColor(col(color));C.line(a[0],H-a[1],b[0],H-b[1])
def field(name,title,x,t,w,h=21,n=18):
    C.acroForm.textfield(name=name,tooltip=title,x=x,y=H-t-h,width=w,height=h,
        fillColor=col('#FBFCF9'),textColor=col(tinta),borderColor=col('#9BABA2'),borderWidth=.6,
        fontName='Helvetica',fontSize=9,maxlen=n,annotationFlags='print',forceBorder=True)
def header(n,tit,idea):
    rect(0,0,W,91,tinta)
    tx(28,24,'SEPÚLVEDA    /    EL SALVADOR    /    ASCENSO AL ÁBSIDE',9,'b',oro)
    tx(W-28,24,'CAMPO     '+str(n)+' / 2',9,'b',oro,'fin')
    tx(27,54,tit,22,'s','#FFFFFF')
    tx(28,76,idea,9.3,'r','#FFFFFF',maximo=537)
def pie(n):
    line((28,784),(567,784))
    tx(28,798,'Eje © colaboradores de OpenStreetMap · ODbL 1.0 · www.openstreetmap.org/copyright',7,'r',suave)
    tx(28,810,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es · © Junta de Castilla y León · ITACyL.',7,'r',suave)
    tx(28,822,'Cartografía disponible gratuitamente en www.jcyl.es. Trabajo del 14/12/2026. Fotos y anotaciones solo locales.',7,'r',suave)
    C.showPage()
def hilera(tag,y,texts,widths,values=None):
    x=28.
    for i,(t,w)in enumerate(zip(texts,widths)):
        tx(x,y,t,8.5,'b',tinta,maximo=w-5)
        field(tag+'_'+str(i),t,x,y+6,w-6,21,(values[i] if values else max(4,int((w-10)/5))))
        x+=w
def ancho(u):
    return ('%.2f'%u).replace('.',',')
header(1,'Recuento independiente','Empieza junto al Teatro Bretón y termina arriba. Deja la segunda página tapada hasta acabar la vuelta.')
hilera('visita',116,['Fecha y hora','Tiempo y visibilidad','Punto exacto del primer canto'],[102,151,292])
tx(28,168,'01   Cuenta en ambos sentidos',13,'b',verde)
tx(28,187,'Cuenta cada borde que sube un nivel. Separa los umbrales de las casas, la escalera final y las rampas.',9)
tx(28,202,'Apunta si el último borde ya da a una meseta. Usa «?» para una duda y «0» para una ausencia comprobada.',9)
rect(28,216,538,25,palido)
for x,t in [(34,'Tramo observado'),(227,'Al subir'),(298,'Al bajar'),(370,'Foto inicial'),(469,'Foto final')]:tx(x,232,t,8,'b')
nombres=['Teatro hasta el primer giro','Giro hasta Eulogio Horcajo','Curva y fuente si son visibles','Recta hacia el oeste','Tramo curvo antes del ábside','Recta hasta la plataforma','Acceso a la verja de la galería']
for j,tag in enumerate(nombres):
    y=247+29*j
    tx(31,y+14,tag,8.6,'r',maximo=185)
    for i,(x,w,t) in enumerate([(224,62,'subida'),(294,62,'bajada'),(365,92,'inicio'),(465,98,'fin')]):
        field(f'recuento_{j}_{i}',tag+' · '+t,x,y,w,21,10 if i<2 else 18)
tx(28,473,'02   Distingue mesetas, laterales y cierre',13,'b',verde)
tx(28,491,'Izquierda y derecha se refieren al sentido de subida. Si una franja se interrumpe, fotografía sus dos extremos.',8.8)
hilera('laterales',517,['Lado izquierdo · firme y anchura','Lado derecho · firme y anchura','¿Dónde se interrumpen?'],[182,182,181])
hilera('cierre',566,['Pretil · inicio y fin','Pasamanos · lado y extremos','Mesetas · entre qué cantos'],[182,182,181])
hilera('remate',615,['Último canto del tramo curvo','Primer canto de la recta','Distancia libre entre ambos'],[182,182,181])
hilera('observa',667,['Discrepancias entre recuentos, accesos privados, tapaderas, desagües o bordillos confundibles'],[545])
rect(28,718,538,47,papel)
tx(37,735,'Fotografía con solape de unos dos tercios en ambos sentidos y usa una referencia de escala visible.',8.7,'b',naranja,maximo=519)
tx(37,751,'Trabaja desde suelo público y seguro. Evita personas, matrículas e interiores. Escribe solo nombres de fotos.',8.6,maximo=519)
pie(1)

header(2,'Comprobación de la franja alta','Tras cerrar la primera pasada, busca estos indicios. Si el GPS difiere, conserva la medida directa y anota la duda.')
tx(28,116,'03   Localiza el último giro y la escalinata',13,'b',verde)
tx(28,135,'Usa el eje para orientarte. Mira a 294° al subir y a 114° al bajar respecto al norte verdadero.',9.2)
rect(28,146,538,99,palido)
for n,a in enumerate(anclas):
    y=163+n*17
    tx(35,y,a['punto'],8.6,'b')
    tx(86,y,ancho(a['pk_m'])+' m',8.4)
    tx(161,y,'%.7f   %.7f'%(a['lat'],a['lon']),8.3)
    tx(334,y,['Entrada a la curva','Franja del canal central','Antes de la escalera final','Vista de perfil junto al ábside','Encuentro con el camino superior'][n],8.3,'r',suave)
tx(28,268,'04   Comprueba las cinco zonas indicadas por el vuelo',13,'b',verde,maximo=538)
tx(28,286,'Referencias a 1,15 m a la izquierda del eje de mapa. Las distancias son horizontales desde el Teatro.',9)
tx(28,301,'Anota qué hay en cada zona. Si encuentras un canto, mide la altura en tres puntos y la huella en el centro.',9)
rect(28,316,538,32,palido)
for x,t in [(33,'Zona y coordenadas WGS84'),(209,'Hallazgo'),(310,'Izq.'),(358,'Centro'),(408,'Dcha.'),(459,'Huella'),(512,'Foto')]:tx(x,330,t,8.0,'b')
tx(311,342,'Alturas y huella en centímetros',7.4,'r',suave)
for j,a in enumerate(tramo):
    y=354+j*42
    tx(32,y+10,a['punto']+'     '+ancho(a['pk_m'])+' m',9,'b',tinta)
    tx(32,y+25,'%.7f   %.7f'%(a['lat'],a['lon']),8,'r',suave)
    for i,(x,w,t) in enumerate([(205,96,'hallazgo'),(308,43,'izquierda'),(357,43,'centro'),(406,43,'derecha'),(455,44,'huella'),(505,59,'foto')]):
        field(a['punto']+'_'+t,a['punto']+' · '+t,x,y+2,w,26,max(5,int(w/5)))
    line((28,y+34),(566,y+34))
tx(28,590,'05   Registra lo que no encaja',13,'b',verde)
hilera('extra',612,['Cantos adicionales, zonas sin cambios, orientación de las juntas y posición de la canaleta'],[545])
hilera('fotos',661,['Fotos de perfil en subida','Fotos en sentido inverso','Escala y objeto de referencia'],[182,182,181])
hilera('medida',710,['Medida de control entre dos rasgos estables y método utilizado · distingue planta de distancia inclinada'],[545])
tx(28,763,'Esta ficha complementa Campo.html. Para el giro al sur del templo usa Lateral_campo.pdf por separado.',8.7,'r',suave)
pie(2)
C.save()
