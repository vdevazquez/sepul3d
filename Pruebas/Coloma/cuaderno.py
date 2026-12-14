"""Prueba sin red de Cuaderno.html desde la copia de trabajo local."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,os,json
D=Path(__file__).resolve().parent
W=D.parents[1]/'Arte/Coloma/Cuaderno.html'
J=D.parent/'Mision/Partidas'
def probar():
 errores=[];red=[]
 res={'sha256':hashlib.sha256(W.read_bytes()).hexdigest(),'errores':errores,'red':red,'casos':[]}
 url='http://127.0.0.1:8397/Coloma.html'
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--disable-dev-shm-usage','--disable-gpu','--no-sandbox'])
  a=b.new_page(viewport=dict(width=1440,height=950),device_scale_factor=1,offline=True)
  a.set_default_timeout(3900);a.on('pageerror',lambda e:errores.append(str(e)))
  def control(req):
   if req.request.url==url:return req.fulfill(status=200,content_type='text/html; charset=utf-8',body=W.read_text())
   red.append(req.request.url);req.abort()
  a.route('**/*',control)
  a.goto(url)
  res['navegador']=b.version
  a.evaluate("localStorage.setItem('testigo_juego','respetar')")
  assert not errores,errores
  def foto(n):a.screenshot(path=str(D/(n+'.png')),full_page=True)
  def pulsar(q):a.locator(q).click()
  def tab(k):pulsar('button[data-tab="'+k+'"]')
  def accion(k):pulsar('[data-accion="'+k+'"]')
  def etapa(k):assert a.locator('#pregunta').get_attribute('data-etapa')==k
  foto('Mapa')
  for i in range(8):
   pulsar(f'button[data-i="{i}"]')
   assert a.locator('#destacar').is_visible()==(i in [1,4,5,6])
   if i==6:
    foto('Union');pulsar('#destacar')
    assert a.locator('#mapa').get_attribute('viewBox')!='0 0 2350 1700'
  a.locator('#mapa').focus();a.keyboard.press('+')
  ru=a.locator('#mapa').get_attribute('viewBox')
  a.keyboard.press('ArrowRight')
  assert a.locator('#mapa').get_attribute('viewBox')!=ru
  a.keyboard.press('Home');assert a.locator('#mapa').get_attribute('viewBox')=='0 0 2350 1700'
  tab('ejercicio');etapa('copia')
  foto('Copia')
  accion('vender')
  assert not a.locator('[data-accion="martin"]').count() and not a.locator('[data-accion="sancha"]').count()
  accion('ofrecer');accion('sancha');etapa('comprador')
  accion('buscar-mencia');a.reload();tab('ejercicio');etapa('comprador')
  assert not a.locator('[data-accion="buscar-mencia"]').count()
  accion('buscar-nuno');accion('leer')
  f=a.frame_locator('#lector')
  f.get_by_text('Edición de 1953 · §49').wait_for()
  f.locator('#cerrar').click()
  etapa('era');accion('calle');accion('entre');etapa('aguas')
  pulsar('#aMapa');assert 'Unión' in a.locator('#nombre').inner_text()
  tab('ejercicio');accion('molinos');accion('union');accion('posee');accion('extension')
  accion('todos');accion('reserva');accion('nuno');etapa('fin')
  assert 'Nuño' in a.locator('#custodia').inner_text()
  res['casos'].append('Venta, Sancha, comprador, recarga, lectura, mapa y rectificación')
  with a.expect_download() as prom:pulsar('#exportar')
  archivo=prom.value
  datos=archivo.path().read_bytes();assert json.loads(datos)['pasos'][-1]=='nuno'
  pulsar('#nuevo');pulsar('#cancelar');etapa('fin')
  pulsar('#nuevo');pulsar('#confirmar');etapa('copia')
  a.locator('#cargar').set_input_files(dict(name='copia.json',mimeType='application/json',buffer=datos))
  a.locator('[data-etapa="fin"]').wait_for()
  res['casos'].append('Exportación, reinicio local y restauración')
  for i in range(1,5):
   a.locator('#perfil').select_option(str(i));etapa('copia');accion('guardar')
   if i==3:assert not a.locator('[data-accion="martin"]').count()
   accion('sancha' if i==3 else 'martin');accion('oir');etapa('era')
   assert 'Lope' in a.locator('#voz').inner_text()
   for k in ['entre','union','extension','reserva','sol']:accion(k)
   etapa('fin')
   res['casos'].append('Alba '+str(i+1)+' · Lope, original conservado y aviso a Sol')
  a.locator('#importar').set_input_files(str(next(J.glob('02_*'))))
  a.get_by_text('Hace falta una partida',exact=False).wait_for();etapa('fin')
  a.locator('#importar').set_input_files(str(next(J.glob('08_*'))))
  a.get_by_text('Partida leída.',exact=False).wait_for();etapa('copia')
  assert 'Debes a Sol un viaje' in a.locator('#memoria').inner_text()
  a.locator('#cargar').set_input_files(dict(name='imposible.json',mimeType='application/json',buffer=b'{"version":1,"origen":{},"pasos":["reserva"]}'))
  a.get_by_text('Archivo incompatible.',exact=False).wait_for();etapa('copia')
  assert a.evaluate("localStorage.getItem('testigo_juego')")== 'respetar'
  res['casos'].append('Importar 08, rechazar 02 y detectar cotejo manipulado')
  accion('guardar');accion('martin');a.reload();tab('ejercicio');etapa('rubrica')
  assert a.locator('#perfil').input_value()=='5'
  a.locator('#perfil').select_option('3');a.reload();tab('ejercicio');etapa('fin')
  assert a.locator('#perfil').input_value()=='3'
  a.locator('#perfil').select_option('5');etapa('rubrica')
  res['casos'].append('Recuperar consulta importada, seleccionar otra, recargar y volver al registro importado')
  a.evaluate("localStorage.setItem('sepulveda.coloma.consulta.v1.5','{malformado')")
  a.reload();tab('ejercicio');etapa('fin')
  assert a.locator('#perfil').input_value()=='0'
  res['casos'].append('Descartar registro local inválido y mantener los otros perfiles')
  # Los nueve puntos de capítulo y el décimo JSON exportado desde el juego.
  # Se comprueba la notificación nueva para que dos rechazos seguidos no
  # reutilicen el texto de la importación anterior.
  base=json.loads((D/'Lectura.json').read_text())['entradas']
  res['lecturas']={}
  clave='sepulveda.coloma.consulta.v1.5'
  def importar(archivo):
   a.evaluate('''()=>{
     window.importacionCompletada=false
     const aviso=document.getElementById("aviso")
     const ob=new MutationObserver(()=>{ob.disconnect();window.importacionCompletada=true})
     ob.observe(aviso,{childList:true,characterData:true,subtree:true})
   }''')
   a.locator('#importar').set_input_files(archivo)
   a.wait_for_function('()=>window.importacionCompletada')
   return a.locator('#aviso').inner_text()
  def almacenamiento():return a.evaluate('()=>Object.fromEntries(Object.entries(localStorage))')
  for nombre,prevista in base.items():
   anterior=almacenamiento()
   fuente=(D/nombre).read_bytes()
   q=json.loads(fuente)
   aviso=importar(str((D/nombre).resolve()))
   if prevista['alba']is None:
    assert 'Hace falta una partida' in aviso
    assert almacenamiento()==anterior
    etapa('fin')
    memoria=None
   else:
    assert 'Partida leída.' in aviso
    etapa('copia')
    assert a.locator('#perfil').input_value()=='5'
    registro=json.loads(almacenamiento()[clave])
    assert set(registro)=={'origen','pasos','version'}and registro['pasos']==[]
    memoria=registro['origen']
    assert memoria==prevista['alba']
    assert a.locator('#alba span').all_inner_texts()==['Día '+str(memoria['dia']),str(memoria['pan'])+' hogazas',str(memoria['cola'])+' en la fila']
    accion('guardar')
    assert bool(a.locator('[data-accion="martin"]').count())==memoria['martin']
    assert bool(a.locator('[data-accion="sancha"]').count())==memoria['cliente']
    a.reload();tab('ejercicio');etapa('compania')
    assert json.loads(almacenamiento()[clave])==dict(registro,pasos=['guardar'])
   res['lecturas'][nombre]={'plano':q['plano'],'alba':memoria}
   assert (D/nombre).read_bytes()==fuente and almacenamiento()['testigo_juego']=='respetar'
  assert res['lecturas']==base
  res['casos'].append('Seis capítulos abiertos conservan el ejercicio. Cuatro albas importan las trece consecuencias y sobreviven a una decisión y una recarga')
  notas=a.locator('#memoria').inner_text()
  assert all(n in notas for n in ['Callaste','retiró el adelanto','recuperado en parte','Debes a Sol un viaje'])
  foto('Reparada')
  accion('martin');accion('oir')
  for k in ['entre','union','extension','reserva','lope']:accion(k)
  etapa('fin')
  a.reload();tab('ejercicio');etapa('fin')
  assert json.loads(almacenamiento()[clave])['origen']==memoria
  res['casos'].append('La devolución tardía exportada mantiene la hornada de ocho, cuatro personas en la fila y el viaje pendiente tras cerrar el ejercicio')
  # La copia sin fecha se permite como legado. La reparación no se adelanta.
  del q['s']['diaDevolucionTardia']
  def copia():return dict(name='antigua.json',mimeType='application/json',buffer=json.dumps(q).encode())
  assert 'Partida leída.' in importar(copia())
  etapa('copia')
  assert 'falta la fecha' in a.locator('#memoria').inner_text()
  assert a.locator('#alba span').all_inner_texts()==['Día 3','3 hogazas','7 en la fila']
  anterior=almacenamiento()
  q['s']['diaDevolucionTardia']=4
  assert 'Hace falta una partida' in importar(copia())
  assert almacenamiento()==anterior
  res['casos'].append('Una copia antigua sin día de entrega conserva la última hornada probada. Una fecha de mañana se rechaza sin modificar la consulta')
  tab('fuentes')
  for k in ['Agua_OSM','Relieve_MDT25']:
   with a.expect_download() as prom:pulsar(f'[data-capa="{k}"]')
   assert prom.value.path().read_bytes()==(W.parent/(k+'.json')).read_bytes()
  res['casos'].append('Exportación idéntica de agua ODbL y bandas del terreno CC BY 4.0')
  a.set_viewport_size(dict(width=375,height=740))
  for k in ['mapa-panel','ejercicio','fuentes']:
   tab(k)
   assert a.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),(k,a.evaluate('document.documentElement.scrollWidth'))
  tab('mapa-panel');pulsar('button[data-i="6"]');foto('Movil')
  res['casos'].append('Tres vistas a 375 px de anchura')
  assert not errores and not red,(errores,red)
  b.close()
 (D/'Cuaderno.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
 print(res)
if __name__=='__main__':probar()
