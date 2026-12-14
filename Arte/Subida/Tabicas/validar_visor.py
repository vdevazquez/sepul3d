"""Comprueba el visor con sus propios bytes servidos en memoria. Todas las conexiones hacia la red están bloqueadas."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,os,tempfile,zipfile,json,sys
D=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def comprobar(b,r,v):
    paginas=[]
    for w,h in [(1250,840),(390,844)]:
        p=b.new_page(viewport=dict(width=w,height=h))
        errores=[];p.on('pageerror',lambda err:errores.append(str(err)))
        base='http://127.0.0.1:7787/'
        html=base+r.name
        fotos={base+f.relative_to(r.parent).as_posix():f for f in (r.parent/'Apoyo').glob('*.png')}
        def servir(q):
            url=q.request.url
            if url==html:q.fulfill(body=r.read_bytes(),content_type='text/html;charset=utf-8')
            elif url in fotos:q.fulfill(body=fotos[url].read_bytes(),content_type='image/png')
            else:q.abort()
        p.route('**/*',servir)
        p.goto(html,wait_until='load')
        assert not errores,errores
        n=p.locator('#escenas button').count()
        assert n==v
        estado=p.evaluate('''async()=>{
          const buttons=document.querySelectorAll('#escenas button'),pruebas=[]
          for(const b of buttons){
           b.click()
           await Promise.all([...document.images].map(i=>i.decode()))
           const medidas=[...document.images].map(i=>[i.naturalWidth,i.naturalHeight])
           if(!el('error').hidden||medidas.some(x=>x[0]!==1024||x[1]!==576))throw Error('Fallo de carga')
           for(const [k,v]of [['todo',100],['nada',0],['mitad',50]]){
             el(k).click()
             if(+el('cursor').value!==v)throw Error('Fallo del comparador')
           }
           pruebas.push(b.textContent)
          }
          document.querySelectorAll('details').forEach(t=>t.open=true)
          return {pruebas,ancho:document.documentElement.scrollWidth}
        }''')
        assert estado['ancho']==w,(estado,w)
        p.locator('#cursor').focus();p.keyboard.press('ArrowRight')
        assert p.locator('#cursor').input_value()=='51'
        q=p.locator('#foto').bounding_box()
        p.mouse.move(q['x']+.5*q['width'],q['y']+.5*q['height']);p.mouse.down()
        p.mouse.move(q['x']+.21*q['width'],q['y']+.5*q['height']);p.mouse.up()
        assert abs(int(p.locator('#cursor').input_value())-21)<=1
        assert not errores
        paginas.append(estado|dict(alto=h,teclado=True,arrastre=True))
        p.close()
    return dict(sha256=digest(r),paginas=paginas)
with sync_playwright()as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--disable-dev-shm-usage'])
    out=dict(chromium=b.version,proyecto=comprobar(b,D/'Comparar.html',7))
    if len(sys.argv)>1:
        z=Path(sys.argv[1])
        with tempfile.TemporaryDirectory()as tmp,zipfile.ZipFile(z)as a:
            assert a.namelist()==['Subida.html']and a.testzip()is None
            h=Path(tmp)/'Subida.html';h.write_bytes(a.read('Subida.html'))
            out['portatil']=comprobar(b,h,5)|dict(sha256_zip=digest(z),bytes_zip=z.stat().st_size)
    b.close()
print(json.dumps(out,ensure_ascii=False,indent=1))
