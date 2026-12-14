"""Valida el comparador en Chromium, resolviendo en memoria cuatro imágenes del montaje."""
from pathlib import Path
import hashlib,json,shutil,sys
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
archivo=P/'Comparar.html'
errores=[]
datos=dict(sha256=hashlib.sha256(archivo.read_bytes()).hexdigest(),ventanas=[])
with sync_playwright()as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    p=b.new_page()
    p.on('pageerror',lambda ex:errores.append(str(ex)))
    base='http://127.0.0.1:8188/'
    ficheros={base+'Vistas/'+q.name:q for q in (P/'Vistas').glob('*.png')}
    def ruta(r):
        assert r.request.url in ficheros
        r.fulfill(path=ficheros[r.request.url])
    p.route('**/*',ruta)
    p.set_content(archivo.read_text().replace('<title>',f'<base href="{base}"><title>',1))
    for w,h in [(1280,900),(390,850)]:
        p.set_viewport_size(dict(width=w,height=h))
        n=0
        for lado,num in [('Norte',7),('Sur',5)]:
            p.locator('button[data-lado="'+lado+'"]').click()
            assert p.locator('button[data-boca]').count()==num
            for e in p.locator('button[data-boca]').all():
                e.click()
                boca=e.get_attribute('data-boca')
                assert p.locator('#titulo').inner_text()=='Paso '+boca
                assert ('Cerrado' in p.locator('#estado').inner_text())==boca.startswith('7-')
                assert 'NaN' not in p.locator('body').inner_text()
                assert p.evaluate('document.body.scrollWidth<=innerWidth+1')
                n+=1
                if len(sys.argv)>1 and boca=='19-2':
                    p.evaluate('scrollTo(0,0)')
                    p.screenshot(path=str(Path(sys.argv[1])/f'Panel{w}.png'))
        for i in ('19-1','19-2'):
            p.locator('button[data-vista="'+i+'"]').click()
            p.wait_for_function('antes.naturalWidth===960 && ahora.naturalWidth===960 && antes.complete && ahora.complete')
            assert i in p.locator('#antes').get_attribute('src')
        assert p.evaluate('D.antes.ocultos===145 && D.ahora.ocultos===0')
        datos['ventanas'].append(dict(ancho=w,alto=h,selecciones=n,imagenes=len(ficheros)))
    datos['chromium']=b.version
    assert not errores,errores
    b.close()
(P/'Control_panel.json').write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n')
