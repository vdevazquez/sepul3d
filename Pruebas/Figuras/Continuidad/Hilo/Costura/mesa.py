from pathlib import Path
from tempfile import TemporaryDirectory
import sys,base64,subprocess,json,hashlib,os
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[3]))
from browser import abrir,sync_playwright
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
out=D/os.environ.get('SALIDA','Mesa')
out.mkdir(exist_ok=True)
q={'figuras':sha(Path(os.environ.get('FIGURAS','/tmp/figurasRemiendo.js'))),'ensayo':sha(D/'mesa.js'),'medidas':[],'errores':[]}
with TemporaryDirectory()as carpeta,sync_playwright()as pw:
 ruta=Path(carpeta)/'Taller.html'
 subprocess.run(['node',str(D/'banco.mjs'),str(ruta)],check=True)
 b,p=abrir(pw,1280,720,game=ruta)
 p.on('pageerror',lambda e:q['errores'].append(str(e)))
 for nombre in os.environ.get('CASOS','detalle,perfil,sombra,carga,lomo').split(','):
  prev=None
  for caso in ('antes','despues'):
   a=p.evaluate('x=>costura(...x)',[nombre,caso=='despues'])
   f=out/(nombre+'_'+caso+'.jpg')
   f.write_bytes(base64.b64decode(a.pop('foto')))
   a.update(archivo=f.name,sha256=sha(f))
   print(f.name,a['tri'],a['dibujo'],flush=True)
   if prev:
    assert prev['matriz']==a['matriz']
    assert a['dibujo']==prev['dibujo']+1
   prev=a
   q['medidas'].append(a)
  (out/'Registro.json').write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n')
 b.close()
 assert not q['errores']
