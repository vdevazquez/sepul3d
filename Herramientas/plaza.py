"""Compara dos ejecuciones del cuaderno de fachadas sin retocar sus capturas."""
import base64,hashlib,io,json,sys,zipfile
from pathlib import Path
from PIL import Image,ImageChops

raiz,dst=map(Path,sys.argv[1:3])
antes,despues=sys.argv[3:5]
vistas=[
 ('C108','Nº 1','Casa del Regidor',(50,53),'Cada hoja de la puerta lleva cuatro columnas y ocho filas de cuarterones. La banda superior y las molduras de los 64 paneles cambian cómo refleja la madera la luz de la plaza. Faltan medidas directas del relieve y el color.'),
 ('C72','Esquina','A un lado de la puerta',(22,78),'La vista oblicua permite seguir el encuentro de la puerta con la acera en pendiente. Las juntas del zócalo dividen ahora la base a ambos lados de la puerta. Falta medir la altura de los peldaños.'),
 ('C100','Plaza','Vista desde la plaza',(53,77),'Localiza la entrada bajo el balcón. La torre sirve de referencia para apreciar cuánto ocupa el nuevo detalle desde el otro extremo de la plaza.'),
 ('C114','Nº 18','Dentro del soportal',(43,53),'Fíjate en la segunda serie de diagonales del cierre de tijera y los remaches en los cruces. Se ensaya la posición del escaparate en el hueco hacia el número 19 a partir de una foto de un anuncio de 2026 y el reflejo del edificio de enfrente. Falta confirmarla en la calle.'),
 ('C45','Frente','Al otro lado de la plaza',(65,82),'El cierre se ve a la izquierda de la persiana gris. La nueva serie de barras se ve entre las columnas. La parte oriental del bajo sigue pendiente de documentación.'),
 ('C30','Rincón','En diagonal',(30,78),'La luz de la plaza deja en sombra la parte inferior del soportal. Usa la ampliación para distinguir los cambios de la verja.'),
 ('C110','Control','Sin cambio de imagen',(50,50),'Vista de control a la misma hora y desde la misma posición. Las capturas son idénticas.'),
]
def sha(a):return hashlib.sha256(a).hexdigest()
imgs={}
series=[]
juegos={}
datos=[]
for nombre,corto,titulo,xy,relato in vistas:
 prefijo='Soportal' if nombre in ['C114','C45','C30'] else ''
 par={}
 for k,p in zip('AB',[antes,despues]):
    carpeta=raiz/(prefijo+p)
    control=json.loads((carpeta/'control.json').read_text(encoding='utf-8'))
    reg=next(t for t in control['registros'] if t['toma']==nombre)
    assert reg['luz']=='540' and reg['estado'].endswith('50 de 50 modelos')
    juegos.setdefault(k,control['firma'])
    assert juegos[k]==control['firma']
    b=(carpeta/f'{nombre}_Ensayo.jpg').read_bytes()
    h=sha(b)
    imgs[h]='data:image/jpeg;base64,'+base64.b64encode(b).decode()
    imagen=Image.open(io.BytesIO(b)).convert('RGB')
    assert imagen.size==(1344,756)
    par[k]=(reg,h,imagen)
 a,b=par['A'],par['B']
 assert all(a[0][i]==b[0][i] for i in ['luz','pie','h','estado'])
 r,g,az=ImageChops.difference(a[2],b[2]).split()
 cuenta=sum(ImageChops.lighter(r,ImageChops.lighter(g,az)).histogram()[15:])
 assert (cuenta==0)==(nombre=='C110')
 datos.append(dict(t=nombre,n=corto,titulo=titulo,xy=xy,relato=relato,pie=b[0]['pie'],
                 A=a[1],B=b[1],cambios=cuenta))
doc={'juego':juegos,'pares':datos,'criterio':'Más de 14 niveles de cambio en al menos un canal RGB de la pareja de JPEG decodificados a 1344 × 756 px.'}
plantilla=Path(__file__).with_name('plaza.html').read_text(encoding='utf-8')
r=plantilla.replace('/*DATOS*/',json.dumps([datos,imgs,juegos],separators=(',',':'))).encode()
dst.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(dst,'w')as z:
 for nombre,b in [('Plaza_de_Espana.html',r),('Vistas.json',(json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode())]:
    info=zipfile.ZipInfo(nombre,(2026,12,14,0,0,0))
    z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
print(len(r),dst.stat().st_size,sha(dst.read_bytes()))
