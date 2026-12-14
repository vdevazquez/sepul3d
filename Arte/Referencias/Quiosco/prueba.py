"""Revisión de las 51 secciones y cuatro tomas sin red ni servidor."""
from pathlib import Path
from tempfile import gettempdir
import re,json,hashlib,shutil
from urllib.parse import urlparse,unquote
from playwright.sync_api import sync_playwright
aqui=Path(__file__).resolve().parent
raiz=aqui.parents[2]
doc=aqui/'Comparar.html'
control=json.loads((aqui/'Marcha.json').read_text(encoding='utf-8'))
AJ=json.loads((aqui/'Ajuste.json').read_text(encoding='utf-8'))
cv=json.loads((aqui/'Comprobacion.json').read_text(encoding='utf-8'))
sha=lambda r:hashlib.sha256(r.read_bytes()).hexdigest()
assert control['datos_sha256']==cv['sha256_Ajuste']==sha(aqui/'Ajuste.json')
assert len(AJ['secciones'])==51
for nombre in ['transversal','longitudinal_y_cruce']:
    prueba=control[nombre]
    assert prueba['pruebas']==prueba['objetivos']
    assert not any(prueba[k]for k in ['retrocesos','invasiones','choques_camara','escalera','sin_avance'])
for ruta in re.findall(r'(?:src|href)="(.*?)"',doc.read_text(encoding='utf-8')):
    if not ruta.startswith(('https://','http://','#')):assert (aqui/ruta).is_file(),ruta
def local(route):
    url=urlparse(route.request.url)
    if url.path=='/favicon.ico':return route.fulfill(status=204)
    recurso=(raiz/unquote(url.path).lstrip('/')).resolve()
    if url.hostname!='cuaderno.invalid' or not recurso.is_relative_to(raiz)or not recurso.is_file():return route.abort()
    route.fulfill(path=recurso)
def validar(b,ancho,alto):
    movil=ancho<500
    p=b.new_page(viewport=dict(width=ancho,height=alto),has_touch=movil)
    errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    p.on('requestfailed',lambda r:errores.append(str(r.url)))
    p.route('**/*',local)
    p.goto('https://cuaderno.invalid/Arte/Referencias/Quiosco/Comparar.html')
    def limites():
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert p.evaluate("!document.querySelector('main').innerText.match(/undefined|NaN/)")
        p.evaluate('document.getElementById("render").decode()')
    limites()
    if ancho==1440:p.screenshot(path=str(aqui/'Comparador.png'),full_page=True)
    if movil:p.screenshot(path=str(Path(gettempdir())/'sepulveda_quiosco_movil.png'),full_page=True)
    assert p.inner_text('#dif')=='+53,2 cm'
    assert p.inner_text('#caminos')=='126 de 126'
    assert p.locator('#planta circle').count()==len(AJ['laser']['celdas_decimetros_uv_cuenta'])+2
    assert p.locator('#perfil polyline').count()==18
    p.locator('#ecos').click();assert p.locator('#planta circle').count()==2
    p.locator('#rango').click();assert p.locator('#perfil polyline').count()==2
    p.locator('#ecos').click();p.locator('#rango').click()
    slider=p.locator('#tramo')
    slider.press('Home');assert slider.input_value()=='0'
    p.locator('#anterior').click();assert slider.input_value()=='0'
    p.locator('#siguiente').click();assert slider.input_value()=='1'
    slider.press('End');assert slider.input_value()=='50'
    for i in range(51):
        p.evaluate('i=>actualizar(i)',i)
        assert p.locator('#tramo').input_value()==str(i)
        v=AJ['secciones'][i]
        valor=p.inner_text('#dif')
        assert abs(float(valor.split()[0].replace(',','.'))/100-v['dz_pie'])<.00051
        assert p.locator('#perfil polyline').count()==18
        limites()
    graf=p.locator('#planta')
    graf.scroll_into_view_if_needed()
    caja=graf.bounding_box()
    pos=[caja['x']+caja['width']*(25+32*3.7)/408,caja['y']+caja['height']*(28+32*3.7)/350]
    if movil:p.touchscreen.tap(*pos)
    else:p.mouse.click(*pos)
    assert abs(int(slider.input_value())-25)<=1
    botones=p.locator('[data-vista]')
    vistas={}
    for b0 in botones.all():
        b0.click()
        limites()
        img=p.locator('#render')
        r=img.get_attribute('src')
        assert b0.get_attribute('aria-pressed')=='true'and r==b0.get_attribute('data-vista')+'.png'
        assert img.evaluate('e=>e.naturalWidth')>=1200
        vistas[r]=sha(aqui/r)
    assert len(vistas)==4
    p.locator('summary').click();limites()
    p.close()
    assert not errores,errores
    return dict(ancho=ancho,alto=alto,vistas=4,perfiles=51,seleccion_por_planta=True,teclado=True,toque=movil,errores=errores),vistas
with sync_playwright()as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    ensayos=[validar(b,x,y)for x,y in [(1440,1080),(1024,768),(390,844)]]
    assert all(q[1]==ensayos[0][1]for q in ensayos)
    registro=dict(motor='Chromium '+b.version,metodo='Playwright local, todas las rutas interceptadas.',
         html_sha256=sha(doc),datos_sha256=sha(aqui/'secciones.js'),archivos_sha256=ensayos[0][1],ensayos=[q[0]for q in ensayos])
    b.close()
(aqui/'Prueba.json').write_text(json.dumps(registro,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(registro)
