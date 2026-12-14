"""Recorre el Trigo con un teclado de prueba dentro de Jugar.html.

Conservar la secuencia de cuadros. Al retomar, la verificación vuelve a
simular todos los pasos y compara las últimas imágenes antes de añadir más.
No mide FPS. El tiempo físico se integra a 60 Hz en ambos casos.
"""
import base64,hashlib,json,sys,time,zipfile,tempfile,io,argparse
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent))
from browser import abrir,sync_playwright
def firma(b):return hashlib.sha256(b).hexdigest()

def extraer(ruta):
 if ruta.suffix.lower()=='.zip':
    with zipfile.ZipFile(ruta)as z:return z.read('Jugar.html')
 return ruta.read_bytes()

def tomar(pw,ruta,carpeta,cfg,demo=False):
 carpeta.mkdir(exist_ok=True,parents=True)
 html=extraer(ruta)
 js=(base/'caminar.js').read_text(encoding='utf-8')
 fallos=[]
 with tempfile.TemporaryDirectory() as t:
   archivo=Path(t)/'Jugar.html'
   archivo.write_bytes(html)
   b,p=abrir(pw,cfg['ancho'],cfg['alto'],'?qa=1&inicio=1&sinMSAA',str(archivo))
   p.set_default_timeout(240000)
   p.on('pageerror',lambda e:fallos.append(str(e)))
   p.on('console',lambda msg:fallos.append(msg.text) if msg.type=='error' else None)
   try:
    p.wait_for_selector('#load',state='hidden')
    ajustes=p.evaluate(js,cfg)
    info={'juego':firma(html),'guion':cfg,'metodo':firma(js.encode()),'entorno':b.version,'ajustes':ajustes}
    registro=carpeta/'Inicio.json'
    if registro.exists():assert info==json.loads(registro.read_text())
    registro.write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
    print(carpeta.name,info['juego'],ajustes,flush=True)
    total=ajustes['n']
    assert [cfg['ancho'],cfg['alto']]==ajustes['resolucion'] and total==int(total)
    muestras=sorted(carpeta.glob('f????.jpg')) if not demo else []
    assert all(f.name==f'f{i:04}.jpg'for i,f in enumerate(muestras))
    pasos=[]
    h=hashlib.sha256()
    inicio=time.monotonic()
    for i in range(total):
        render=i>=len(muestras)-4
        if demo:render=i in [0,38,86,118,148,191,206,222,239,252,282,308,348,384,410]
        a=p.evaluate('pintar=>avanzarToma(pintar)',render)
        f=carpeta/(('v' if demo else 'f')+f'{i:04}.jpg')
        if render:
            raw=base64.b64decode(a.pop('jpg'))
            assert Image.open(io.BytesIO(raw)).size==tuple(ajustes['resolucion'])
            if f.exists():assert f.read_bytes()==raw,('Discontinuidad',f)
            else:
                temporal=f.with_suffix('.tmp')
                temporal.write_bytes(raw)
                temporal.replace(f)
        if not demo or render:
            raw=f.read_bytes()
            h.update(raw)
            a['jpeg']=firma(raw)
        pasos.append(a)
        assert abs(a['t']-(i+1)/cfg['cuadros_s'])<1e-5
        if i%30==0:
            print(carpeta.name,i+1,total,round(time.monotonic()-inicio,1),flush=True)
        if fallos:raise RuntimeError(fallos)
    v={'inicio':info,'firmasConcatenadas':h.hexdigest(),'errores':fallos,
        'duracion_s':pasos[-1]['t'],'velocidadMaxima_m_s':max(m['v']for m in pasos),'fotogramas':pasos}
    (carpeta/('Catas.json' if demo else 'Registro.json')).write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n')
    print(carpeta.name,'Fin',h.hexdigest(),flush=True)
   finally:
    b.close()
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('ejecutable',type=Path)
 a.add_argument('salida',type=Path)
 a.add_argument('--guion',type=Path,default=base/'Trigo.json')
 a.add_argument('--catas',action='store_true')
 args=a.parse_args()
 with sync_playwright() as pw:
    tomar(pw,args.ejecutable,args.salida,json.loads(args.guion.read_text()),args.catas)
