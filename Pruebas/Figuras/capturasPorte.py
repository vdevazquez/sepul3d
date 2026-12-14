"""Capturas del módulo real de escena sobre las posiciones de partida 05 y 06."""
import base64,json,os,subprocess,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
salida=d/'Porte'
salida.mkdir(exist_ok=True)
casos=sys.argv[1:] or ['cargarS1','cargarS2','descargarS1','descargarS2']
with tempfile.TemporaryDirectory() as scratch,sync_playwright() as pw:
 js=Path(scratch)/'escenaPorte.js'
 subprocess.run(['node',d/'escenaPorte.mjs',js],check=True)
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':int(os.environ.get('ANCHO',1280)),'height':int(os.environ.get('ALTO',720))})
 page.set_default_timeout(120000)
 errores=[]
 page.on('pageerror',lambda e: errores.append(str(e)))
 page.set_content('<canvas id="view"></canvas><div id="labels"></div>')
 page.add_script_tag(path=str(js))
 assert not errores,errores
 info={}
 for caso in casos:
  carga=caso.startswith('cargar')
  origen='05' if carga else '06'
  copia=json.loads(next((d.parent/'Mision'/'Partidas').glob(origen+'*json')).read_text())
  n=int(caso[-1])
  copia['s']['sacos']['S'+str(n)]='corral' if carga else 'mula'
  copia['s']['sacos']['S'+str(3-n)]=('corral' if n==1 else 'mula') if carga else ('mula' if n==1 else 'horno')
  ms=page.evaluate('p=>iniciar(...p)',[copia,n,carga])
  fases={'toma':ms['toma'],'eleva':ms['toma']+.405,'camina':(ms['llegada']+ms['salida'])*.5,'deja':ms['deja'],'retira':ms['deja']+.6}
  info[caso]=fases
  for nombre,t in fases.items():
   datos=page.evaluate('t=>instante(t)',t)
   (salida/(caso+'_'+nombre+'.jpg')).write_bytes(base64.b64decode(datos.split(',')[1]))
  print(caso,ms,flush=True)
 assert not errores,errores
 if not sys.argv[1:]:
  (salida/'capturas.json').write_text(json.dumps({'chromium':browser.version,'t':info,'errores':errores},indent=2,ensure_ascii=False)+'\n')
 browser.close()
