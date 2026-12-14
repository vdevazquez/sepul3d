"""Vistas de revisión de la capa de vuelo sobre un recorte del suelo del juego."""
import base64,json,os,subprocess,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
salida=d/'Capturas'
salida.mkdir(exist_ok=True)
casos={
 'aparcamientos':['P23-V02',343,6.72,1.72,.44,9.25],
 'perfil':['P23-V03',119,4.14,.86,.73,15.3],
 'rueda':['P23-V01',304,2.84,.49,.43,10.75],
 'barbacana':['P23-C04',164,8.35,1.75,2.86,14],
 'ramilla':['P23-C04',175,3.94,3.33,4.06,10],
 'jardin':['P23-C06',85,13.2,2.5,4.48,9.5],
 'subida':['P23-C11',115,11.38,1.67,4.66,10.5],
 'sombra':['P23-C08',32,8.94,1.72,2.37,10],
}
with tempfile.TemporaryDirectory() as scratch,sync_playwright() as pw:
 js=Path(scratch)/'escena.js'
 subprocess.run(['node',d/'escena.mjs',js],check=True)
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':int(os.environ.get('ANCHO',1280)),'height':int(os.environ.get('ALTO',720))})
 page.set_default_timeout(120000)
 errores=[]
 page.on('pageerror',lambda e: errores.append(str(e)))
 page.set_content('<style>body{margin:0}</style>')
 page.add_script_tag(path=str(js))
 assert not errores,errores
 
 page.wait_for_function('()=>preparado()')
 info={}
 for caso in sys.argv[1:] or casos:
  q=casos[caso]
  datos=page.evaluate('q=>encuadrar(q)',q)
  (salida/(caso+'.jpg')).write_bytes(base64.b64decode(datos['imagen'].split(',')[1]))
  info[caso]={'origen':q[0],'azimut_deg':q[1],'distanciaXY_m':q[2],'alturaCamara_m':q[3],'alturaObjetivo_m':q[4],'horaSolar':q[5],'render':datos['dibujo']}
  print(caso,datos['dibujo'],flush=True)
 assert not errores,errores
 if not sys.argv[1:]:
  (salida/'capturas.json').write_text(json.dumps({'chromium':browser.version,'vista':page.viewport_size,'vistas':info,'errores':errores},indent=2,ensure_ascii=False)+'\n')
 browser.close()
