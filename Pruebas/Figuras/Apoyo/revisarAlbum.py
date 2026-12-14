"""Verifica los enlaces locales del álbum y el selector de cada cuadro."""
from pathlib import Path
import json,mimetypes,os
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
fotos=D/'Partida'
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
    p.goto('http://127.0.0.1:8397/Partida/Ver.html',timeout=120000)
    assert p.locator('#control').is_visible()
    p.locator('#pies').click()
    assert p.locator('.punto').count()==2
    p.locator('#control').click()
    assert p.locator('#estado').text_content()=='Antes del ajuste'
    p.keyboard.press('ArrowRight')
    assert not p.locator('#control').is_visible()
    datos={'chromium':b.version,'errores':errores,'vistas':[]}
    for W,H in [(1366,884),(390,844)]:
        p.set_viewport_size(dict(width=W,height=H))
        n=nc=0
        for boton in p.locator('#secciones button').all():
            boton.click()
            for v in p.locator('#pasos button').all():
                v.click()
                n+=1
                assert p.evaluate("async()=>{await q('foto').decode();return q('foto').naturalWidth===1280&&q('foto').naturalHeight===720}")
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                if p.locator('#control').is_visible():
                    p.locator('#control').click()
                    assert p.evaluate("async()=>{await q('foto').decode();return q('foto').naturalWidth===1280}")
                    nc+=1
        assert n==29 and nc==2
        datos['vistas'].append({'ancho':W,'alto':H,'fotos':n,'controles':nc})
    assert not errores
    assert len(servido)==32,(len(servido),sorted(servido))
    print(datos)
    (fotos/'album.json').write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    b.close()
