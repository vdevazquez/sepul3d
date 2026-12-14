"""Comprueba control de velocidad, tres fondos y los dos anchos del visor."""
from pathlib import Path
import os,json,hashlib,mimetypes
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
base=D.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
datos={'pagina':sha(D/'Contraste.html'),'pruebas':[],'errores':[]}
def servir(q):
 p=base/urlparse(q.request.url).path.lstrip('/')
 if p.resolve().is_relative_to(base)and p.is_file():q.fulfill(path=p,content_type=mimetypes.guess_type(p.name)[0])
 else:q.abort()
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--disable-dev-shm-usage'],headless=True)
 p=b.new_page(viewport={'width':1180,'height':990})
 p.route('**/*',servir)
 p.on('pageerror',lambda x:datos['errores'].append(str(x)))
 p.goto('http://127.0.0.1:8397/'+str((D/'Contraste.html').relative_to(base)))
 assert p.locator('svg').count()==2
 p.screenshot(path=str(D/'Contraste.jpg'),full_page=True,quality=95)
 datos['captura']=sha(D/'Contraste.jpg')
 for w in [1180,390]:
  p.set_viewport_size({'width':w,'height':930})
  for fondo in ['2025','2023','0']:
   p.locator('[data-foto="'+fondo+'"]').click()
   zon=p.locator('input')
   for vel in (0,15,30):
    zon.fill(str(vel))
    a=p.evaluate("""()=>({vel:document.querySelector('output').textContent,marcas:Array.from(document.querySelectorAll('.marca'),e=>e.textContent),ancho:document.body.scrollWidth,fotos:document.querySelectorAll('svg image').length,puntos:document.querySelectorAll('svg circle').length})""")
    a['fondo']=fondo
    assert a['vel']==str(vel)+' km/h' and a['ancho']<=w and a['puntos']==174 and a['fotos']==(0 if fondo=='0' else 2)
    datos['pruebas'].append(a)
 b.close()
 assert not datos['errores']
 (D/'Verificacion.json').write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n')
 print(len(datos['pruebas']),'controles')
