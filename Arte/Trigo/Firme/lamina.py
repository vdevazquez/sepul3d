"""Genera un plano vectorial y una ficha rellenable. Las tres secciones se
identifican desde la esquina catastral sin usar el receptor GPS como cinta.
Requiere numpy, scipy, reportlab, PyMuPDF y Open Sans en el sistema.
"""
from pathlib import Path
from medir import leer,carpeta,arte,A,T,N,W,xy,piso,modelo,np
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.colors import HexColor as H
from reportlab.lib.pagesizes import A4
from itertools import count
import fitz,os
root=Path(os.environ.get('FUENTES','/usr/share/fonts/truetype/open-sans'))
for nombre,peso in [('plana','Regular'),('fuerte','Bold'),('titular','ExtraBold')]:
    fm.registerFont(TTFont(nombre,str(root/('OpenSans-'+peso+'.ttf'))))
archivo=carpeta/'Ficha_Ayuntamiento.pdf'
w,h=A4
c=Canvas(str(archivo),pagesize=A4,invariant=1)
c.setTitle('Plaza del Trigo · losas y desnivel frente al Ayuntamiento')
c.setAuthor('SEPÚLVEDA · El peso del agua')
negro='#182F36';pulso='#006958';agua='#B3E3D0';ocre='#AC4424';tierra='#F3E2C3';hueso='#F7F6F1';gris='#526462'
def num(n,p=2):return f'{n:.{p}f}'.replace('.',',')
def txt(x,y,s,pt=9,col=negro,f='plana',al='L'):
    c.setFont(f,pt);c.setFillColor(H(col))
    {'L':c.drawString,'C':c.drawCentredString,'R':c.drawRightString}[al](x,h-y,s)
    ancho=fm.stringWidth(s,f,pt)
    der=x+{'L':1,'C':.5,'R':0}[al]*ancho
    assert der<w-14,(der,s)
def rec(x1,y1,x2,y2,col,edge='',g=.6):
    c.setFillColor(H(col))
    if edge:c.setStrokeColor(H(edge));c.setLineWidth(g)
    c.rect(x1,h-y2,x2-x1,y2-y1,fill=1,stroke=int(bool(edge)))
def path(pts,co=negro,l=1,fill=None):
    p=c.beginPath()
    for i,(x,y) in enumerate(pts):(p.lineTo if i else p.moveTo)(x,h-y)
    c.setLineWidth(l);c.setStrokeColor(H(co))
    if fill:p.close();c.setFillColor(H(fill))
    c.drawPath(p,stroke=1,fill=int(bool(fill)))
def circ(x,y,co,r=2):
    c.setFillColor(H(co));c.circle(x,h-y,r,fill=1,stroke=0)
def cab(p,t,s):
    rec(0,0,w,5,pulso)
    txt(36,37,'SEPÚLVEDA   /   EL PESO DEL AGUA',9,pulso,'fuerte')
    txt(559,37,f'PLAZA DEL TRIGO     0551  ·  0{p} / 02',9,gris,'fuerte','R')
    txt(35,73,t,22,negro,'titular')
    txt(36,95,s,9.3,gris)
def pie(p):
    path([(36,776),(559,776)],pulso,.6)
    txt(36,792,'F05, Casa consistorial de Sepúlveda. Rastrojo, 11/10/2025 · interpretación de juntas, CC BY-SA 4.0.',7.65)
    c.linkURL(foto['origen'],(35,h-795,196,h-782),relative=0)
    c.linkURL(foto['condiciones'],(326,h-795,538,h-782),relative=0)
    txt(36,805,'Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC-BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL.',7.65)
    txt(36,818,'Cartografía disponible gratuitamente en www.jcyl.es. Huella de partida de la Dirección General del Catastro.',7.65)
    c.showPage()
