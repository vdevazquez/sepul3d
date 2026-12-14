"""Genera y prueba el comparador local. Solo usa las capturas del banco U."""
from pathlib import Path
import os,sys,json
from control import leer,h,D,imagenes,guardar
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
def generar():
 datos=leer(D/'Control.json')
 base=leer(D/'CalleH05/Registro.json')
 assert base['invertir']and base['html']=='b12390f76c1128892853c9e2a1b6fa197dc283cf540e0188d57ea77837f79ca2'
 filas=imagenes('CalleH05','U')
 assert [t[1]for t in filas]==[66,176,282]
 assert all(f[3]>f[2]for f in filas)
 plantilla=(D/'vista.html.in').read_text()
 pagina=D/'Ramal.html'
 pagina.write_text(plantilla.replace('__DATOS__',json.dumps(base['tomas'],separators=(',',':'))))
 return pagina,filas,base
def navegador():
 html,filas,base=generar()
 recursos={x['imagen'] for f in base['tomas']for x in [f['A'],f['B']]}
 def atender(r):
  s=urlparse(r.request.url).path
  if s=='/Ramal.html':
   r.fulfill(content_type='text/html; charset=utf-8',body=html.read_bytes())
  elif s.startswith('/CalleH05/')and Path(s).name in recursos:
   r.fulfill(content_type='image/jpeg',body=(D/'CalleH05'/Path(s).name).read_bytes())
  else:r.abort()
 with sync_playwright()as pw:
  b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
  p=b.new_page(viewport={'width':1330,'height':790})
  errores=[];p.on('pageerror',lambda err:errores.append(str(err)))
  p.route('**/*',atender)
  p.goto('http://127.0.0.1:8397/Ramal.html')
  cargar=lambda:p.evaluate('()=>Promise.all([...document.images].map(x=>x.decode()))')
  cargar()
  p.screenshot(path='/tmp/comparador-ramal.jpg',quality=93,full_page=True)
  for i,f in enumerate(filas):
   p.locator('#tomas button').nth(i).click()
   cargar()
   assert p.locator('#marco img').count()==2
   assert p.evaluate('()=>[...document.images].every(x=>x.naturalWidth===1280&&x.naturalHeight===720)')
   for n,u in [('previo','1000'),('actual','0'),('mitad','500')]:
    p.click('#'+n)
    assert p.locator('#separa').input_value()==u
   p.locator('#separa').press('ArrowLeft')
   assert p.locator('#separa').input_value()=='499'
   for valor in ['true','false']:
    p.click('#detalle');assert p.locator('#detalle').get_attribute('aria-pressed')==valor
   assert str(f[1])in p.locator('#instante').inner_text()
  for ancho in (1330,1024,767,375):
   p.set_viewport_size({'width':ancho,'height':800})
   assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth'),ancho
  b.close()
 assert not errores
 resultado={'pagina':h(html),'comparacion':h(D/'CalleH05/Registro.json'),'juego':base['html'],'fotos':len(recursos),
  'anchos':[1330,1024,767,375],'píxeles':filas,'errores':errores}
 guardar(D/'Vista.json',resultado)
 print(resultado)
if __name__=='__main__':
 if '--solo-html'in sys.argv:generar()
 else:navegador()
