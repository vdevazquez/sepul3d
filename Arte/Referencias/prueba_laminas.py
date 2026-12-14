from playwright.sync_api import sync_playwright
from pathlib import Path
import json
import re,hashlib,csv,shutil,sys
from urllib.parse import unquote,urlparse
r=Path(__file__).parent.resolve()
capturar='--sin-capturas' not in sys.argv
html=(r/'Laminas.html').read_text(encoding='utf8')
catalogo=list(csv.DictReader((r/'Fotografias.csv').open(encoding='utf-8-sig'),delimiter=';'))
for f in catalogo:
    imagen=r/f['archivo']
    assert hashlib.sha256(imagen.read_bytes()).hexdigest()==f['sha256']
    assert 'src="'+f['archivo']+'"' in html
for path in re.findall('(?:href|src)="(.*?)"',html):
    if not path.startswith(('https://','http://','#')):assert (r/path).is_file(),path
def local(route):
    # Captura todas las solicitudes en memoria. No hay servidor ni conexión a red.
    url=urlparse(route.request.url)
    ruta=(r.parent.parent/unquote(url.path).lstrip('/')).resolve()
    if url.hostname!='cuaderno.invalid' or not ruta.is_relative_to(r.parent.parent) or not ruta.is_file():
        route.abort()
        return
    route.fulfill(path=ruta)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=[
    '--disable-gpu','--disable-dev-shm-usage','--renderer-process-limit=1','--disable-background-networking'])
 datos={}
 for w,h in [(1440,1080),(390,844)]:
    p=b.new_page(viewport=dict(width=w,height=h));errores=[]
    p.on('pageerror',lambda e: errores.append(str(e)))
    p.route('**/*',local)
    p.goto('https://cuaderno.invalid/Arte/Referencias/Laminas.html')
    p.evaluate("()=>document.querySelectorAll('img').forEach(im=>im.loading='eager')")
    p.wait_for_function("[...document.images].every(im=>im.complete && im.naturalWidth>0)")
    for url in p.locator('nav a').evaluate_all("aa=>aa.map(a=>a.hash)"):
        p.locator(f'nav a[href="{url}"]').click()
        assert p.evaluate('location.hash')==url
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if w==1440 and capturar:
        for id,archivo in [('museo','Cuaderno'),('salvador','Cuaderno_Salvador'),('trigo','Cuaderno_Trigo'),('galeria','Cuaderno_Soportales'),('cruce','Cuaderno_Cruce'),('moviles','Cuaderno_Moviles')]:
            p.locator(f'nav a[href="#{id}"]').click()
            p.screenshot(path=str(r/'Capturas'/(archivo+'.png')))
    imagenes=p.locator('img').count()
    enlaces=p.locator('nav a').count()
    assert imagenes>=70 and enlaces==14
    p.locator('a[href="Sur18/Comparar.html"]').click()
    p.wait_for_url('**/Sur18/Comparar.html')
    p.wait_for_function("[...document.images].every(im=>im.complete && im.naturalWidth>0)")
    p.locator('#marcas').click()
    assert p.locator('#hitos').is_visible()
    medidas=p.locator('#hitos circle').count()
    assert medidas==45 and p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.goto('https://cuaderno.invalid/Arte/Referencias/Cubiertas.html')
    controles=p.locator('svg circle').count()
    valores=json.loads((r/'Control_cubiertas.json').read_text(encoding="utf-8"))
    assert controles==sum(obj['total']['observaciones'] for obj in valores.values())
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if w==1440 and capturar:p.screenshot(path=str(r/'Capturas'/'Control_cubiertas.png'),full_page=True)
    assert not errores
    datos[w]=dict(enlaces=enlaces,imagenes=imagenes,retornos=controles,marcas_soportal=medidas,errores=errores)
    p.close()
 datos["motor"]=b.version
 datos["metodo"]="Playwright sirve todos los archivos desde disco mediante rutas interceptadas. Sin red ni servidor."
 datos["fotos_verificadas_sha256"]=len(catalogo)
 (r/"prueba_laminas.json").write_text(json.dumps(datos,ensure_ascii=False,indent=2),encoding="utf-8")
 print(datos)
 b.close()
