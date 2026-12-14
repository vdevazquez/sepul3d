"""Comprobar que el HTML extraído vive solo y no hace consultas de red."""
from zipfile import ZipFile
from pathlib import Path
from hashlib import sha256
from playwright.sync_api import sync_playwright
from base64 import b64decode
import json,sys,re,shutil,subprocess
R=Path(__file__).resolve().parent
def verificar(arch):
    with ZipFile(arch)as z:
        assert z.testzip() is None
        html=z.read('Abrir_Puertas.html')
        media=json.loads(html.split(b'<script type="application/json" id="datos">')[1].split(b'</script>')[0])
        assert len(media)==19
        for f in [*(R/'Lecturas').glob('*.png'),*(R/'Referencias').glob('*.jpg'),R.parents[4]/'Referencias/Fotografias/vista2017.jpg']:
            raw=b64decode(media[f.name].split(',')[1])
            if media[f.name].startswith('data:image/webp'):
                assert f.parent.name=='Lecturas'
                w=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-i','pipe:0','-f','hash','-pix_fmt','rgb24','-hash','sha256','-'],input=raw,capture_output=True,check=True)
                assert w.stdout.decode().strip()==json.loads((R/'WebP.json').read_text())['archivos'][f.name]['sha_rgb24']
            else:assert raw==f.read_bytes()
    d={'sha256':sha256(arch.read_bytes()).hexdigest(),'bytes':arch.stat().st_size,'html_sha256':sha256(html).hexdigest(),'imagenes':len(media),'ensayos':[]}
    with sync_playwright()as pw:
        navegador=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--disable-dev-shm-usage'])
        d['navegador']=navegador.version
        for w,h in [(1440,900),(390,844)]:
            page=navegador.new_page(viewport={'width':w,'height':h},locale='es-ES')
            err=[];red=[]
            pagina='http://127.0.0.1:7787/Abrir_Puertas.html'
            page.on('console',lambda m:err.append(m.text[:300])if m.type=='error'else None)
            page.on('pageerror',lambda e:err.append(str(e)[:300]))
            def solicitudes(r):
                if r.request.url==pagina:r.fulfill(body=html,content_type='text/html; charset=utf-8')
                else:red.append(r.request.url[:160]);r.abort()
            page.route('**/*',solicitudes);page.goto(pagina,timeout=90000)
            assert page.locator('nav button').count()==7
            for i in range(7):
                page.locator('nav button').nth(i).click()
                for previo in ([False,True]if i not in(3,6)else [False]):
                    if i not in(3,6):page.locator('#anterior'if previo else '#actual').click()
                    assert page.evaluate("""async()=>{const v=[$('izq'),$('der')];await Promise.all(v.map(f=>f.decode()));return v.every(f=>f.naturalWidth===960)&&document.documentElement.scrollWidth===innerWidth}""")
            page.locator('#archivoL').click()
            assert page.evaluate("""async()=>{await $('ampliada').decode();return $('detalle').open&&$('ampliada').naturalWidth===960}""")
            page.keyboard.press('Escape')
            for k in range(4):
                page.locator('details summary').nth(k).click()
                assert page.evaluate('()=>document.documentElement.scrollWidth===innerWidth')
            page.close()
            print(w,h,red,err)
            assert not red and not err
            d['ensayos'].append({'pantalla':[w,h],'variantes':12,'ficha_desplegable':4,'ampliacion':True,'errores':err,'peticiones_red':red})
        navegador.close()
    return d
if __name__=='__main__':
    info=verificar(Path(sys.argv[1]))
    archivo='Control_compacto.json' if '--compacto' in sys.argv else 'Control_zip.json'
    if '--guardar'in sys.argv:(R/archivo).write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
