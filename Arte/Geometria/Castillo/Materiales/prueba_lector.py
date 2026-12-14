"""Prueba las seis vistas con dos tamaños de pantalla y resolución estrictamente local."""
from pathlib import Path
import tempfile,hashlib,json,sys,shutil,os
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode=True
from comparar import D,G,salida,leer,sha,construir,fichas

def probar(carpeta):
    f=salida/'Comparar.html'
    assert f.exists()
    copia=carpeta/'Panos.html'
    construir(copia)
    report={'sha256':{k:sha(p)for k,p in [('Comparar.html',f),('comparar.py',D/'comparar.py'),
        ('comparar.tmpl',D/'comparar.tmpl'),('prueba_lector.py',Path(__file__)),
        ('Vistas.json',salida/'Vistas.json'),('Medidas.json',salida/'Medidas.json')]},
        'autonomo':{'sha256':sha(copia),'bytes':copia.stat().st_size},
        'interfaz':[],'fallos':[],'peticiones_externas':[]}
    base="http://127.0.0.1:8128/"
    raiz=base+"Geometria/Castillo/Materiales/"
    permitidos={raiz+'Vistas/'+p.name:p for p in (salida/'Vistas').glob('*.png')}
    fotos=G.parent/'Referencias/Fotografias'
    permitidos.update({base+'Referencias/Fotografias/'+q:fotos/q for q in ('regidor.jpg','castillo.jpg')})
    with sync_playwright()as pw:
        chrome=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--disable-gpu','--renderer-process-limit=1'])
        try:
            for w,h in [(1380,860),(390,825)]:
                p=chrome.new_page(viewport={'width':w,'height':h},locale='es-ES')
                p.set_default_timeout(30000)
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
                    assert p.locator('#vistas button').count()==6
                    lecturas=[]
                    for i,(k,tit,img,grupos,nota)in enumerate(fichas):
                        p.locator('#vistas button').nth(i).click()
                        p.wait_for_function('i=>["A","B"].every(v=>{const m=document.getElementById("modelo"+v);return m.complete&&m.naturalWidth===vistas[i].w&&m.naturalHeight===vistas[i].h})',arg=i)
                        assert p.locator('#medidas table').count()==len(grupos)
                        assert p.locator('#nota').inner_text()==nota
                        assert p.locator('#'+img).get_attribute('aria-pressed')=='true'
                        for nombre in ['regidor','castillo']:
                            p.locator('#'+nombre).click()
                            p.wait_for_function('k=>foto.complete&&foto.naturalHeight===referencias[k].px[1]',arg=nombre)
                        assert p.locator('#advertencia').is_hidden()
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,h,k)
                        for id,v in [('anterior',100),('mitad',50),('nuevo',0)]:
                            p.locator('#'+id).click()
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
                        p.locator('#mitad').click()
                        if modo=='local' and i==0 and os.getenv('CAPTURAS'):
                            p.evaluate('scrollTo(0,0)')
                            p.screenshot(path=str(Path(os.environ['CAPTURAS'])/f'Paños_{w}.png'))
                        lecturas.append(k)
                    report['interfaz'].append(dict(modo=modo,pantalla=[w,h],pares=lecturas))
                    assert not report['fallos'] and not report['peticiones_externas']
                    p.unroute('http*://**/*',ruta)
                    print(modo,w,len(lecturas),'pares',flush=True)
                p.close()
        finally:chrome.close()
    (salida/'Prueba_lector.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    with tempfile.TemporaryDirectory()as d:probar(Path(d))