datos=leer(carpeta/'Resultados.json');exp=datos['frente_ayuntamiento']
fijas=leer(carpeta/'Juntas.json')
foto=leer(carpeta/'Optica.json')['referencia']
losas=leer(carpeta/'Losas.json')['piezas']
celdas=leer(carpeta/'Pie0551.json')
malla=leer(carpeta/'Malla.json')
tr=[t['puntos']for t in leer(arte/'Geometria'/'firmes.json')if t['id']=='T01'][0]
P=exp['modelos']['continuo']['coeficientes']
obs=np.loadtxt(carpeta/'Control.csv',delimiter=';',skiprows=1)
cortes=[('A',2),('B',7),('C',12)]
cab(1,'Ante la puerta del Ayuntamiento','Planta en metros y sección central. Ensayo de la rasante frente al número 1, con dos fuentes de 2025.')
def loc(s,d):return 65+s*31.8,152+d*31.8
poly=[loc((np.array(p)-A)@T,(np.array(p)-A)@N) for p in tr]
rec(36,111,559,378,hueso)
path(poly,gris,.7,hueso)
c.saveState()
p=c.beginPath()
for i,(x,y) in enumerate(poly):(p.lineTo if i else p.moveTo)(x,h-y)
p.close()
c.clipPath(p,stroke=0,fill=0)
for a,b,d,e,color,m in losas:rec(*loc(a,d),*loc(b,e),agua if m else '#E4E5DE',pulso if m else '#A6A9A1',.48)
c.restoreState()
for v in [0,1]:
    path([loc(k['s_m'],k['d_m'][v]) for k in exp['perfiles']],ocre,1.3)
for X,Y,z,s,d,*_ in obs:circ(*loc(s,d),negro,.87)
for letra,u in cortes:
    x,y=loc(u,5.47)
    c.setDash(2.5,2.5);path([loc(u,.09),loc(u,5.55)],negro,.6);c.setDash()
    circ(x,y+9,negro,7.3);txt(x,y+12,letra,8,'#FFFFFF','fuerte','C')
for i in [0,2,4,6,8,10,12,14]:
    x,y=loc(i,0);txt(x,y-6,str(i),7.8,gris,'fuerte','C')
for i in range(1,6):
    x,y=loc(0,i);txt(x-10,y+2,str(i),7.8,gris,'fuerte','R')
    path([(x-5,y),(x-1,y)],gris,.65)
x,y=loc(W,0);path([loc(0,0),loc(W,0)],negro,2.4)
txt(65,129,'ESQUINA ESTE',8,pulso,'fuerte')
txt(297,129,'FACHADA    /    14,61 m',8.5,negro,'fuerte','C')
txt(529,129,'HACIA EL OESTE',8,gris,'fuerte','R')
txt(296,365,'HACIA LA CALZADA',8,gris,'fuerte','C')
rec(65,354,96.8,359,negro);rec(96.8,354,128.6,359,hueso,negro)
txt(65,370,'0',7.4);txt(129,370,'2 m',7.4,negro,'plana','R')
def flecha(x,y,dx,dy):
    path([(x,y),(x+dx,y+dy)],negro,1)
    path([(x+dx,y+dy),(x+.65*dx-.13*dy,y+.65*dy+.13*dx),(x+.65*dx+.13*dy,y+.65*dy-.13*dx)],negro,.5,negro)
flecha(530,328,T[1]*25,N[1]*25)
txt(506,362,'N',8.5,negro,'fuerte')
rec(38,392,49,400,agua,pulso)
txt(55,399,'33 anchos con dos juntas visibles',8.3)
rec(225,392,236,400,'#E4E5DE','#A6A9A1')
txt(242,399,'Piezas estimadas',8.3)
circ(339,396,negro,1.8);txt(346,399,'197 ecos de suelo',8.3)
path([(437,396),(451,396)],ocre,1.4);txt(457,399,'Cambio de rasante',8.3)
txt(36,430,'Corte B   /   a 7 m de la esquina',13,negro,'fuerte')
txt(557,430,'COTAS EN METROS',8,gris,'fuerte','R')
def L(d,z):return 83+(d-2.5)*149,614-(z-977)*293
for j in range(6):
    z=977+j*.1
    x,y=L(2.5,z)
    txt(74,y+3,num(z,1),7.6,gris,'plana','R')
    path([(x,y),L(5.5,z)],'#DADFD9',.65)
