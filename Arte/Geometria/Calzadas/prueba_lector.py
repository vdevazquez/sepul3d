"""Verifica los cuatro pares en Chromium, sin peticiones a la red."""
from pathlib import Path
import tempfile,hashlib,json,sys,shutil,os
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode=True
from comparar import D,G,leer,sha,construir,fichas

def probar(carpeta):
    f=D/'Comparar.html'
    assert f.exists()
    copia=carpeta/'Calzadas.html'
    construir(copia)
    report={'sha256':{k:sha(D/k)for k in ('Comparar.html','comparar.py','comparar.tmpl','prueba_lector.py',
        'Vistas.json','Rayos.json','../Castillo/Materiales/comparar.tmpl')},
        'autonomo':{'sha256':sha(copia),'bytes':copia.stat().st_size},
        'interfaz':[],'fallos':[],'peticiones_externas':[]}
    raiz="http://127.0.0.1:8128/Geometria/Calzadas/"
    permitidos={raiz+'Vistas/'+p.name:p for p in (D/'Vistas').glob('*.png')}
    datos=leer(D/'Rayos.json')['vistas']
    with sync_playwright()as pw:
        chrome=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--disable-gpu','--renderer-process-limit=1'])
        try:
            for w,h in [(1380,860),(390,825)]:
                p=chrome.new_page(viewport={'width':w,'height':h},locale='es-ES',has_touch=w<600)
                p.set_default_timeout(45000)
                p.on('pageerror',lambda e:report['fallos'].append(str(e)))
                for modo,documento in [('local',f),('autonomo',copia)]:
                    def ruta(r):
                        if modo=='local'and r.request.url in permitidos:r.fulfill(path=permitidos[r.request.url])
                        else:report['peticiones_externas'].append(r.request.url[:100]);r.abort()
                    p.route('http*://**/*',ruta)
                    p.goto('about:blank')
                    html=documento.read_text(encoding="utf-8")
                    if modo=='local':html=html.replace('<title>',f'<base href="{raiz}"><title>',1)
                    p.set_content(html,wait_until='load',timeout=90000)
                    assert p.locator('#vistas button').count()==4
                    lecturas=[]
                    for i,(k,tit,lugar,nota)in enumerate(fichas):
                        p.locator('#vistas button').nth(i).click()
                        p.wait_for_function('i=>["A","B"].every(v=>{const m=document.getElementById("modelo"+v);return m.complete&&m.naturalWidth===vistas[i].w&&m.naturalHeight===vistas[i].h})',arg=i)
                        assert p.locator('#contraste table').count()==2
                        assert p.locator('#nota').inner_text()==nota
                        assert p.locator('#advertencia').is_hidden()
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,h,k)
                        assert p.evaluate('celdas.size')==len(datos[k])
                        assert p.locator('#punto').is_hidden()
                        for nombre,v in [('anterior',100),('mitad',50),('nuevo',0)]:
                            p.locator('#'+nombre).click()
                            assert int(p.locator('#corte').input_value())==v
                            assert p.evaluate("e('lienzo').style.getPropertyValue('--p')")==str(v)+'%'
                        p.locator('#corte').press('ArrowRight')
                        assert p.locator('#corte').input_value()=='1'
                        p.locator('#lienzo').scroll_into_view_if_needed()
                        dim=p.locator('#lienzo').bounding_box()
                        p.mouse.move(dim['x']+dim['width']*.48,dim['y']+dim['height']*.43)
                        p.mouse.down()
                        p.mouse.move(dim['x']+dim['width']*.74,dim['y']+dim['height']*.39)
                        p.mouse.up()
                        assert abs(float(p.locator('#corte').input_value())-74)<1.1
                        ids={v[0]for v in datos[k]}
                        ausente=next(j for j in range(64*9,64*36)if j not in ids)
                        def punto(indice):
                            izq=dim['x']+dim['width']*((indice%64+.5)/64)
                            arriba=dim['y']+dim['height']*((indice//64+.5)/36)
                            if w<600:p.touchscreen.tap(izq,arriba)
                            else:p.mouse.move(izq,arriba)
                            assert p.evaluate('indice')==indice,(w,k,indice,p.evaluate('indice'))
                            return p.locator('#lectura dd').all_text_contents()
                        assert punto(ausente)==['—']*6
                        def n(x,d=2):return f'{x:.{d}f}'.replace('.',',')
                        for indice,x,y,z,u,v,a in [datos[k][n]for n in [0,len(datos[k])//2,-1]]:
                            valores=punto(indice)
                            assert valores[:4]==[n(437250+x)+' m',n(4572050+y)+' m',n(900+z)+' m',n(u,4)+' · '+n(v,4)]
                            assert valores[-1]==n(100*a,1)+' %'
                        for zoom in ['todo','cerca']:
                            p.locator('#'+zoom).click()
                            assert p.locator('#'+zoom).get_attribute('aria-pressed')=='true'
                        p.locator('#centro').click()
                        assert p.locator('#celda').inner_text()=='Eje central'
                        p.locator('#lienzo').press('ArrowDown')
                        assert p.evaluate('indice')==19*64+32
                        p.locator('#lienzo').press('Home')
                        assert p.evaluate('indice')==-1
                        p.locator('#mitad').click()
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                        if modo=='local'and i in(0,2)and os.getenv('CAPTURAS'):
                            p.evaluate('scrollTo(0,0)')
                            p.screenshot(path=str(Path(os.environ['CAPTURAS'])/f'Calzadas_{k}_{w}.png'))
                        lecturas.append(dict(vista=k,validas=len(datos[k]),omitidas=2304-len(datos[k]),pruebas_con_puntero=4))
                    report['interfaz'].append(dict(modo=modo,pantalla=[w,h],pares=lecturas))
                    assert not report['fallos'] and not report['peticiones_externas']
                    p.unroute('http*://**/*',ruta)
                    print(modo,w,len(lecturas),'pares',flush=True)
                p.close()
        finally:chrome.close()
    (D/'Prueba_lector.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    with tempfile.TemporaryDirectory()as d:probar(Path(d))
