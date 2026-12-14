"""Control de lectura local y navegación de los siete pares, sin tráfico externo."""
from pathlib import Path
import json,csv,hashlib,sys,shutil,re
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent
def huella(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verificar_medios(previa=False):
    items=[]
    with (R/'Referencias/Créditos.csv').open()as a:
      for f in csv.DictReader(a,delimiter=';'):
        p=R/'Referencias'/f['archivo'];assert huella(p)==f['sha256']
        items.append({k:f[k]for k in ['archivo','autor','licencia','sha256']})
    for j in ['Levante_seis','Poniente_reja']:
        ficha=json.loads((R/(j+'.json')).read_text())
        assert huella(R/ficha['blend'])==ficha['sha256']
        assert ficha['sha256_datos']==huella(R/'Geometria.json')
        assert all(t['aristas_no_manifold']==0 and t['uv']>0 for t in ficha['piezas'])
    archivos=[R.parent/'LEEME.md',*R.glob('*.md')]
    count=0
    for p in archivos:
        for f in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if f.startswith(('https://','http://','#')):continue
            q=p.parent/unquote(f).split('#')[0]
            if previa and q.name in ['Comparativa.png','Poniente_diagonal.png','Poniente_frontal.png','Levante_2017.png','Visor.json']:continue
            assert q.exists(),(p.name,str(q))
            count+=1
    return dict(originales=items,archivos_md=len(archivos),enlaces_locales_md=count)
def mostrar(browser,w,h):
    page=browser.new_page(viewport=dict(width=w,height=h),locale='es-ES')
    errores=[];red=[]
    page.on('console',lambda m:errores.append(m.text)if m.type=='error'else None)
    page.on('pageerror',lambda e:errores.append(str(e)))
    # El Chromium administrado bloquea file: en esta máquina. Una ruta en memoria
    # sirve exclusivamente los ficheros permitidos, sin socket ni servidor.
    import mimetypes
    base='http://127.0.0.1:7787/'
    origen=R.parents[4]
    lista=[R/'Visor.html',*list((R/'Lecturas').glob('*.png')),*list((R/'Referencias').glob('*.jpg')),origen/'Referencias/Fotografias/vista2017.jpg']
    recursos={base+p.relative_to(origen).as_posix():p for p in lista}
    def responder(r):
        target=recursos.get(unquote(r.request.url))
        if target is None:
            red.append(r.request.url);r.abort()
        else:r.fulfill(body=target.read_bytes(),content_type=mimetypes.guess_type(str(target))[0]+('; charset=utf-8'if target.suffix=='.html'else ''))
    page.route('**/*',responder)
    page.goto(base+(R/'Visor.html').relative_to(origen).as_posix())
    page.wait_for_selector('nav button')
    assert page.locator('nav button').count()==7
    medidas=[]
    for i in range(7):
        page.locator('nav button').nth(i).click()
        for previo in ([False,True] if i not in (3,6)else [False]):
            if i not in (3,6):page.locator('#anterior'if previo else '#actual').click()
            page.evaluate("async()=>{await Promise.all(Array.from(document.images,i=>i.decode()))}")
            f=page.evaluate("""()=>({ventana:innerWidth,contenido:document.documentElement.scrollWidth,
                activo:Array.from(document.querySelectorAll('nav button')).findIndex(b=>b.getAttribute('aria-pressed')==='true'),
                archivos:Array.from(document.images,i=>[i.src.split('/').at(-1),i.naturalWidth,i.naturalHeight]),
                visible:document.getElementById('fallo').hidden})""")
            assert f['ventana']>=f['contenido']and f['activo']==i and f['visible'],f
            assert f['archivos'][0][1]==960 and f['archivos'][0][1:]==f['archivos'][1][1:]
            assert f['archivos'][1][0].endswith('_base.png' if previo else '_estudio.png')
            medidas.append(f)
        if i in (0,2,4,5) and w>900 and '--guardar'in sys.argv:
            page.locator('#actual').click();page.evaluate("async()=>{await Promise.all(Array.from(document.images,i=>i.decode()))}")
            nombre={0:'Comparativa.png',2:'Levante_2017.png',4:'Poniente_diagonal.png',5:'Poniente_frontal.png'}[i]
            page.screenshot(path=str(R/nombre),full_page=True,animations='disabled')
    for tecla,esperado in [('ArrowRight',0),('ArrowLeft',6)]:
        page.keyboard.press(tecla)
        assert page.locator('nav button').nth(esperado).get_attribute('aria-pressed')=='true'
    page.close()
    assert not red and not errores,(red,errores)
    return dict(modo='Ruta local en memoria sin servidor. Solo archivos permitidos.',ventana=[w,h],variantes=len(medidas),errores=errores,recursos_externos=red,medidas=medidas)
if __name__=='__main__':
    d=verificar_medios(True)
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--disable-dev-shm-usage'])
        d.update(navegador=b.version,html_sha256=huella(R/'Visor.html'),pruebas=[mostrar(b,w,h)for w,h in ((1440,900),(390,844))])
        b.close()
    d.update(verificar_medios())
    d['lecturas']={p.name:huella(p)for p in sorted((R/'Lecturas').glob('*.png'))}
    print(d['navegador'],[q['variantes']for q in d['pruebas']],d['enlaces_locales_md'])
    if '--guardar'in sys.argv:(R/'Visor.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
