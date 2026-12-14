"""Contrasta la ficha de perfil sin acceso de red y registra la vista inicial."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from hashlib import sha256
from urllib.parse import urlparse
import json, os
D=Path(__file__).resolve().parent
foto=D.parents[5]/'Arte/Subida/PNOA_expedita_2025.jpg'
html=D/'Perfil.html'
pagina='http://127.0.0.1:8397/'+str(html.relative_to(D.parents[5]))
def registro(*rutas):
 return {x.name:sha256(x.read_bytes()).hexdigest() for x in rutas}
def recurso(r):
 path=urlparse(r.request.url).path
 if path=='/'+str(html.relative_to(D.parents[5])):
  r.fulfill(content_type='text/html; charset=utf-8',body=html.read_text())
 elif path=='/'+str(foto.relative_to(D.parents[5])):
  r.fulfill(content_type='image/jpeg',body=foto.read_bytes())
 else:r.abort()
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
 p=b.new_page(viewport={'width':1360,'height':900})
 errores=[];p.on('pageerror',lambda err:errores.append(str(err)))
 p.route('**/*',recurso);p.goto(pagina)
 assert p.locator('#planta circle').count()==67
 assert p.evaluate('()=>performance.getEntriesByType("resource").some(r=>r.name.includes("PNOA_expedita")&&r.decodedBodySize>100)')
 p.screenshot(path=D/'Perfil.jpg',quality=93,full_page=True)
 notas=[]
 for j in range(3):
  bton=p.locator('#cortes button').nth(j)
  bton.click();assert bton.get_attribute('aria-pressed')=='true'
  notas.append(p.locator('#nota').inner_text())
  assert p.locator('#seccion circle').count()>5
  p.uncheck('#puntos');assert p.locator('#planta circle').count()==2
  p.uncheck('#vias');assert p.locator('#planta polygon').count()==0
  p.check('#puntos');p.check('#vias')
  assert p.locator('#planta circle').count()==67 and p.locator('#planta polygon').count()==1
 b.close()
assert len(set(notas))==3 and not errores
q={'sha256':registro(html,foto,D/'Perfil.jpg'),'secciones':notas,'botones':3,'conmutaciones':12,'errores':errores}
(D/'Verificacion.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
print(notas)
