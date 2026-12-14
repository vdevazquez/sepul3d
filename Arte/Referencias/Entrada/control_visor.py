"""Lector local de las cinco parejas. El navegador no realiza conexiones externas."""
from pathlib import Path
import re,json,hashlib,shutil
from urllib.parse import urlparse,unquote
from playwright.sync_api import sync_playwright
raiz=Path(__file__).resolve().parent
proyecto=raiz.parents[2]
def local(route):
    u=urlparse(route.request.url)
    f=(proyecto/unquote(u.path).lstrip('/')).resolve()
    if u.hostname!='entrada.invalid' or not f.is_relative_to(proyecto) or not f.is_file():
        route.abort()
    else:route.fulfill(path=f)
def vinculos():
    links={}
    for p in [raiz/'Comparar.html',raiz/'LEEME.md',raiz/'Segunda/LEEME.md']:
        letras=p.read_text('utf8')
        refs=re.findall(r'(?:src|href)="([^"]+)"',letras)if p.suffix=='.html'else re.findall(r'\]\(([^()]+)\)',letras)
        etc=[]
        for ref in refs:
            if ref.startswith(('https://','http://','#')):continue
            r=(p.parent/ref.split('#')[0]).resolve()
            assert r.exists() and r.is_relative_to(proyecto),r
            etc.append(str(r.relative_to(proyecto)))
        links[p.name if p.parent==raiz else 'Segunda/'+p.name]=len(etc)
    return links
def medir(browser,w,h):
    p=browser.new_page(viewport={'width':w,'height':h})
    errores=[]
    p.on('pageerror',lambda e:errores.append(str(e)))
    p.route('**/*',local)
    p.goto('https://entrada.invalid/Arte/Referencias/Entrada/Comparar.html')
    resultados=[]
    for n in range(5):
        p.locator('[data-i="'+str(n)+'"]').click()
        p.wait_for_function('[...document.images].every(im=>im.complete && im.naturalWidth>0)')
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert p.locator('[aria-pressed="true"]').count()==1
        for a in ('enA','enB','acta'):
            t=p.locator('#'+a).get_attribute('href')
            assert (raiz/t).resolve().is_file(),t
        for c,d in [('a',100),('b',0),('mitad',50)]:
            p.locator('#'+c).click()
            assert int(p.locator('#corte').input_value())==d
        p.locator('#corte').press('ArrowRight')
        assert p.locator('#corte').input_value()=='51'
        p.locator('#escena').scroll_into_view_if_needed()
        m=p.locator('#escena').bounding_box()
        p.mouse.move(m['x']+.23*m['width'],m['y']+.6*m['height'])
        p.mouse.down()
        p.mouse.move(m['x']+.76*m['width'],m['y']+.6*m['height'],steps=6)
        p.mouse.up()
        assert abs(int(p.locator('#corte').input_value())-76)<=1
        resultados.append(dict(titulo=p.locator('#titulo').inner_text(),ancho=round(m['width'],1),alto=round(m['height'],1)))
        if w==1440 and n in (0,3):
            p.locator('#mitad').click()
            p.evaluate('cortar('+('26' if n==3 else '8')+')')
            p.evaluate('window.scrollTo(0,0)')
            p.screenshot(path=str(raiz/'Vistas'/('Comparador_'+str(n)+'.png')))
    assert not errores,errores
    p.close()
    return resultados
def verificar():
    j={'sha256':hashlib.sha256((raiz/'Comparar.html').read_bytes()).hexdigest(),'vinculos':vinculos(),
       'pruebas':'Carga local, imágenes, ancho sin desborde, enlaces, selección de vista, tres botones de corte, teclado y arrastre directo.',
       'resoluciones':{}}
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'))
        j['chromium']=b.version
        for w,h in [(1440,1010),(390,844)]:
            j['resoluciones'][str(w)+'x'+str(h)]=medir(b,w,h)
        b.close()
    (raiz/'Visor.json').write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(j['vinculos'])
if __name__=='__main__':verificar()
