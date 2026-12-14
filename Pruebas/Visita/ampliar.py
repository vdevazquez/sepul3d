"""Validar ambos orígenes, denegar otro archivo y abrir la página resultante sin peticiones externas."""
import json,sys,tempfile,hashlib,zipfile,os
from pathlib import Path
from playwright.sync_api import sync_playwright
directo='--archivo'in sys.argv
if directo:sys.argv.remove('--archivo')
juego=Path(sys.argv[5]) if len(sys.argv)>5 else None
salida=Path(sys.argv[4])
salida.mkdir(exist_ok=True,parents=True)
ligera,alta,paquete=map(Path,sys.argv[1:4])
prueba={'ediciones':{},'fallos':[],'descargas':[]}
def sha(a):return hashlib.sha256(a).hexdigest()
for k in [ligera,alta,paquete]:prueba['ediciones'][k.name]=sha(k.read_bytes())
if juego:
 with zipfile.ZipFile(juego) as z:anexo=z.read('Jugar.html')
 prueba['ediciones'][juego.name]=sha(juego.read_bytes())
 prueba['juego']=[]
with tempfile.TemporaryDirectory()as tmp,sync_playwright()as pw:
 root=Path(tmp)
 with zipfile.ZipFile(ligera)as z:z.extract('Visitar.html',tmp)
 with zipfile.ZipFile(alta)as z:html=z.read('Visitar.html')
 with zipfile.ZipFile(paquete)as z:z.extract('Ampliar.html',tmp)
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--ignore-gpu-blocklist','--use-gl=angle','--use-angle=gl-egl'],env=dict(os.environ,EGL_PLATFORM='surfaceless',LIBGL_ALWAYS_SOFTWARE='1'))
 a=b.new_page(viewport=dict(width=1280,height=768),accept_downloads=True)
 a.on('pageerror',lambda e:prueba['fallos'].append(str(e)))
 a.on('console',lambda msg:prueba['fallos'].append(msg.text[:240])if msg.type=='error'else None)
 conexiones=[]
 base=root.resolve().as_uri()+'/' if directo else 'http://127.0.0.1:8397/'
 def local(route):
    url=route.request.url.split('?')[0]
    if url in [base+'Ampliar.html',base+'Visitar_HD.html'] and route.request.resource_type=='document':
        if directo:return route.continue_()
        route.fulfill(status=200,content_type='text/html;charset=utf-8',body=(root/url.split('/')[-1]).read_bytes())
    else:
        conexiones.append(url[:120]);route.abort()
 a.route('**/*',local)
 prueba['entorno']='Chromium con los dos documentos servidos en memoria en un origen local de prueba. Peticiones adicionales denegadas. No se ha comprobado file://.'
 if directo:prueba['entorno']='Chromium de escritorio, protocolo file, HTML de los ZIP extraídos en un directorio temporal. Se deniegan solicitudes externas.'
 prueba['navegador']=b.version
 a.set_default_timeout(120000)
 a.goto(base+'Ampliar.html')
 if directo:assert a.evaluate("location.protocol==='file:'&&isSecureContext")
 a.screenshot(path=salida/'Ampliar.jpg',quality=92)
 a.locator('#archivo').set_input_files(paquete)
 a.wait_for_selector('#estado.error')
 assert a.locator('#guardar').is_hidden()
 prueba['origen_incompatible']=a.locator('#estado').inner_text()
 print(prueba['origen_incompatible'],flush=True)
 for k in [root/'Visitar.html',ligera]:
    a.reload()
    a.locator('#archivo').set_input_files(k)
    a.wait_for_selector('#guardar:not([hidden]), #estado.error')
    assert a.locator('#guardar').is_visible(),a.locator('#estado').inner_text()
    with a.expect_download() as ev:a.locator('#guardar').click()
    destino=root/'Visitar_HD.html'
    assert ev.value.suggested_filename==destino.name
    ev.value.save_as(destino)
    assert destino.read_bytes()==html
    prueba['descargas'].append([k.name,sha(html)])
    if juego:
        with a.expect_download() as ev:a.locator('#guardarJuego').click()
        assert ev.value.suggested_filename=='Jugar.html'
        ev.value.save_as(root/'Jugar.html')
        assert (root/'Jugar.html').read_bytes()==anexo
        prueba['juego'].append([k.name,sha(anexo)])
    print(k.name,'exacto',sha(html),flush=True)
 a.screenshot(path=salida/'Verificada.jpg',quality=92)
 if juego:
    for w,h in [(390,844),(320,568),(812,375)]:
        a.set_viewport_size(dict(width=w,height=h))
        assert a.evaluate("document.documentElement.scrollWidth <= innerWidth"), w
        a.screenshot(path=salida/f'Verificada_{w}.jpg',quality=92,full_page=True)
    a.set_viewport_size(dict(width=1280,height=768))
 a.goto(base+destino.name+'?qa=1&sinMSAA')
 a.wait_for_function('window.visita?.lista',timeout=200000)
 assert a.evaluate("visita.m.resolucion") == .25
 a.keyboard.press('1');a.wait_for_function('visita.lista')
 a.screenshot(path=salida/'Visitar_HD.jpg',quality=92)
 prueba['vista']=a.evaluate('visita.registro()')
 a.keyboard.press('m')
 assert a.locator('#plPlano').is_visible()
 if directo:assert a.evaluate("location.protocol==='file:'&&isSecureContext")
 assert not conexiones,conexiones
 prueba['conexiones']=conexiones
 b.close()
assert not prueba['fallos'],prueba['fallos']
(salida/'Ampliacion.json').write_text(json.dumps(prueba,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('OK')
