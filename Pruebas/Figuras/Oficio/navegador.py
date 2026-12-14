"""Verificación local del control visual e inspección de sus tres fuentes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
import json,mimetypes,os
d=Path(__file__).resolve().parent
def abrir(r):
    ruta=d/urlparse(r.request.url).path.lstrip('/')
    if d not in ruta.resolve().parents or not ruta.is_file():r.abort();return
    r.fulfill(path=ruta,content_type=mimetypes.guess_type(ruta.name)[0])
with sync_playwright() as pw:
    chrome=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True)
    page=chrome.new_page(viewport={'width':1380,'height':920},locale='es-ES')
    err=[]
    page.on('pageerror',lambda e:err.append(str(e)))
    page.route('**/*',abrir);page.goto('http://127.0.0.1:8397/Comparar.html')
    sel=page.locator('#caso')
    page.locator('#next').click();assert sel.input_value()=='rostro'
    page.locator('#prev').click();assert sel.input_value()=='espalda'
    ids=page.locator('option').evaluate_all('e=>e.map(o=>o.value)')
    assert len(ids)==12
    fuentes=0
    for imagen in ids:
        sel.select_option(imagen)
        page.locator('#ab').click()
        page.evaluate('()=>Promise.all([document.querySelector("#base").decode(),document.querySelector("#acabado").decode()])')
        assert page.locator('#base').get_attribute('src')=='A/'+imagen+'.jpg'
        assert page.locator('#acabado').get_attribute('src')=='B/'+imagen+'.jpg'
        fuentes+=2
        if page.locator('#cb').is_enabled():
            page.locator('#cb').click()
            page.evaluate('()=>document.querySelector("#base").decode()')
            assert page.locator('#base').get_attribute('src')=='C/'+imagen+'.jpg'
            fuentes+=1
    assert fuentes==31
    page.locator('#ab').click();sel.select_option('rostro')
    page.locator('#mezcla').press('Home');assert page.locator('#izq').is_hidden()
    page.locator('#mezcla').press('End');assert page.locator('#der').is_hidden()
    page.evaluate('()=>{const v=document.querySelector("#mezcla");v.value=55;v.dispatchEvent(new Event("input"));v.blur()}')
    assert page.evaluate('()=>document.querySelector("#caja").style.getPropertyValue("--div")')=='55%'
    assert page.evaluate('()=>[...document.querySelectorAll("img")].every(i=>i.naturalWidth===1080)')
    page.screenshot(path=d/'Revision.png',full_page=True)
    page.set_viewport_size(dict(width=390,height=844))
    for caso in ids:
        sel.select_option(caso)
        assert page.evaluate('document.body.scrollWidth <= innerWidth')
    assert not err
    (d/'navegador.json').write_text(json.dumps({'chromium':chrome.version,'casos':ids,'comparables':fuentes,
        'fases':5,'errores':err,'anchos':[1380,390]},ensure_ascii=False,indent=2)+'\n')
    chrome.close()
    print('Comparador local superado. 31 vistas, 5 fases, 2 anchos.')
