"""Contraste de la entrega compacta de Trigo 5 sin servidor externo."""
from browser import *
from zipfile import ZipFile
from hashlib import sha256
import sys
ruta=BASE/'Web'/'Solar'
ruta.mkdir(parents=True,exist_ok=True)
f=Path(sys.argv[1])
with ZipFile(f)as z:
 assert not z.testzip()
 contenido=z.read('Abrir_Trigo_5.html')
 assert contenido==(BASE.parent/'Arte/Trigo/Solar/Trigo_5.html').read_bytes()
 evidencias=json.loads(z.read('Datos/estratos.json'))
with sync_playwright()as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
 salida=dict(sha256=sha256(f.read_bytes()).hexdigest(),chromium=b.version,grupos=evidencias['superiores'],controles=[])
 for w,h in [(1440,935),(390,844)]:
  a=b.new_page(viewport={'width':w,'height':h})
  errores=[]
  a.on('pageerror',lambda e:errores.append(str(e)))
  accesos=[]
  def resolver(r):
   if r.request.resource_type=='document':r.fulfill(body=contenido,status=200,content_type='text/html; charset=utf-8')
   else:accesos.append(r.request.url);r.abort()
  a.route('**/*',resolver)
  a.goto('http://127.0.0.1:8401/Trigo_5.html')
  def foto(s):
   a.evaluate("document.fonts.ready")
   assert a.evaluate('document.documentElement.scrollWidth<=innerWidth'),(s,w)
   a.screenshot(path=str(ruta/(str(w)+'_'+s+'.jpg')),quality=93,full_page=w<480)
  a.wait_for_function('()=>[...document.images].every(i=>i.complete&&i.naturalWidth>900)')
  s=a.evaluate('D.puntos.length')
  assert s==106
  foto('Llegada')
  a.locator('#antes').click();assert a.locator('#barrido').input_value()=='1000'
  a.locator('#despues').click();assert a.locator('#barrido').input_value()=='0'
  a.locator('#partir').click()
  a.locator('button[data-v="datos"]').click()
  assert a.locator('#par>option').count()==6
  def firma():return sha256(a.locator('canvas').screenshot()).hexdigest()
  cubos=[]
  for i in range(6):
   a.select_option('#par',str(i))
   cubos.append(firma())
  assert len(set(cubos))==6
  a.select_option('#par','3')
  a.evaluate('window.scrollTo(0,0)')
  foto('Nube')
  a.locator('canvas').press('ArrowLeft')
  assert firma()!=cubos[3]
  a.locator('#planta').click()
  vistas=[]
  for i in ['antes','','despues']:
   a.locator('[data-m="'+i+'"]').click();vistas.append(firma())
  assert len(set(vistas))==3
  a.locator('button[data-v="fotos"]').click()
  a.wait_for_function('()=>[...document.images].every(i=>i.complete&&i.naturalWidth===1280&&i.src.startsWith("data:image/png"))')
  a.evaluate('window.scrollTo(0,0)')
  foto('Vuelos')
  a.locator('#barrido').press('ArrowRight');assert a.locator('#barrido').input_value()=='501'
  a.locator('[data-ir="calle"]').click()
  assert not errores and not accesos,(errores,accesos)
  salida['controles'].append(dict(pantalla=[w,h],cantidad=s,pulsos=len(cubos),modos=len(vistas),teclado=True,fotos=True,errores=errores,red=accesos))
  print(w,h,'OK',flush=True)
  a.close()
 b.close()
(ruta/'prueba.json').write_text(json.dumps(salida,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
