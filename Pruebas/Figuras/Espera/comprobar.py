"""Abre el comparador sin red. El recurso solicitado se limita a esta carpeta."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
import json, mimetypes, os, sys
raiz=Path(__file__).resolve().parent
def leer(ruta):
    url=urlsplit(ruta.request.url)
    p=(raiz/url.path.lstrip('/')).resolve()
    if url.hostname!='127.0.0.1' or not p.is_relative_to(raiz) or p.suffix not in {'.html','.jpg'}:
        return ruta.abort()
    ruta.fulfill(status=200,body=p.read_bytes(),content_type=mimetypes.guess_type(p)[0] or 'text/plain')
with sync_playwright()as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    resultados=[]
    try:
        for w,h in [(1366,920),(390,844)]:
            p=b.new_page(viewport={'width':w,'height':h})
            errores=[]
            p.on('pageerror',lambda e:errores.append(str(e)))
            p.route('**/*',leer)
            p.goto('http://127.0.0.1:8137/Comparar.html')
            for k in ['09','09_primera','09_mirada','09_suave','07','08','10','mesa']:
                p.select_option('#vista',k)
                p.evaluate('()=>Promise.all([...document.images].map(i=>i.decode()))')
                ancho,activos=p.evaluate('()=>[document.documentElement.scrollWidth,[nuevo.naturalWidth,viejo.naturalWidth]]')
                assert ancho==w and activos==([1640]*2 if k=='mesa' else [1280]*2)
                p.click('#inicio')
                assert p.input_value('#corte')=='100'
                p.click('#fin')
                assert p.input_value('#corte')=='0'
                p.focus('#corte')
                p.keyboard.press('ArrowRight')
                assert p.input_value('#corte')=='1'
                c=p.locator('#marco').bounding_box()
                p.mouse.click(c['x']+c['width']*.45,c['y']+c['height']*.5)
                assert abs(int(p.input_value('#corte'))-45)<=1
                if len(sys.argv)>1 and k=='09':p.screenshot(path=str(Path(sys.argv[1])/('Comparador'+str(w)+'.png')))
                resultados.append({'ancho':w,'alto':h,'vista':k,'imagenes':activos})
            assert not errores,errores
            p.close()
        print(len(resultados),'vistas revisadas')
    finally:
        b.close()
