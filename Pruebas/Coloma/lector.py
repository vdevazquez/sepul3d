"""Compueba los cuatro pasajes del lector local, pestaña e iframe sin red."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,json,os
D=Path(__file__).resolve().parent
M=D.parents[1]/'Arte/Coloma/Manuscrito'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def probar():
 ruta=M/'Lector.html'
 errores=[];red=[]
 ficha=json.loads((M/'Procedencia.json').read_text())
 assert len(ficha['folios'])==3
 for f in ficha['folios']:assert f['sha256']==sha(M/f['archivo'])
 r=dict(lector=sha(ruta),imagenes=[f['sha256'] for f in ficha['folios']],archivos=[],red=red,errores=errores)
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--disable-dev-shm-usage','--disable-gpu','--no-sandbox'])
  a=b.new_page(viewport=dict(width=1366,height=810),device_scale_factor=1,offline=True)
  a.set_default_timeout(3900)
  a.on('pageerror',lambda e:errores.append(str(e)))
  def route(req):
   if req.request.url.split('#')[0]=='http://127.0.0.1:8397/Lector.html':return req.fulfill(status=200,content_type='text/html; charset=utf-8',body=ruta.read_text())
   red.append(req.request.url);req.abort()
  a.route('**/*',route)
  r['chromium']=b.version
  a.goto('http://127.0.0.1:8397/Lector.html#98')
  for n,margen,face in [(98,97,'20v'),(49,49,'11r'),(35,35,'7r'),(99,98,'20v')]:
   a.locator(f'[data-num="{n}"]').click()
   assert a.locator('#margen').inner_text().endswith(str(margen)) and face in a.locator('#local').inner_text().lower()
   assert a.evaluate("document.getElementById('scan').getAttribute('href').startsWith('data:image/jpeg;base64,')")
   assert a.evaluate("document.body.scrollWidth <= innerWidth+1")
   if n==98:a.screenshot(path=str(D/'Aro.png'),full_page=True)
   if n==49:a.screenshot(path=str(D/'Palomas.png'),full_page=True)
   a.locator('#marca').click()
   assert a.locator('#guia').is_visible()
   old=a.locator('#lupa').get_attribute('viewBox')
   a.locator('#entero').click()
   assert a.locator('#lupa').get_attribute('viewBox')!=old
   a.locator('#lupa').focus();a.keyboard.press('Home');assert a.locator('#lupa').get_attribute('viewBox')==old
   a.locator('#mas').click();b1=a.locator('#lupa').get_attribute('viewBox')
   assert b1!=old
   a.locator('#lupa').focus();a.keyboard.press('ArrowDown');assert a.locator('#lupa').get_attribute('viewBox')!=b1
   r['archivos'].append(dict(edicion=n,margen=margen,folio=face))
  a.set_viewport_size(dict(width=375,height=720));a.goto('http://127.0.0.1:8397/Lector.html#35')
  assert a.locator('#edicion').inner_text().endswith('§35') and a.evaluate('document.body.scrollWidth <= innerWidth+1')
  r['movil']=True
  a.goto('about:blank');a.set_viewport_size(dict(width=1024,height=640))
  a.set_content('<iframe id="prueba" style="width:95vw;height:90vh" sandbox="allow-scripts allow-downloads"></iframe>')
  a.evaluate("""html=>{window.avisos=[];window.elegidos=[];addEventListener('message',e=>{if(e.source===prueba.contentWindow){avisos.push(e.data.tipo);if(e.data.tipo==='folio-elegido')elegidos.push(e.data.articulo)}});prueba.srcdoc=html}""",ruta.read_text())
  a.wait_for_function("avisos.includes('folio-listo')")
  a.evaluate("prueba.contentWindow.postMessage({tipo:'folio',articulo:49},'*')")
  f=a.frame_locator('#prueba')
  f.get_by_text('Edición de 1953 · §49').wait_for()
  a.evaluate("prueba.contentWindow.postMessage({tipo:'folio',articulo:'invalido'},'*')")
  assert f.locator('#edicion').inner_text().endswith('§49')
  f.locator('[data-num="99"]').click()
  a.wait_for_function('elegidos.join(",")==="98,49,99"')
  r['elegidos']=a.evaluate('elegidos')
  f.locator('#cerrar').click()
  a.wait_for_function("avisos.includes('cerrar-folio')")
  f.locator('#lupa').focus();a.keyboard.press('Escape')
  a.wait_for_function("avisos.filter(x=>x==='cerrar-folio').length===2")
  r['iframe']=a.evaluate('avisos')
  assert not errores and not red,(errores,red)
  b.close()
 (D/'Lector.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
 print(r)
if __name__=='__main__':probar()
