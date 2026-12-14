"""Abre el HTML extraído en Chromium. Plaza de España sin red."""
from pathlib import Path
import json,sys,zipfile,hashlib,os
from playwright.sync_api import sync_playwright
archivo=Path(sys.argv[1])
destino=Path(sys.argv[2])
destino.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archivo)as z:
 assert z.namelist()==['Plaza_de_Espana.html','Vistas.json']
 html=z.read('Plaza_de_Espana.html')
salida={'archivo':archivo.name,'sha256':hashlib.sha256(archivo.read_bytes()).hexdigest(),'html':hashlib.sha256(html).hexdigest(),'ventanas':[]}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 for ancho,alto in [(1280,920),(390,844),(320,640)]:
    p=b.new_page(viewport=dict(width=ancho,height=alto),device_scale_factor=1,has_touch=ancho<800)
    p.set_default_timeout(120000)
    faltas=[]
    def cargar(r):
        if r.request.resource_type=='document':r.fulfill(content_type='text/html;charset=utf-8',body=html)
        else:
            faltas.append(r.request.url[:160]);r.abort()
    p.route('**/*',cargar)
    p.on('pageerror',lambda e:faltas.append(e.message))
    p.goto('http://127.0.0.1:8397/Plaza_de_Espana.html')
    def lista():
        p.wait_for_function('()=>document.images.length===2&&[...document.images].every(a=>a.complete&&a.naturalWidth===1344)')
        assert p.evaluate('document.documentElement.scrollWidth')<=ancho
    lista()
    p.screenshot(path=destino/f'Inicio_{ancho}.jpg',quality=92)
    tomas=[]
    for j in [1,2,3,4,5,6,0]:
        p.locator('#instantes button').nth(j).click()
        lista()
        tomas.append(p.locator('#datos').inner_text().split(' · ')[0])
        for boton,t in [('soloB','0'),('soloA','100'),('ambos','50')]:
            p.locator('#'+boton).click()
            assert p.locator('#corte').input_value()==t
        if j==3:
            p.locator('#zoom').click()
            p.wait_for_function("()=>document.getElementById('visor').classList.contains('cerca')")
            p.wait_for_timeout(330)
            p.screenshot(path=destino/f'Soportal_{ancho}.jpg',quality=94)
            p.locator('#zoom').click()
    assert len(set(tomas))==7
    p.locator('#visor').scroll_into_view_if_needed()
    cuadro=p.locator('#visor').bounding_box()
    if ancho<800:
        p.touchscreen.tap(cuadro['x']+cuadro['width']*.27,cuadro['y']+12)
    else:
        p.mouse.move(cuadro['x']+cuadro['width']*.45,cuadro['y']+12);p.mouse.down()
        p.mouse.move(cuadro['x']+cuadro['width']*.27,cuadro['y']+12,steps=4);p.mouse.up()
    assert abs(int(p.locator('#corte').input_value())-27)<=1
    p.locator('#corte').press('ArrowRight')
    assert abs(int(p.locator('#corte').input_value())-28)<=1
    p.locator('summary').last.click()
    lista()
    assert not faltas,faltas
    salida['ventanas'].append(dict(ancho=ancho,alto=alto,tomas=tomas,entrada='táctil simulada' if ancho<800 else 'ratón',teclado=True))
    p.close()
 salida['chromium']=b.version
 b.close()
(destino/'Movil.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(salida['sha256'],len(salida['ventanas']))
