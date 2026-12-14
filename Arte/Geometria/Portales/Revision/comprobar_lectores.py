"""Verifica los dos lectores de la entrega y los cuatro HTML autónomos."""
from pathlib import Path
import tempfile,json,hashlib,shutil,sys,os
sys.dont_write_bytecode=True
from playwright.sync_api import sync_playwright
from portable import D,G,empaquetar
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
destino=Path(sys.argv[1])if len(sys.argv)>1 else None
def ensayar(pw,carpeta):
    versiones={'plaza':G/'Castillo/Mirada/Comparar.html','portal':G/'Portales/Corral/Comparar.html'}
    salida={'origen':{str(k.relative_to(G)):sha(k)for k in [*versiones.values(),D/'cotejos.py',D/'portable.py',D/'pareja.tmpl']},
            'autonomos':{},'lecturas':[]}
    for ref,archivo in [('2025','La_espadaña_2025'),('2018','La_espadaña_2018'),('2016','La_espadaña_2016'),('corral','Alfonso_VI_1')]:
        p=carpeta/(archivo+'.html')
        salida['autonomos'][ref]=empaquetar(ref,p)
        versiones[ref]=p
    chrome=pw.chromium.launch(executable_path=shutil.which("chromium"),args=['--disable-gpu','--renderer-process-limit=1'])
    fallos=[];red=[]
    try:
        for ancho,alto in [(1380,855),(390,825)]:
            p=chrome.new_page(viewport={'width':ancho,'height':alto},locale='es-ES')
            p.set_default_timeout(12000)
            p.on('pageerror',lambda e:fallos.append(str(e)))
            # El Chromium de verificación no permite abrir file://. Resolver
            # exclusivamente las imágenes del ensayo en memoria, sin servidor.
            direccion='http://127.0.0.1:8128/'
            vistas=[G/'Castillo/Mirada/Vistas',G/'Castillo/Mirada/Corona/Vistas',G/'Portales/Corral/Vistas']
            archivos=[f for d in vistas for f in d.glob('*.png')]+[G.parent/'Referencias/Fotografias/castillo.jpg']
            permitidos={direccion+str(f.relative_to(G.parent)):f for f in archivos}
            def resolver(r):
                if r.request.url in permitidos:r.fulfill(path=permitidos[r.request.url])
                else:red.append(r.request.url[:90]);r.abort()
            p.route('http*://**/*',resolver)
            for clave,ruta in versiones.items():
                p.goto('about:blank')
                pagina=ruta.read_text(encoding='utf-8')
                if clave not in salida['autonomos']:
                    base=direccion+str(ruta.parent.relative_to(G.parent))+'/'
                    pagina=pagina.replace('<title>',f'<base href="{base}"><title>',1)
                p.set_content(pagina,wait_until='load',timeout=30000)
                assert not fallos,fallos
                pares=0
                n=p.evaluate('grupos.map(x=>x.pares.length)')
                if clave in salida['autonomos']:
                    assert p.evaluate("!document.querySelector('[href$=\".md\"],[href$=\".json\"]')")
                for g,v in enumerate(n):
                    if len(n)>1:p.locator('#anio button').nth(g).click()
                    for k in range(v):
                        p.locator('#vistas button').nth(k).click()
                        p.wait_for_function('([a,b])=>g===a&&k===b&&Array.from(document.images).every(i=>i.complete&&i.naturalWidth===grupos[g].pares[k].w&&i.naturalHeight===grupos[g].pares[k].h)',arg=[g,k])
                        assert not red,red
                        assert not fallos,fallos
                        assert p.locator('#lienzo img').count()==2
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(clave,g,k,ancho)
                        assert p.locator('#dato').inner_text() and p.locator('#comentario').inner_text()
                        for i,j in enumerate([100,50,0]):
                            p.locator('#teclas button').nth(i).click()
                            assert int(p.locator('#corte').input_value())==j
                            assert p.evaluate("m.style.getPropertyValue('--p')")==str(j)+'%'
                        p.locator('#corte').press('ArrowRight')
                        assert p.locator('#corte').input_value()=='1'
                        p.locator('#teclas button').nth(1).click()
                        p.locator('#lienzo').scroll_into_view_if_needed()
                        caja=p.locator('#lienzo').bounding_box()
                        p.mouse.move(caja['x']+caja['width']*.52,caja['y']+caja['height']*.5)
                        p.mouse.down()
                        p.mouse.move(caja['x']+caja['width']*.33,caja['y']+caja['height']*.5,steps=4)
                        p.mouse.up()
                        assert abs(int(p.locator('#corte').input_value())-33)<=1
                        p.locator('#ambas').check()
                        assert p.locator('#corte').is_disabled()
                        assert p.locator('#teclas').is_hidden()
                        a,b=[p.locator('#'+k).bounding_box()for k in ['izq','der']]
                        if ancho>640:assert a['x']+a['width']<=b['x']+1
                        else:assert a['y']+a['height']<=b['y']+1
                        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                        p.locator('#ambas').uncheck()
                        assert p.locator('#corte').is_enabled()
                        p.locator('#teclas button').nth(1).click()
                        if destino and clave=='2025' and g==0 and k==0:
                            p.evaluate("()=>{scrollTo(0,0);document.activeElement?.blur()}")
                            p.mouse.move(2,2)
                            assert p.evaluate("m.getBoundingClientRect().bottom+scrollY<=innerHeight+1")

                            p.screenshot(path=str(destino/('Plaza_'+str(ancho)+'.png')))
                        pares+=1
                salida['lecturas'].append({'edicion':clave,'ancho':ancho,'alto':alto,'pares':pares,'imagenes':pares*2})
                print('Verificado',clave,ancho,pares,flush=True)
            p.close()
        assert not fallos and not red
        salida.update(fallos=fallos,peticiones_externas=red,version=chrome.version,
            prueba='A, A / B, B, flecha, arrastre hasta 33 %, modo doble lateral o apilado, vuelta, tamaños nativos y desbordamiento en todas las pestañas. Sin peticiones de red.')
        (D/'Lectores.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1)+'\n')
    finally:chrome.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory()as tmp,sync_playwright()as pw:ensayar(pw,destino or Path(tmp))
