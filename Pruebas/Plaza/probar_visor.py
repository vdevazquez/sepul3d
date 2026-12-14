"""Abre el archivo descargable como un usuario local en escritorio y móvil."""
import json,sys,tempfile,hashlib,zipfile,os,mimetypes
from pathlib import Path
from playwright.sync_api import sync_playwright
archivo=Path(sys.argv[1])
salida=Path(sys.argv[2]) if len(sys.argv)>2 else None
if salida:salida.mkdir(exist_ok=True,parents=True)
resultado={'zip':hashlib.sha256(archivo.read_bytes()).hexdigest(),'pruebas':[]}
with tempfile.TemporaryDirectory()as d,sync_playwright()as pw:
    with zipfile.ZipFile(archivo)as z:z.extractall(d)
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--disable-gpu','--disable-dev-shm-usage','--no-sandbox'])
    resultado['chromium']=b.version
    # El Chromium administrado no admite file://. Servir en memoria solo los
    # mismos archivos extraídos. No abrir el puerto ni consultar el exterior.
    base='http://127.0.0.1:8397/'
    resultado['origen']='ZIP leído en memoria mediante Playwright. file:// pendiente en el equipo de destino.'
    def servir(r):
        nombre=r.request.url.removeprefix(base)
        if '/' in nombre or not (Path(d)/nombre).is_file():
            r.abort();return
        r.fulfill(status=200,content_type=mimetypes.guess_type(nombre)[0],body=(Path(d)/nombre).read_bytes())
    for w,h in [(1390,910),(390,844)]:
        er=[];red=[]
        p=b.new_page(viewport=dict(width=w,height=h))
        p.on('pageerror',lambda e:er.append(str(e)))
        p.on('request',lambda r:red.append(r.url)if not r.url.startswith(base) else None)
        p.route('**/*',servir)
        p.goto(base+'Regidor.html')
        p.wait_for_function('document.querySelectorAll("nav button").length===5')
        casos=0;extensiones=[]
        for detalle in range(5):
            p.locator('#detalles button').nth(detalle).click()
            p.evaluate('Promise.all(Array.from(document.images, i=>i.decode()))')
            p.locator('#dos').click()
            assert p.evaluate("!document.querySelector('#corte').hidden")
            for f in ['primer','segunda']:
                p.locator('#'+f).click()
                p.wait_for_function('ref.complete && ref.naturalWidth>0')
                p.evaluate('ref.decode()')
                p.wait_for_function('document.getElementById("credito").textContent.includes(ref.naturalWidth+" ×")')
                for _ in range(2):
                    p.locator('#plano').click()
                    ancho=p.evaluate('document.documentElement.scrollWidth')
                    assert ancho<=w,(w,ancho)
                    # Se comprueba que al menos dos píxeles contienen colores distintos.
                    assert p.evaluate("""()=>{const c=document.querySelector('canvas'),g=c.getContext('2d')
                     const px=(u,v)=>g.getImageData(c.width*u,c.height*v,1,1).data.join('/')
                     return new Set([px(.4,.42),px(.5,.51),px(.58,.68)]).size>1}""")
                    casos+=1
                extensiones.append(p.evaluate("ref.naturalWidth"))
            p.locator('#primer').click()
            p.locator('#actual').click()
            if salida and detalle in [0,1,2,4]:
                p.evaluate('ref.decode()')
                p.evaluate('window.scrollTo(0,0)')
                p.screenshot(path=str(salida/f'{w}_{detalle}.png'),full_page=True)
        p.locator('#señal').click()
        p.keyboard.press('ArrowRight')
        assert p.locator('#detalles button').first.get_attribute('aria-pressed')=='true'
        p.locator('#barra').fill('32')
        assert p.locator('#corte').evaluate("e=>e.style.left")=='32%'
        assert not er and not red,(er,red)
        resultado['pruebas'].append(dict(ancho=w,alto=h,casos=casos,errores=er,red=red,resoluciones=sorted(set(extensiones))))
        p.close()
    b.close()
print(json.dumps(resultado,ensure_ascii=False,indent=2))
if salida:(salida/'Prueba.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
