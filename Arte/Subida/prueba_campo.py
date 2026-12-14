"""Prueba de uso móvil y exportación con una foto local de demostración, sin enviar tráfico."""
from pathlib import Path
import tempfile, json, zipfile, subprocess, hashlib, shutil
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
url='http://127.0.0.1:49197/Campo.html'
def page_local(ctx):
 ctx.route(url,lambda r:r.fulfill(path=here/'Campo.html',content_type='text/html; charset=utf-8'))
 return ctx.new_page()
fingerprint=lambda filename:hashlib.sha256(Path(filename).read_bytes()).hexdigest()
testfile=here/'Capturas/Codo_Casa.png'
def canon(text):return json.dumps(text,ensure_ascii=False,indent=2)
def control(browser,td):
 result={'origen':'URL de bucle local interceptada por Playwright sin servidor externo. Chromium bloquea file:// en este entorno.','html_sha256':fingerprint(here/'Campo.html'),'navegador':browser.version}
 ctx=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1,locale='es-ES',permissions=['geolocation'],geolocation={'latitude':41.2976320,'longitude':-3.7495996,'accuracy':7.2},accept_downloads=True)
 ctx.set_default_timeout(3700)
 page=page_local(ctx)
 network=[];errors=[]
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.on('request',lambda r:network.append(r.url) if r.url!=url and r.url.startswith(('http:','https:','ws:','wss:')) else None)
 page.on('console',lambda msg:errors.append(str(msg.text)[:240]) if msg.type=='error' else None)
 page.on('dialog',lambda msg:msg.accept())
 page.goto(url,wait_until='load')
 page.wait_for_timeout(300)
 print('errores',errors)
 assert page.locator('#landmark').inner_text().endswith('Teatro Bretón')
 page.screenshot(path=str(here/'Capturas/Campo_movil.png'))
 widths={}
 for n in (320,360,390,428,768,830,1366):
  page.set_viewport_size({'width':n,'height':844})
  widths[n]=page.evaluate('document.documentElement.scrollWidth')
  assert widths[n]<=n,(n,widths[n])
 result['anchos_sin_desbordamiento_px']=widths
 page.set_viewport_size({'width':390,'height':844})
 page.locator('#ortho23').tap()
 assert '2023' in page.locator('#orthoInfo').inner_text()
 page.locator('#ortho25').tap()
 assert '2025' in page.locator('#orthoInfo').inner_text()
 page.locator('#gps').tap()
 page.locator('#gpsStatus').filter(has_text='Punto azul').wait_for()
 result['precision_simulada']=page.locator('#gpsStatus').inner_text()
 page.locator('#segments button').nth(2).tap()
 assert not page.locator('#gpsStatus').inner_text() and 'Eulogio' in page.locator('#landmark').inner_text()
 page.screenshot(path=str(here/'Capturas/Campo_codo.png'))
 page.locator('#count').fill('1000');page.locator('#next').tap();assert 'Eulogio' in page.locator('#landmark').inner_text()
 page.locator('#count').fill('0');page.locator('#plus').tap();page.locator('#plus').tap();page.locator('#minus').tap()
 assert page.locator('#count').input_value()=='1'
 page.locator('#width').fill('142.7');page.locator('#notes').fill('Prueba <img src=x onerror=alert()>');page.locator('#start').fill('Junta inferior')
 page.locator('#ramp').select_option('Interrumpida')
 page.locator('#measures summary').tap()
 page.locator('#add').tap()
 page.locator('#items input').first.fill('2.433')
 page.locator('#items input').nth(1).fill('16.3')
 page.locator('#des').tap();assert page.locator('#count').input_value()==''
 page.locator('#asc').tap();assert page.locator('#count').input_value()=='1'
 page.reload()
 page.locator('#segments button').nth(2).tap()
 assert page.locator('#count').input_value()=='1'
 assert page.locator('#width').input_value()=='142.7' and page.locator('#ramp').input_value()=='Interrumpida'
 assert page.locator('#items input').first.input_value()=='2.433'
 assert '46' not in page.locator('#summary').inner_text()
 page.locator('#segments button').first.tap()
 for i,v in enumerate([0,2,1,5,4,4,7,1,2,0]):
  page.locator('#count').fill(str(v))
  if i<9:assert '46 peldaños' not in page.locator('#summary').inner_text()
  page.locator('#next').tap()
 assert 'Repite los cortes de DE' in page.locator('#verification').inner_text()
 assert '46 peldaños' in page.locator('#summary').inner_text()
 result['doble_recuento_sintetico']={'diferencia_detectada':page.locator('#verification').inner_text()}
 page.locator('#segments button').nth(1).tap();page.locator('#count').fill('5')
 assert 'coinciden' in page.locator('#verification').inner_text()
 result['doble_recuento_sintetico']['corregido']=page.locator('#verification').inner_text()
 page.locator('#pictures summary').tap();page.locator('#attach').set_input_files(testfile)
 assert page.locator('#zip').is_disabled()
 assert page.locator('#thumbs .thumb').count()==1
 page.locator('#consent').check()
 assert not page.locator('#zip').is_disabled()
 with page.expect_download() as job:page.locator('#zip').tap()
 zfile=td/'paquete.zip';job.value.save_as(zfile)
 with zipfile.ZipFile(zfile) as z:
  assert z.testzip() is None
  members=z.namelist()
  assert members==['Subida.json','DE_bajada/F001.png'],members
  assert z.read(members[1])==testfile.read_bytes()
  q=json.loads(z.read('Subida.json'))
  assert q['pasadas']['CD_subida']['mediciones'][0]['altura_cm']==16.3
  assert q['pasadas']['AB_subida']['resaltos']==0
  assert q['pasadas']['DE_bajada']['fotos_sesion']==[members[1]]
  assert 'Codo_Casa' not in str(q)
  result['ZIP']={'crc':True,'nombres':members,'foto_byte_a_byte':True,'foto_sha256':fingerprint(testfile),'sin_nombre_original':True}
 with page.expect_download() as job:page.locator('#download').tap()
 jfile=td/'datos.json';job.value.save_as(jfile)
 assert json.loads(jfile.read_text())['pasadas']==q['pasadas']
 page.locator('#summary details summary').tap();page.locator('#reset').tap()
 assert page.locator('#count').input_value()==''
 page.locator('#restore').set_input_files(jfile)
 page.locator('#out').filter(has_text='recuperados').wait_for()
 page.locator('#segments button').nth(2).tap()
 assert page.locator('#count').input_value()=='1'
 assert page.locator('#items input').first.input_value()=='2.433'
 assert page.locator('#notes').input_value()=='Prueba <img src=x onerror=alert()>'
 assert not page.locator('#thumbs img').count() and page.locator('#zip').is_disabled()
 result['JSON']={'restaurado':True,'medicion_persistente':True,'fotos_solo_en_memoria':True}
 invalid=td/'invalido.json';q['pasadas']['AB_subida']['resaltos']='-5';invalid.write_text(canon(q))
 page.locator('#restore').set_input_files(invalid)
 page.locator('#out').filter(has_text='No se ha cargado').wait_for()
 result['JSON']['rechazado_negativo']=True
 page.locator('#reset').tap()
 page.reload();assert page.locator('#count').input_value()==''
 ctx.clear_permissions()
 page.evaluate("Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition:(ok,fail)=>fail()}})")
 page.locator('#gps').tap();assert 'no disponible' in page.locator('#gpsStatus').inner_text()
 result['GPS_no_disponible']=True
 result['red_http_ws']=network
 result['errores']=errors
 assert not errors and not network,(errors,network)
 ctx.close()
 ctx=browser.new_context(viewport={'width':1280,'height':1000},locale='es-ES')
 page=page_local(ctx);page.goto(url,wait_until='load')
 page.screenshot(path=str(here/'Capturas/Campo_escritorio.png'))
 page.emulate_media(media='print')
 page.pdf(path=str(here/'Campo.pdf'),print_background=True,prefer_css_page_size=True)
 ctx.close()
 info=subprocess.check_output(['pdfinfo',str(here/'Campo.pdf')]).decode('utf8')
 result['paginas_PDF']=int(next(r for r in info.splitlines() if r.startswith('Pages:')).split(':')[-1])
 txt=subprocess.check_output(['pdftotext','-layout',str(here/'Campo.pdf'),'-']).decode('utf8')
 result['PDF_atribuciones']=txt.count('OpenStreetMap')
 print('PDF',result['paginas_PDF'],result['PDF_atribuciones'])
 assert result['paginas_PDF']==2 and result['PDF_atribuciones']==2
 result['pdf_sha256']=fingerprint(here/'Campo.pdf')
 return result
if __name__=='__main__':
 with sync_playwright() as pw,tempfile.TemporaryDirectory() as d:
  b=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--disable-background-networking','--disable-dev-shm-usage'])
  try: result=control(b,Path(d));(here/'prueba_campo.json').write_text(canon(result)+'\n','utf8');print(canon(result))
  finally:b.close()