for j in range(7):
    d=2.5+j*.5;x,y=L(d,977)
    txt(x,y+14,num(d,1),7.6,gris,'plana','C')
    path([(x,y),L(d,977.5)],'#E4E6E1',.45)
v=exp['perfiles'][6]
x0,y0=L(v['d_m'][0],977);x1,y1=L(v['d_m'][1],977.5)
path([(x0,614),(x0,469),(x1,469),(x1,614)],ocre,.6)
txt((x0+x1)/2,462,'≈ '+num(v['paso_cm'],1)+' cm',8.5,ocre,'fuerte','C')
dist=np.linspace(2.50,5.50,301)
pts=xy(7,dist)
pasada=piso(*pts.T)
def efectivo(u):
    v=np.asarray(celdas['vertices'])
    f=v[np.asarray(celdas['triangulos'])[:,:3]]
    r=f[:,1]-f[:,0];s=f[:,2]-f[:,0]
    D=r[:,0]*s[:,1]-r[:,1]*s[:,0]
    for i,pt in enumerate(pts):
        d=pt-f[:,0,:2]
        a=(d[:,0]*s[:,1]-d[:,1]*s[:,0])/D
        b=(r[:,0]*d[:,1]-r[:,1]*d[:,0])/D
        val=np.nonzero((a>=-1.e-7)&(b>=-1.e-7)&(a+b<1+1.e-7))[0]
        if len(val):
            k=val[0];u[i]=f[k,0,2]+a[k]*r[k,2]+b[k]*s[k,2]
    return u
c.setDash(3,2);path([L(d,z+900) for d,z in zip(dist,pasada)],gris,1.25);c.setDash()
path([L(d,z+900)for d,z in zip(dist,efectivo(pasada.copy()))],pulso,2.05)
for X,Y,z,s,d,*_ in obs:
    if abs(s-7)<.5:circ(*L(d,z+900),negro,2.15)
txt(307,645,'Distancia desde la fachada (m)   ·   escala vertical ampliada 1,97 veces',8.1,gris,'plana','C')
path([(40,661),(54,661)],pulso,2)
txt(60,664,'Suelo del ensayo',8.4)
c.setDash(3,2);path([(180,661),(194,661)],gris,1.25);c.setDash()
txt(200,664,'Malla de 50 cm',8.4)
circ(332,661,negro,2.1);txt(339,664,'Ecos en una franja de 1 m de anchura',8.4)
rec(36,682,559,758,'#F3EEE3')
txt(49,701,'Qué falta por ver desde la calle',10.2,negro,'fuerte')
txt(49,718,'El vuelo del 13 de septiembre sitúa la subida, pero deja abierta la forma del borde. La superficie',9.15)
txt(49,732,'continua y cuatro saltos repartidos dan errores de unos 22 mm al reservar bandas. El juego conserva',9.15)
txt(49,746,'el desnivel con una transición provisional. La hoja siguiente permite distinguir ambas soluciones.',9.15)
pie(1)
cab(2,'Tres medidas para resolver la rasante','Mira la fachada desde la plaza. Empieza por la junta de esquina situada a la izquierda en esa vista.')
def caja(nombre,x,y,an,alto=21,multi=False,lim=32):
    c.acroForm.textfield(name=nombre,tooltip=nombre.replace('_',' '),x=x,y=h-y-alto,width=an,height=alto,
        textColor=H(negro),borderColor=H('#A1B3B0'),fillColor=H('#FAFCFA'),borderWidth=.6,
        fontName='Helvetica',fontSize=9.6,maxlen=lim,fieldFlags='multiline' if multi else '')
