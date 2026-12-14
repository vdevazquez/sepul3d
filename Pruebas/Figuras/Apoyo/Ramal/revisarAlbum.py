"""Verifica los enlaces locales del álbum y el selector de cada cuadro."""
from pathlib import Path
import json,mimetypes,os
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
servido=set()
def servir(q):
    nombre=urlparse(q.request.url).path.lstrip('/')
    fichero=(D/nombre).resolve()
    if not fichero.is_relative_to(D) or not fichero.is_file():
        q.abort()
        return
    servido.add(nombre)
    q.fulfill(status=200,content_type=mimetypes.guess_type(fichero)[0] or 'application/octet-stream',body=fichero.read_bytes())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--disable-gpu','--disable-dev-shm-usage','--no-sandbox'])
    p=b.new_page(viewport=dict(width=1366,height=884))
    errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    p.route('**/*',servir)
    p.goto('http://127.0.0.1:8397/Comparar.html',timeout=120000)
    def ver():
        assert p.evaluate("async()=>{const imgs=Array.from(document.images);await Promise.all(imgs.map(o=>o.decode()));return imgs.every(o=>o.naturalWidth===1280&&o.naturalHeight===720)}")
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    ver()
    p.locator('#puntos').click()
    assert p.locator('i:visible').count()==4
    alto=p.locator('main').bounding_box()['height']
    p.screenshot(path=D/'Revision.png',animations='disabled',clip=dict(x=0,y=0,width=1366,height=alto+3))
    p.locator('#puntos').click()
    assert p.locator('i:visible').count()==0
    p.keyboard.press('ArrowRight')
    assert p.locator('#foto').input_value()=='4'
    p.keyboard.press('ArrowLeft')
    assert p.locator('#foto').input_value()=='3'
    datos={'chromium':b.version,'errores':errores,'vistas':[]}
    for W,H in [(1366,884),(390,844)]:
        p.set_viewport_size(dict(width=W,height=H))
        for i in range(10):
            p.locator('#foto').select_option(str(i))
            ver()
            for boton,n in [('actual',1),('previa',1),('doble',2)]:
                p.locator('#'+boton).click()
                assert p.locator('img:visible').count()==n
                ver()
        datos['vistas'].append({'ancho':W,'alto':H,'fotos':20,'pares':10})
    p.locator('a').click()
    p.wait_for_url('**/Planta.svg')
    assert p.locator('svg').count()==1
    assert not errores
    assert len(servido)==22,(len(servido),sorted(servido))
    print(datos)
    (D/'album.json').write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    b.close()
