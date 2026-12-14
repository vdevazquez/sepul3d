"""Ejercitar el visor de comparación del apoyo en la calle Barbacana."""
from pathlib import Path
import os,json,sys,hashlib,zipfile
from playwright.sync_api import sync_playwright
archivo,destino=map(Path,sys.argv[1:3])
destino.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archivo)as z:
    assert z.testzip() is None
    html=z.read('Barbacana_los_pies.html')
    datos=json.loads(z.read('Mediciones.json'))
vistas={round(p['reloj']):p for p in datos['capturas']}
r={'juego':datos['html'],'paquete':hashlib.sha256(archivo.read_bytes()).hexdigest(),'pruebas':[]}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
    r['chromium']=b.version
    for ancho,alto in [(1280,920),(390,844),(320,640)]:
        p=b.new_page(viewport=dict(width=ancho,height=alto),device_scale_factor=1)
        p.set_default_timeout(120000)
        fallos=[]
        def cargar(route):
            if route.request.resource_type=='document':route.fulfill(content_type='text/html;charset=utf-8',body=html)
            else:
                fallos.append(route.request.url[:160])
                route.abort()
        p.route('**/*',cargar)
        p.on('pageerror',lambda e:fallos.append(e.message))
        p.goto('http://127.0.0.1:8397/Barbacana_los_pies.html')
        p.wait_for_function('()=>document.images.length===2&&Array.from(document.images).every(i=>i.complete&&i.naturalWidth===960)')
        assert p.evaluate('document.documentElement.scrollWidth')<=ancho
        p.screenshot(path=destino/f'Inicio_{ancho}.png')
        v=dict(ancho=ancho,alto=alto,tiempos=[])
        for i,t in enumerate([60,61,69,79]):
            p.locator('#instantes button').nth(i).click()
            p.evaluate('()=>Promise.all(Array.from(document.images,x=>x.decode()))')
            for k in ('a','b'):
                valor=p.locator('#'+k+k).inner_text().replace('.','')
                assert int(valor)==vistas[t][k.upper()]['pixeles']
            assert p.inner_text('#titulo')=='Segundo '+str(t)
            assert p.evaluate('document.documentElement.scrollWidth')<=ancho
            v['tiempos'].append(t)
        p.click('#zoom')
        assert p.locator('#zoom').inner_text()=='Ver calle'
        p.click('#soloB')
        p.wait_for_timeout(370)
        assert p.input_value('#corte')=='0' and not p.is_visible('#linea')
        p.screenshot(path=destino/f'Botas_{ancho}.png')
        p.click('#soloA')
        assert p.input_value('#corte')=='100'
        p.click('#ambos')
        p.click('#zoom')
        p.locator('#corte').press('ArrowRight')
        assert p.input_value('#corte')=='51'
        z=p.locator('#visor').bounding_box()
        y=z['y']+z['height']*.5
        p.mouse.move(z['x']+.5*z['width'],y)
        p.mouse.down()
        p.mouse.move(z['x']+.7*z['width'],y,steps=4)
        p.mouse.up()
        assert abs(int(p.input_value('#corte'))-70)<2
        p.locator('aside summary').click()
        assert p.evaluate('document.documentElement.scrollWidth')<=ancho
        assert not fallos,fallos
        v['fallos']=fallos
        r['pruebas'].append(v)
        print(ancho,alto,len(fallos),flush=True)
        p.close()
    b.close()
(destino/'Lector.json').write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