def campos(prefijo,y,columnas):
    for x,an,k,label,n in columnas:
        txt(x,y,label,8.35,gris,'fuerte')
        caja(prefijo+k,x,y+5,an,21,lim=n)
campos('',121,[(36,93,'Fecha','Fecha',14),(138,65,'Hora','Hora',8),(212,165,'Instrumento','Instrumento y método',26),
   (386,74,'Error','Error (mm)',10),(469,90,'Unidad','Unidad usada',12)])
txt(36,177,'1   /   Sitúa los cortes A, B y C',12,negro,'fuerte')
txt(36,197,'Mide a lo largo de la fachada desde la esquina hasta cada corte del plano. Anota cualquier obstáculo.',9.25)
txt(36,213,'Hacia la calzada, mide desde el plano de la pared hasta el principio y el final del desnivel. Toma la',9.25)
txt(36,229,'diferencia vertical con nivel y regla. Cuenta solo aristas de subida y registra las juntas planas aparte.',9.25)
txt(36,245,'Trabaja desde suelo público y seguro. Deja en blanco lo que no puedas observar o medir.',9.25,pulso,'fuerte')
for j,(letra,u) in enumerate(cortes):
    y=277+89*j
    east,north=xy(u,0)+np.array([437250,4572050])
    path([(36,y-14),(559,y-14)],'#9EB1AC',.6)
    txt(36,y,f'{letra}    /    {u} m desde la esquina',10.2,negro,'fuerte')
    txt(558,y,'Pie previsto    E '+num(east,1)+'    N '+num(north,1)+'    ·    ETRS89 / UTM 30N',8.15,gris,'plana','R')
    campos(letra+'_',y+21,[(36,69,'Posicion','Posición (m)',9),(112,69,'Inicio','Inicio (m)',9),
       (188,69,'Final','Final (m)',9),(264,73,'Desnivel','Sube (cm)',10),(344,59,'Cantos','Cantos',7),
       (410,76,'Juntas','Juntas',10),(493,66,'Foto','Foto n.º',9)])
    txt(36,y+64,'Anota las alturas de cada arista por separado en las observaciones, en el orden de la marcha.',8.1,gris)
txt(36,552,'2   /   Comprueba una hilada y fotografía de perfil',12,negro,'fuerte')
txt(36,571,'En B, localiza la hilada a un metro de la pared. Mide tres anchos consecutivos y el grosor de una junta.',9.1)
txt(36,586,'Toma una foto baja desde cada extremo con la regla visible. Evita rostros, matrículas e interiores.',9.1)
campos('Losas_',608,[(36,80,'Ancho_1','Losa 1 (cm)',10),(124,80,'Ancho_2','Losa 2 (cm)',10),
    (212,80,'Ancho_3','Losa 3 (cm)',10),(300,87,'Junta','Junta (mm)',10),(395,80,'Vista_E','Foto este',11),(483,76,'Vista_O','Foto oeste',11)])
txt(36,658,'Observaciones, orden, altura de cada canto y posibles obras o reparaciones',8.8,gris,'fuerte')
caja('Observaciones',36,666,523,86,True,470)
pie(2)
c.save()
with fitz.open(archivo) as doc:
    casillas=[(wid.field_name,wid.rect)for pag in doc for wid in list(pag.widgets())]
    assert len(set(m for m,r in casillas))==len(casillas)==33
    assert not any(a.intersects(b)for n,(_,a)in enumerate(casillas)for _,b in casillas[n+1:])
    for i,pag in enumerate(doc):
        pag.get_pixmap(matrix=fitz.Matrix(1.7,1.7)).save(carpeta/('Planta.png' if i==0 else 'Ficha.png'))
    print('Dos páginas y',len(casillas),'campos distintos sin cruces')
