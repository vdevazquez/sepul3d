"""Abre el HTML extraído en Chromium. Comparación, mapa y perfiles sin red."""
from pathlib import Path
import json,sys,zipfile,hashlib,os
from playwright.sync_api import sync_playwright
archivo=Path(sys.argv[1])
destino=Path(sys.argv[2])
destino.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archivo)as z:
 assert z.namelist()==['Barbacana.html']
 html=z.read('Barbacana.html')
salida={'archivo':archivo.name,'sha256':hashlib.sha256(archivo.read_bytes()).hexdigest(),'html':hashlib.sha256(html).hexdigest(),'ventanas':[]}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 for ancho,alto in [(1280,920),(390,844),(320,640)]:
    p=b.new_page(viewport=dict(width=ancho,height=alto),device_scale_factor=1)
    p.set_default_timeout(120000)
    faltas=[]
    def cargar(r):
        if r.request.resource_type=='document':r.fulfill(content_type='text/html;charset=utf-8',body=html)
        else:
            faltas.append(r.request.url[:160]);r.abort()
    p.route('**/*',cargar)
    p.on('pageerror',lambda e:faltas.append(e.message))
    p.goto('http://127.0.0.1:8397/Barbacana.html')
    p.wait_for_function('()=>document.images.length===2&&fotosIGN.every(a=>a.naturalWidth===1800)')
    assert p.evaluate('document.documentElement.scrollWidth')<=ancho
    p.screenshot(path=destino/f'Inicio_{ancho}.jpg',quality=93)
    xs=[]
    for j in [1,3,4,0,5,2]:
        p.locator('#menu button').nth(j).click()
        p.wait_for_function('()=>[...document.images].every(a=>a.complete&&a.naturalWidth===1440)')
        nombre=p.locator('#titulo').inner_text()
        xs.append(nombre)
        assert p.evaluate('document.documentElement.scrollWidth')<=ancho
        for boton,t in [('soloB','0'),('soloA','100'),('mitad','50')]:
            p.locator('#'+boton).click()
            assert p.locator('#separador').input_value()==t
    assert len(set(xs))==6
    p.locator('#par').scroll_into_view_if_needed()
    cuadro=p.locator('#par').bounding_box()
    p.mouse.move(cuadro['x']+cuadro['width']*.45,cuadro['y']+12);p.mouse.down()
    p.mouse.move(cuadro['x']+cuadro['width']*.27,cuadro['y']+12,steps=4);p.mouse.up()
    assert abs(int(p.locator('#separador').input_value())-27)<2
    p.keyboard.press('b');assert p.locator('#separador').input_value()=='0'
    p.keyboard.press('ArrowRight');assert p.evaluate('actual')==3
    p.keyboard.press('ArrowLeft');assert p.evaluate('actual')==2
    p.locator('#y23').click()
    assert p.evaluate('ano')==0
    p.locator('#y25').click()
    p.locator('#banda').uncheck()
    p.locator('#banda').check()
    assert p.evaluate('ano')==1
    t=p.evaluate("""()=>{
     const salida=[]
     for(let i=11;i<=92;i++){
       el('estacion').value=i;el('estacion').dispatchEvent(new Event('input'))
       salida.push([el('pos').textContent,el('altura').textContent,el('ancho').textContent,el('apoyo').textContent])
     }
     return salida
    }""")
    assert len({q[0]for q in t})==82 and 'NaN' not in str(t)
    p.locator('#menos').click();assert p.locator('#estacion').input_value()=='91'
    p.locator('#mas').click();assert p.locator('#estacion').input_value()=='92'
    x,y=p.evaluate('px(secciones[20].eje)')
    p.locator('#foto').click(position={'x':x,'y':y})
    assert p.locator('#estacion').input_value()=='31'
    p.locator('#panel').screenshot(path=destino/f'Perfil_{ancho}.jpg',quality=93)
    assert not faltas,faltas
    salida['ventanas'].append(dict(ancho=ancho,alto=alto,version=b.version,vistas=xs,perfiles=len(t),total=p.locator('#total').inner_text(),fallos=faltas))
    print(ancho,alto,len(xs),len(t),faltas,flush=True)
    p.close()
 b.close()
(destino/'Movil.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
