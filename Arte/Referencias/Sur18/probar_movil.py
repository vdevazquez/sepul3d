"""Control del comparador del soportal sin conexión de red y sin GPU."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
import sys,os,hashlib,json
D=Path(__file__).resolve().parent
archivos=[D/'Comparar.html']
if len(sys.argv)>1:archivos.append(Path(sys.argv[1]))
registros=[]
with sync_playwright()as api:
    b=api.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,
        args=['--no-sandbox','--disable-gpu','--disable-webgl','--disable-dev-shm-usage','--renderer-process-limit=1','--disable-background-networking'])
    try:
        for i,p in enumerate(archivos):
            for w,h in [(320,640),(390,844),(1280,920)]:
                small=w<=420
                page=b.new_page(viewport=dict(width=w,height=h),device_scale_factor=1,has_touch=small,is_mobile=small)
                errores=[];cargas=[];fuera=[]
                page.on('pageerror',lambda e:errores.append(str(e)))
                def servir(route):
                    u=urlparse(route.request.url)
                    if u.netloc!='soportal.test':
                        fuera.append(u.netloc)
                        return route.abort()
                    if u.path=='/':return route.fulfill(status=200,content_type='text/html',body=p.read_bytes())
                    f=(D/u.path.lstrip('/')).resolve()
                    if i==0 and f.parent==D/'Vistas'and f.suffix=='.jpg':
                        cargas.append(f.name)
                        return route.fulfill(status=200,content_type='image/jpeg',body=f.read_bytes())
                    return route.abort()
                page.route('**/*',servir)
                page.goto('https://soportal.test/')
                def pulsar(selector):
                    control=page.locator(selector)
                    control.tap()if small else control.click()
                def verificar(vertical):
                    dim=[600,711]if vertical else [1024,640]
                    page.wait_for_function('([w,h])=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth===w&&i.naturalHeight===h)',arg=dim)
                    assert page.evaluate('document.documentElement.scrollWidth')==w
                    antes=page.locator('#antes').bounding_box();ahora=page.locator('#ahora').bounding_box()
                    assert all(abs(antes[k]-ahora[k])<.1 for k in antes)
                    assert abs(antes['width']*dim[1]/dim[0]-antes['height'])<1.6
                n=0
                for a in ('Galeria','Boca','Ajuste'):
                    pulsar('[data-v='+a+']')
                    verificar(a=='Ajuste')
                    assert page.locator('#hitos').is_hidden()
                    for z in [100,0,50]:
                        pulsar('[data-p="'+str(z)+'"]')
                        assert page.locator('#p').input_value()==str(z)
                    if small:
                        active=page.locator('#p')
                        active.scroll_into_view_if_needed()
                        box=active.bounding_box()
                        active.tap(position=dict(x=box['width']*.75,y=box['height']*.5))
                        assert 70<int(active.input_value())<80
                    else:
                        page.locator('#p').press('ArrowRight')
                        assert page.locator('#p').input_value()=='51'
                    pulsar('#marcas')
                    verificar(True)
                    assert page.locator('#hitos').is_visible()and page.locator('#guia').is_visible()
                    assert page.locator('#hitos circle').count()==45 and page.locator('#p').input_value()=='0'
                    pulsar('#marcas')
                    assert page.locator('#hitos').is_hidden()and page.locator('#guia').is_hidden()
                    n+=1
                assert not errores and not fuera and (len(set(cargas))==6 if i==0 else len(cargas)==0)
                registros.append(dict(ancho=w,alto=h,tactil=small,autonomo=i>0,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                    cambios=n,marcas=45,imagenes_externas=len(set(cargas)),solicitudes_otros_dominios=len(fuera),errores=errores))
                page.close()
    finally:b.close()
(D/'Movil.json').write_text(json.dumps(registros,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
print('Pasadas',len(registros))
