"""Comprueba la lectura desde disco y las vistas adaptables en Chromium."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from urllib.parse import urlparse,unquote
import json,re,hashlib,shutil
r=Path(__file__).parent.resolve()
html=(r/'Terraza.html').read_text(encoding='utf-8')
for ref in re.findall('(?:href|src)="(.*?)"',html):
    if not ref.startswith(('https://','http://','#')):assert (r/ref).is_file(),ref
def local(route):
    url=urlparse(route.request.url)
    ruta=(r/unquote(url.path).lstrip('/')).resolve()
    if url.hostname!='terraza.invalid' or not ruta.is_relative_to(r) or not ruta.is_file():
        route.abort()
        return
    route.fulfill(path=ruta)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'))
 datos=dict(motor=b.version,metodo='Rutas locales de Playwright. Sin red ni servidor.')
 for w,h in [(1440,1000),(390,844)]:
    p=b.new_page(viewport=dict(width=w,height=h))
    errores=[]
    p.on('pageerror',lambda e: errores.append(str(e)))
    p.route('**/*',local)
    p.goto('https://terraza.invalid/Terraza.html')
    p.wait_for_function("document.getElementById('foto').complete")
    assert p.locator('#centros g').count()==4 and p.locator('#bancos polygon').count()==2
    for j in range(4):
        p.locator(f'[data-l="{j}"]').click()
        assert p.locator('#centros g').nth(j).get_attribute('aria-current')=='true'
        assert 'L'+str(j+1)in p.locator('#ficha').inner_text()
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.locator('[data-l="0"]').click()
    for i,archivo in [(1,'Sin_lonas'),(2,'Estudio'),(0,'Septiembre')]:
        p.locator(f'[data-v="{i}"]').click()
        p.wait_for_function("document.getElementById('foto').complete && document.getElementById('foto').naturalWidth===1440")
        assert p.locator('#foto').get_attribute('src')==archivo+'.png'
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.evaluate("window.scrollTo(0,0)")
    if w==1440:p.screenshot(path=str(r/'Comparacion.png'),full_page=True)
    assert not errores
    datos[w]=dict(vistas=3,lona_y_banco=4,errores=errores)
    p.close()
 datos['sha256']={name:hashlib.sha256((r/name).read_bytes()).hexdigest()for name in ['Terraza.html','Septiembre.png','Sin_lonas.png','Estudio.png']}
 (r/'prueba_terraza.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(datos)
 b.close()
