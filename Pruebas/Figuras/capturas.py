"""Inspección de la galería incrustada. Chromium local, sin acceso a red."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json,sys
D=Path(__file__).resolve().parent
capturas=D/'Capturas'
capturas.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,
        args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1500,'height':910},reduced_motion='reduce')
    errores=[]
    page.on('pageerror',lambda err:errores.append(str(err)))
    page.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=(D/'Galeria.html').read_text(encoding='utf-8')) if r.request.resource_type=='document' else r.abort())
    page.goto('http://127.0.0.1:8397/Galeria.html')
    assert not errores,errores
    ids=page.locator('#caso option').evaluate_all('(elements)=>elements.map(a=>a.value)')
    assert len(ids)==13
    for clave in sys.argv[1:] or ids:
        page.evaluate('key=>window.prueba(key)',clave)
        assert page.locator('#caso').input_value()==clave
        page.screenshot(path=str(capturas/(clave+'.png')))
    page.evaluate("window.prueba('curva')")
    ficha=page.locator('#ficha').inner_text()
    page.locator('#pausa').click()
    page.wait_for_function('antes=>document.getElementById("ficha").innerText!==antes',arg=ficha,timeout=20000)
    page.evaluate("window.prueba('elvira')")
    page.locator('#siguiente').click()
    assert page.locator('#caso').input_value()=='reparto'
    page.locator('#anterior').click()
    assert page.locator('#caso').input_value()=='elvira'
    page.locator('#luz').click()
    assert page.locator('#luz').get_attribute('aria-pressed')=='true'
    for k in ('menos','mas','inicio','pausa','pausa'):
        page.locator('#'+k).click()
    page.mouse.move(600,411)
    page.mouse.down()
    page.mouse.move(766,462,steps=4)
    page.mouse.up()
    page.set_viewport_size(dict(width=390,height=844))
    page.locator('#caso').select_option('mula')
    assert page.evaluate('document.body.scrollWidth <= innerWidth')
    assert not errores,errores
    (D/'navegador.json').write_text(json.dumps(dict(chromium=browser.version,casos=ids,
      escritorio=[1500,910],movil=[390,844],errores=errores,pruebas=['adelante','atrás','luz','zoom','centrar','pausa','arrastre','selector en ancho de móvil','avance sobre la malla LiDAR']),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    browser.close()
