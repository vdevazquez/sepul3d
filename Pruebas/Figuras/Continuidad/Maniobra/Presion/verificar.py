"""Prueba de los 16 puntos, ambas instrucciones y las dos frecuencias del plano."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys,json
d=Path(__file__).resolve().parent
base=Path(sys.argv[1]) if len(sys.argv)>1 else d
datos=json.loads((base/'Mapa.json').read_text())['frecuencias']
with sync_playwright()as pw:
 navegador=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
 try:
  p=navegador.new_page(viewport={'width':1280,'height':920})
  errores=[]
  p.on('pageerror',lambda e:errores.append(str(e)))
  p.route('**/*',lambda r:r.abort())
  p.set_content((base/'Mapa.html').read_text())
  p.set_default_timeout(4000)
  if len(sys.argv)>2:p.screenshot(path=str(Path(sys.argv[2])/'PresionWeb.jpg'),quality=91,full_page=True)
  for anchura in (1280,390):
   p.set_viewport_size({'width':anchura,'height':920})
   assert p.evaluate('document.documentElement.scrollWidth')==anchura
   for hz in ['30','60']:
    p.select_option('#frecuencia',hz)
    for m in ['flanco','vuelta']:
     p.select_option('#modo',m)
     assert p.locator('#tabla tr').count()==16
     for j in range(16):
      q=next(v for v in datos[hz]if v['nombre']==m and v['k']==j)
      p.evaluate('j=>document.querySelector("g[data-k=\\\""+j+"\\\"]").dispatchEvent(new MouseEvent("click"))',j)
      assert p.locator('#nombre').inner_text().startswith(str(j)+' · '+q['lugar'])
      assert p.locator('#tramos').locator('.pista').count()==6
      assert p.locator('#tabla tr[aria-selected=true]').locator('td').nth(1).inner_text()==str(q['cuerpos'])
   if len(sys.argv)>2 and anchura==390:p.screenshot(path=str(Path(sys.argv[2])/'PresionMovil.jpg'),quality=90)
  assert not errores,errores
  print('128 vistas comprobadas')
 finally:navegador.close()
