"""Revisión del comparador en navegador aislado, sin red ni servidor."""
from pathlib import Path
import hashlib, json, shutil, re
from urllib.parse import urlparse,unquote
from playwright.sync_api import sync_playwright
carpeta=Path(__file__).parent.resolve()
raiz=carpeta.parents[2]
doc=carpeta/'Contraste.html'
for ruta in re.findall('(?:src|href)="(.*?)"',doc.read_text(encoding='utf-8')):
    if not ruta.startswith(('https://','http://','#')):assert (carpeta/ruta).is_file()
def local(route):
    url=urlparse(route.request.url)
    if url.path=='/favicon.ico':return route.fulfill(status=204)
    recurso=(raiz/unquote(url.path).lstrip('/')).resolve()
    if url.hostname!='cuaderno.invalid' or not recurso.is_relative_to(raiz)or not recurso.is_file():return route.abort()
    route.fulfill(path=recurso)
def probar(b,w,h):
    movil=w<500
    p=b.new_page(viewport=dict(width=w,height=h),has_touch=movil)
    errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    p.on('requestfailed',lambda r:errores.append(str(r.url)))
    p.route('**/*',local)
    p.goto('https://cuaderno.invalid/Arte/Referencias/Optica551/Contraste.html')
    pares=p.locator('#parejas button')
    assert pares.count()==3
    for i,boton in enumerate(pares.all()):
        boton.click()
        p.evaluate('async()=>await Promise.all([...document.images].map(im=>im.decode()))')
        assert p.evaluate('[...document.images].every(im=>im.naturalWidth===1280 && im.naturalHeight===721)')
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if not movil and i==0:p.screenshot(path=str(carpeta/'Comparador.png'),full_page=True)
        barra=p.locator('#barra')
        p.locator('#izq').click(); assert barra.input_value()=='100'
        p.locator('#der').click(); assert barra.input_value()=='0'
        barra.press('ArrowRight'); assert barra.input_value()=='1'
        pantalla=p.locator('#vista')
        pantalla.scroll_into_view_if_needed()
        bbox=pantalla.bounding_box()
        xy=[bbox['x']+bbox['width']*.55,bbox['y']+bbox['height']*.65]
        if movil:p.touchscreen.tap(*xy)
        else:p.mouse.click(*xy)
        assert abs(int(barra.input_value())-55)<=1
    pares.first.click()
    n=p.locator('#enfoque option').count()
    for i in range(n):
        p.select_option('#enfoque',str(i))
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    k=p.locator('#marcas option').count()-2
    assert (n,k)==(8,23)
    for i in range(k):
        p.select_option('#marcas',str(i))
        assert p.locator('#datos circle').count()==1
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    p.select_option('#marcas','-1')
    assert p.locator('#datos circle').count()==23
    if not movil:
        p.select_option('#enfoque','1')
        p.locator('#barra').press('Home')
        p.screenshot(path=str(carpeta/'Marcas.png'),full_page=True)
    p.select_option('#marcas','-2')
    assert p.locator('#datos circle').count()==0
    p.close()
    assert not errores,errores
    return dict(ancho=w,alto=h,vistas=3,zonas=n,puntos=k,toque_simulado=movil,teclado=True,errores=errores)
with sync_playwright()as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    salida=dict(motor='Chromium '+b.version,metodo='Playwright, todas las rutas interceptadas desde archivos locales.',
          html_sha256=hashlib.sha256(doc.read_bytes()).hexdigest(),
          vistas=[probar(b,w,h)for w,h in [(1440,1080),(390,844)]])
    b.close()
(carpeta/'Prueba.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(salida)
