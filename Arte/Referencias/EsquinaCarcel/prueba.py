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
    url='https://cuaderno.invalid/Arte/Referencias/EsquinaCarcel/Contraste.html'
    p.goto(url)
    pares=p.locator('#camaras button')
    assert pares.count()==8
    archivos=set()
    def revisar():
        p.evaluate('async()=>await Promise.all([...document.images].map(im=>im.decode()))')
        assert p.evaluate('[...document.images].every(im=>im.naturalWidth>300&&im.naturalHeight>150)')
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        archivos.update(p.evaluate('[...document.images].map(im=>im.getAttribute("src"))'))
    for i,boton in enumerate(pares.all()):
        boton.click()
        revisar()
        if not movil and i==0:p.screenshot(path=str(carpeta/'Comparador.png'),full_page=True)
        barra=p.locator('#barra')
        p.locator('#anterior').click(); assert barra.input_value()=='100'
        p.locator('#siguiente').click(); assert barra.input_value()=='0'
        barra.press('ArrowRight'); assert barra.input_value()=='1'
        pantalla=p.locator('#marco')
        pantalla.scroll_into_view_if_needed()
        bbox=pantalla.bounding_box()
        xy=[bbox['x']+bbox['width']*.55,bbox['y']+bbox['height']*.43]
        if movil:p.touchscreen.tap(*xy)
        else:
            p.mouse.move(xy[0]*.97,xy[1])
            p.mouse.down()
            p.mouse.move(*xy)
            p.mouse.up()
        assert abs(int(barra.input_value())-55)<=1
        p.locator('#centro').click();assert barra.input_value()=='50'
        original=p.locator('#op2').input_value()
        p.locator('#cambiar').click(); assert p.locator('#op1').input_value()==original
        for op in p.locator('#op1 option').all():
            p.select_option('#op1',op.get_attribute('value'))
            revisar()
        assert p.locator('#plan').is_visible()==(i==4)
        if i!=4:continue
        p.select_option('#op1','K')
        p.select_option('#op2','F')
        for modo in range(5):
            p.select_option('#ver',str(modo))
            revisar()
            if modo==0:assert p.locator('#datos *').count()==0
            else:assert p.locator('#datos polygon').count()==2
            if modo==2:assert p.locator('#datos rect').count()>30
            if modo in [3,4]:assert p.locator('#datos circle').count()==615
        p.locator('#eco').press('Home'); assert p.locator('#eco').input_value()=='0'
        p.locator('#eco').press('End'); assert p.locator('#eco').input_value()=='612'
        p.locator('#anormal').click()
        assert p.evaluate('Number(document.querySelector("#eco").value)===mas')
        assert '122,9 cm' in p.inner_text('#coord')
        if not movil:p.screenshot(path=str(carpeta/'Retornos.png'),full_page=True)
    p.goto(url+'?prueba=1#Cenital')
    revisar()
    assert p.locator('#plan').is_visible()
    p.close()
    assert not errores,errores
    renders=list((carpeta/'Vistas').glob('*.png'))
    assert len(archivos)==len(renders)+3 and all(('Vistas/'+rd.name)in archivos for rd in renders)
    return dict(ancho=w,alto=h,vistas=8,imagenes=len(archivos),estados_planta=5,retornos=613,toque_simulado=movil,teclado=True,errores=errores)
with sync_playwright()as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    salida=dict(motor='Chromium '+b.version,metodo='Playwright, todas las rutas interceptadas desde archivos locales.',
          html_sha256=hashlib.sha256(doc.read_bytes()).hexdigest(),
          vistas=[probar(b,w,h)for w,h in [(1440,1080),(390,844)]])
    b.close()
(carpeta/'Prueba.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(salida)
