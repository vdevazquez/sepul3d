"""Control del comparador de T02 con imágenes locales y en un solo HTML, sin GPU ni red."""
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
        args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage','--renderer-process-limit=1','--disable-background-networking'])
    try:
        for i,p in enumerate(archivos):
            for w,h in [(390,844),(1280,920)]:
                page=b.new_page(viewport=dict(width=w,height=h),device_scale_factor=1)
                errores=[];cargas=[]
                page.on('pageerror',lambda e:errores.append(str(e)))
                def servir(route):
                    u=urlparse(route.request.url)
                    if u.netloc!='t02.test':return route.abort()
                    if u.path=='/':return route.fulfill(status=200,content_type='text/html',body=p.read_bytes())
                    f=(D/u.path.lstrip('/')).resolve()
                    if i==0 and f.parent==D/'Vistas'and f.suffix=='.jpg':
                        cargas.append(f.name)
                        return route.fulfill(status=200,content_type='image/jpeg',body=f.read_bytes())
                    route.abort()
                page.route('**/*',servir)
                page.goto('https://t02.test/')
                n=0
                for a in ('Plaza','Piedra','Puerta'):
                    page.locator('[data-v='+a+']').click()
                    for _ in range(2):
                        page.locator('#lite').click()
                        page.wait_for_function('()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth===960&&i.naturalHeight===540)')
                        assert page.evaluate('document.documentElement.scrollWidth')==w
                        for z in [100,0,50]:
                            page.locator('[data-p="'+str(z)+'"]').click()
                            assert page.locator('#p').input_value()==str(z)
                        page.locator('#p').press('ArrowRight')
                        assert page.locator('#p').input_value()=='51'
                        n+=1
                assert not errores and (len(set(cargas))==9 if i==0 else len(cargas)==0)
                registros.append(dict(ancho=w,alto=h,autonomo=i>0,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                    cambios=n,imagenes_externas=len(set(cargas)),errores=errores))
                page.close()
    finally:b.close()
(D/'Movil.json').write_text(json.dumps(registros,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
print('Pasadas',len(registros))
