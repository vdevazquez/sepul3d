from pathlib import Path
import json,hashlib,shutil
from urllib.parse import urlparse,unquote
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
def local(route):
    u=urlparse(route.request.url);f=(D/unquote(u.path).lstrip('/')).resolve()
    if u.hostname!='visor.invalid' or not f.is_relative_to(D) or not f.is_file():route.abort()
    else:route.fulfill(path=f)
z=dict(sha256=hashlib.sha256((D/'Comparar.html').read_bytes()).hexdigest(),pruebas=[])
with sync_playwright()as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    z['motor']=b.version
    for w,h in [(1440,960),(390,844)]:
        a=b.new_page(viewport={'width':w,'height':h});a.route('**/*',local)
        fallos=[];a.on('pageerror',lambda e:fallos.append(str(e)))
        a.goto('https://visor.invalid/Comparar.html')
        for j in range(5):
            a.locator('button').nth(j).click()
            a.evaluate('async()=>Promise.all([...document.images].map(i=>i.decode()))')
            assert a.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert a.locator('button[aria-pressed=true]').count()==1
            if j<3:
                r=a.locator('#fotos').bounding_box()
                a.mouse.move(r['x']+r['width']*.6,r['y']+r['height']*.5)
                a.mouse.down()
                a.mouse.move(r['x']+r['width']*.25,r['y']+r['height']*.5,steps=5)
                a.mouse.up()
                assert abs(int(a.locator('#cortina').input_value())-25)<=1
                if j==1 and w==1440:
                    a.screenshot(path=str(D/'Vistas'/'Ficha.png'))
            z['pruebas'].append([w,h,j])
        assert not fallos,fallos
        a.close()
    b.close()
(D/'Visor.json').write_text(json.dumps(z,indent=1))
