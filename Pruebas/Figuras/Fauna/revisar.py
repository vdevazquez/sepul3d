"""Verifica modos de escucha, selección de tomas y duración sin red."""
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
    if fichero.suffix=='.wav' and q.request.headers.get('range','').startswith('bytes='):
        original=fichero.read_bytes()
        inicio,fin=q.request.headers['range'][6:].split('-')
        i=int(inicio or 0)
        f=min(len(original)-1,int(fin or len(original)-1))
        q.fulfill(status=206,content_type='audio/wav',headers={'Accept-Ranges':'bytes','Content-Range':f'bytes {i}-{f}/{len(original)}'},body=original[i:f+1])
        return
    q.fulfill(status=200,content_type=mimetypes.guess_type(fichero)[0] or 'application/octet-stream',body=fichero.read_bytes())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--mute-audio','--disable-gpu','--disable-dev-shm-usage','--no-sandbox'])
    p=b.new_page(viewport=dict(width=1366,height=884))
    errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    p.route('**/*',servir)
    p.goto('http://127.0.0.1:8397/Escucha.html',timeout=120000)
    p.wait_for_function('pistas.every(o=>o.duration===18&&o.seekable.length>0)')
    p.screenshot(path=D/'Escucha.png',full_page=True,animations='disabled')
    assert p.locator('[data-inicio]').count()==7
    informe={'navegador':b.version,'errores':errores,'vistas':[]}
    for ancho,alto in [(1366,884),(390,844)]:
        p.set_viewport_size(dict(width=ancho,height=alto))
        for index,boton in enumerate(p.locator('[data-inicio]').all()):
            boton.click()
            p.wait_for_function('()=>!pistas[elegida].paused&&!pistas[elegida].seeking')
            t=p.evaluate('()=>{const a=pistas[elegida];a.pause();return a.currentTime}')
            assert t>=float(boton.get_attribute('data-inicio'))-.181,(index,t,boton.get_attribute('data-inicio'))
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            p.locator('[data-pista]').nth(1-index%2 if ancho==1366 else index%2).click()
            assert p.locator('audio:visible').count()==1
            assert p.locator('svg:visible').count()==1
            p.wait_for_function('()=>!pistas[elegida].seeking')
            assert abs(t-p.evaluate('pistas[elegida].currentTime'))<.01
        informe['vistas'].append({'ancho':ancho,'alto':alto,'tomas':7})
    assert not errores
    print(informe)
    (D/'reproduccion.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    b.close()
