"""Ensayo de distribución para archivos de 10 MiB. Las entradas se abren
desde los ZIP. El mapa final se ejecuta como blob de la sesión local."""
from pathlib import Path
import hashlib,json,os,sys,tempfile,zipfile
from playwright.sync_api import sync_playwright
def sha(x):return hashlib.sha256(x).hexdigest()
def sacar(a,n):
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None
        tabla=[f.split('  ',1) for f in z.read('CONTENIDO.sha256').decode().splitlines()]
        assert all(sha(z.read(t))==s for s,t in tabla)
        return z.read(n)
b,actual,alta,anterior,d=map(Path,sys.argv[1:6])
d.mkdir(exist_ok=True,parents=True)
info=dict(archivos={x.name:sha(x.read_bytes())for x in [b,actual,alta,anterior]},fallos=[],externas=[],entradas=[],limite=10*1024*1024)
assert b.stat().st_size<=info['limite'] and actual.stat().st_size<=info['limite']
html=sacar(alta,'Visitar.html')
pagina=sacar(actual,'Abrir.html')
datos=sacar(b,'Terreno.dat')
previo=sacar(anterior,'Visitar.html')
info['html']=sha(html)
info['origen']='Chromium en un origen local de prueba. Abrir.html se sirve desde memoria. La visita se ejecuta en un objeto local del navegador. Sin prueba de file://.'
with tempfile.TemporaryDirectory()as tmp,sync_playwright()as pw:
    cabecera=Path(tmp)
    p=cabecera/'Visitar_HD.html';p.write_bytes(previo)
    t=cabecera/'Terreno.dat';t.write_bytes(datos)
    malo=cabecera/'Incompleto.dat';malo.write_bytes(datos[:-7])
    alterado=cabecera/'Alterado.html'
    k=previo.index(b'/9j/4AAQ')+12
    alterado.write_bytes(previo[:k]+b'@'+previo[k+1:])
    chromium=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--ignore-gpu-blocklist','--use-gl=angle','--use-angle=gl-egl'],env=dict(os.environ,EGL_PLATFORM='surfaceless',LIBGL_ALWAYS_SOFTWARE='1'))
    info['navegador']=chromium.version
    contexto=chromium.new_context(viewport=dict(width=1344,height=814),accept_downloads=True)
    def escuchar(a):
        a.on('pageerror',lambda e:info['fallos'].append(str(e)))
        a.on('console',lambda x:info['fallos'].append(x.text[:240])if x.type=='error'else None)
    contexto.on('page',escuchar)
    url='http://127.0.0.1:8398/Abrir.html'
    def recibir(r):
        if r.request.url==url and r.request.resource_type=='document':
            r.fulfill(status=200,content_type='text/html;charset=utf-8',body=pagina)
        else:
            info['externas'].append(r.request.url[:80]);r.abort()
    contexto.route('**/*',recibir)
    a=contexto.new_page()
    a.set_default_timeout(70000)
    a.goto(url)
    a.screenshot(path=d/'Inicio.jpg',quality=94)
    for x in [malo,alterado,actual]:
        a.locator('#archivo').set_input_files(x)
        a.wait_for_selector('#estado.error')
        assert a.locator('#guardar').is_hidden() and a.locator('#jugar').is_hidden()
        info.setdefault('rechazados',[]).append(x.name)
        a.reload()
    for i,x in enumerate([t,b,p]):
        if i==0:
            # Variante para navegadores que no incorporan TypedArray.toBase64.
            a.evaluate('()=>{Uint8Array.fromBase64=undefined;Uint8Array.prototype.toBase64=undefined}')
        a.locator('#archivo').set_input_files(x)
        a.wait_for_selector('#guardar:not([hidden]), #estado.error')
        assert a.locator('#guardar').is_visible(),a.locator('#estado').inner_text()
        with a.expect_download() as ev:a.locator('#guardar').click()
        q=cabecera/'Comprobada.html'
        assert ev.value.suggested_filename=='Visitar_HD.html'
        ev.value.save_as(q);resultado=q.read_bytes()
        assert resultado==html
        info['entradas'].append([x.name,sha(resultado)])
        print(x.name,sha(resultado),flush=True)
        if i!=2:a.reload()
    for w,h in [(320,568),(390,844),(812,375),(1344,814)]:
        a.set_viewport_size(dict(width=w,height=h))
        assert a.evaluate('document.documentElement.scrollWidth<=innerWidth')
        a.screenshot(path=d/('Lista'+str(w)+'.jpg'),quality=92,full_page=True)
    with contexto.expect_page(timeout=60000) as ev:a.locator('#jugar').click()
    pagina_final=ev.value
    assert pagina_final.url.startswith('blob:')
    pagina_final.locator('#avZona',has_text='Casco histórico').wait_for(state='visible',timeout=215000)
    pagina_final.keyboard.press('1')
    pagina_final.locator('#avZona',has_text='Villa completa').wait_for(state='visible',timeout=50000)
    pagina_final.screenshot(path=d/'Territorio.jpg',quality=93,timeout=64000)
    info['estado']=[pagina_final.locator(k).inner_text()for k in ['#avZona','#avCota']]
    print('Vista',info['estado'],flush=True)
    pagina_final.keyboard.press('m')
    pagina_final.wait_for_selector('#plPlano',state='visible')
    chromium.close()
(d/'Apertura.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not info['externas']and not info['fallos'],info
print('OK')
