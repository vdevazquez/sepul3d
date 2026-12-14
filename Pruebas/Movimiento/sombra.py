"""Cobertura de las sombras de suela en la trayectoria fija de Barbacana."""
from pathlib import Path
import argparse,hashlib,io,json,sys,base64
import numpy as np
from PIL import Image
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from browser import abrir,sync_playwright
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('archivo',type=Path)
parser.add_argument('salida',type=Path)
parser.add_argument('--eco',action='store_true')
parser.add_argument('--anterior',action='store_true')
parser.add_argument('--segundos',nargs='+',type=float,default=[33,45,54,58,59.5,60,61,62,64,69,75,79])
args=parser.parse_args()
args.salida.mkdir(parents=True,exist_ok=True)
fallos=[]
def parametros(fila):
    imagenes={}
    for k,toma in fila.pop('png').items():
        cruda=base64.b64decode(toma)
        arr=np.array(Image.open(io.BytesIO(cruda)).convert('RGB')).astype('int16')
        imagenes[k]=arr
        (args.salida/('%04d_%s.png'%(fila['pasos'],k))).write_bytes(cruda)
    x,y=fila['actores']['elvira']['centro'][:2]
    ancho,alto=fila['ancho'],fila['alto']
    m=min(ancho/960,alto/540)
    lx=max(0,round(x-65*m));rx=min(ancho,round(x+65*m))
    ty=max(0,round(y-36*m));by=min(alto,round(y+43*m))
    fila['ventana']=[lx,ty,rx,by]
    for k in ('A','B'):
        dif=(imagenes['sinContacto']-imagenes[k]).mean(axis=2)
        r=dif[ty:by,lx:rx]
        fila[k]={'pixeles':int((r>=6).sum()),'max':float(r.max()),'suma':float(r.sum())}
    fila['alterados']=int((np.abs(imagenes['A']-imagenes['B']).max(axis=2)>1).sum())
    print(round(fila['reloj'],2),round(fila['s'],2),fila['A']['pixeles'],fila['B']['pixeles'],fila['alterados'],flush=True)
    return fila

informe=dict(html=hashlib.sha256(args.archivo.read_bytes()).hexdigest(),eco=args.eco,
    metodo='Tres presentaciones del mismo cuadro en WebGL. Se mide la caída media RGB de seis niveles o más dentro de una ventana centrada en los pies de Elvira. A y B se comparan con la presentación sin oclusión de contacto.',capturas=[])
with sync_playwright() as pw:
 b,p=abrir(pw,960,540,'?qa=1&sinMSAA'+('&ahorro'if args.eco else ''),str(args.archivo.resolve()))
 p.set_default_timeout(340000)
 p.on('pageerror',lambda e:fallos.append(str(e)))
 p.on('console',lambda msg:fallos.append(msg.text) if msg.type=='error' else None)
 try:
    p.wait_for_selector('#load',state='hidden')
    p.evaluate((base.parent/'reproducir.js').read_text(encoding='utf-8'),{'kind':'ruta','sombras':True,'scale':1})
    informe['escena']=p.evaluate((base/'sombra.js').read_text(encoding='utf-8'))
    informe['navegador']=b.version
    print(informe['escena'],flush=True)
    for t in args.segundos:
        informe['capturas'].append(parametros(p.evaluate('n=>leerSombras(n)',round(60*t))))
        informe['errores']=fallos
        (args.salida/'contacto.json').write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    assert not fallos,fallos
    if not args.anterior:
        assert all(m[1]==-2 for m in informe['escena']['capas'])
        assert all(fila['B']['pixeles']>24 and fila['B']['pixeles']>=fila['A']['pixeles']-3 for fila in informe['capturas'])
 finally:b.close()
