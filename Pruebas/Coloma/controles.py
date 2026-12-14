"""Contraste de foco y lectura con ratón, teclado y mando estándar simulado."""
import hashlib,json,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
A=D.parents[1]/'Arte/Coloma'
sys.dont_write_bytecode=True
sys.path.insert(0,str(A))
from compilar import guion
U='http://127.0.0.1:8397/Consulta.html'
def sha(b):return hashlib.sha256(b).hexdigest()
def antecedente():
 # Plantilla y eventos previos. Los datos de la misión, los folios y el mapa
 # permanecieron idénticos y se comprueba la firma antes de arrancar.
 interface=(A/'interfaz.js').read_text()
 assert guion().endswith(interface)
 codigo=guion()[:-len(interface)]+(D/'Antecedente/Interfaz.txt').read_text()
 t=(D/'Antecedente/Plantilla.txt').read_text()
 b=t.replace('<!-- GUION -->','<script>\n"use strict";\n'+codigo+'\n</script>').encode()
 assert sha(b)==json.loads((D/'Antecedente/Cuaderno.json').read_text())['sha256']
 return b
INYECCION="""if(window===window.top){
 const m={mapping:'standard',connected:true,index:0,id:'Ensayo local',axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false}))}
 window.pruebaMando=m
 Object.defineProperty(navigator,'getGamepads',{configurable:true,value:()=>[m.connected?m:null]})
 window.pulsarPrueba=async({teclas=[],ejes={},cuadros=3})=>{
  for(let i=0;i<17;i++)m.buttons[i].pressed=teclas.includes(i)
  m.axes=m.axes.map((e,i)=>ejes[i]||0)
  for(let i=0;i<cuadros;i++)await new Promise(requestAnimationFrame)
 }
}"""
def pagina(b,src,errores,mando=False):
 p=b.new_page(viewport={'width':960,'height':540},device_scale_factor=1,offline=True)
 p.on('pageerror',lambda err:errores.append(str(err)))
 def servir(r):
  if r.request.url==U:return r.fulfill(status=200,content_type='text/html; charset=utf-8',body=src)
  errores.append(r.request.url);r.abort()
 p.route('**/*',servir)
 if mando:p.add_init_script(INYECCION)
 p.set_default_timeout(5600)
 p.goto(U)
 return p
def foco(p):
 return p.evaluate("()=>{const e=document.activeElement;return e.id||e.dataset.accion||e.dataset.tab||e.tagName}")
def etapa(p):return p.locator('#pregunta').get_attribute('data-etapa')
def pasos(p):
 return p.evaluate("""()=>{const ns='sepulveda.coloma.consulta.v1.'
 const i=localStorage.getItem(ns+'seleccion')||'0'
 return JSON.parse(localStorage.getItem(ns+i)||'{}').pasos||[]}""")
def teclado(b,src,errores):
 p=pagina(b,src,errores)
 def sel(k):p.locator(k).click()
 cuenta={}
 def elegir(k):
  n=0
  while foco(p)!=k:
   p.keyboard.press('Tab');n+=1
   assert n<=34,(k,foco(p))
  cuenta[k]=n
  p.keyboard.press('Enter')
 sel('button[data-tab="ejercicio"]')
 for k in ['vender','ofrecer','sancha','buscar-nuno','leer']:elegir(k)
 f=p.frame_locator('#lector')
 f.get_by_text('Edición de 1953 · §49').wait_for()
 f.locator('#cerrar').focus();p.keyboard.press('Escape')
 p.wait_for_function("()=>!document.getElementById('folio').open")
 trasLibro=foco(p)
 elegir('entre')
 assert len(pasos(p))==6
 sel('#aMapa');sel('button[data-i="4"]');sel('#destacar')
 sel('button[data-tab="ejercicio"]')
 trasMapa=foco(p)
 assert len(pasos(p))==6
 elegir('union');elegir('extension')
 sel('[data-accion="reserva"]')
 assert etapa(p)=='destino'and len(pasos(p))==9
 p.reload();sel('button[data-tab="ejercicio"]')
 assert etapa(p)=='destino'and len(pasos(p))==9
 elegir('nuno')
 assert etapa(p)=='fin'and len(pasos(p))==10
 resultado={'sha256':sha(src),'foco_cerrar_folio':trasLibro,'foco_volver_mapa':trasMapa,'tab_hasta_opcion':cuenta,'pasos':pasos(p)}
 print(resultado,flush=True)
 p.close()
 return resultado
def mando(b,src,errores):
 p=pagina(b,src,errores,True)
 def enviar(*teclas,ejes=None,n=2):
  p.evaluate('async datos=>window.pulsarPrueba(datos)',{'teclas':teclas,'ejes':ejes or {},'cuadros':n})
 def pulsar(*teclas,n=2):
  enviar(*teclas,n=n)
  enviar()
 def requerido(k):assert foco(p)==k,(k,foco(p),pasos(p))
 def accion(k,i=1,n=2):
  requerido('pregunta')
  for j in range(i):pulsar(13)
  requerido(k)
  previos=pasos(p);pulsar(0,n=n);assert pasos(p)==previos+[k]
 def foto(n):p.screenshot(path=str(D/(n+'.png')))
 enviar(n=4);pulsar(3)
 requerido('pregunta')
 pulsar(0,n=6)
 assert not pasos(p)
 pulsar(13,0)
 requerido('guardar');assert not pasos(p)
 pulsar(2)
 f=p.frame_locator('#lector')
 def articulo(k):
  f.get_by_text('Edición de 1953 · §'+str(k)).wait_for()
 articulo(49)
 pulsar(15);articulo(35)
 f.locator('button[data-num="99"]').click();articulo(99)
 pulsar(15);articulo(98);pulsar(1)
 requerido('guardar')
 # Una pulsación mantenida guarda únicamente la primera decisión.
 pulsar(0,n=11);assert pasos(p)==['guardar']
 requerido('pregunta')
 pulsar(13)
 requerido('ofrecer')
 pulsar(3)
 requerido('mapa')
 antes=p.locator('#mapa').get_attribute('viewBox')
 pulsar(7)
 ampliado=p.locator('#mapa').get_attribute('viewBox')
 assert antes!=ampliado
 enviar(ejes={'0':.7,'1':-.7},n=5);enviar()
 assert p.locator('#mapa').get_attribute('viewBox')!=ampliado
 pulsar(15)
 assert p.locator('#orden button[aria-pressed="true"]').count()==1
 pulsar(1)
 requerido('ofrecer')
 assert pasos(p)==['guardar']
 pulsar(0);accion('sancha');accion('oir',2)
 accion('entre',2);accion('union',3);accion('extension')
 accion('reserva',3,n=10)
 assert etapa(p)=='destino'
 foto('Destino')
 fase=pasos(p)
 pulsar(0,n=7);assert pasos(p)==fase
 # Desconectar y reconectar con A apretado no acepta el aviso.
 pulsar(13);requerido('lope')
 p.evaluate("()=>{pruebaMando.connected=false;dispatchEvent(new Event('gamepaddisconnected'))}")
 enviar(0)
 p.evaluate("()=>{pruebaMando.connected=true;dispatchEvent(new Event('gamepadconnected'))}")
 enviar(0,n=7);enviar()
 assert pasos(p)==fase
 p.reload();enviar(n=4);pulsar(3)
 requerido('pregunta');assert etapa(p)=='destino'and pasos(p)==fase
 accion('sol',2);assert etapa(p)=='fin'
 final=pasos(p)
 pulsar(8);assert p.locator('#resumen details').get_attribute('open')is not None
 for i in range(16):
  if foco(p)=='nuevo':break
  pulsar(13)
 requerido('nuevo');pulsar(0);requerido('cancelar')
 pulsar(1);assert pasos(p)==final
 requerido('nuevo');pulsar(0);pulsar(15);requerido('confirmar')
 pulsar(0);requerido('pregunta');assert not pasos(p)
 pulsar(15);requerido('perfil')
 assert p.locator('#perfil').input_value()=='0'
 pulsar(15);assert p.locator('#perfil').input_value()=='1'
 pulsar(0);requerido('pregunta')
 accion('vender',2);accion('martin')
 accion('buscar-nuno',2);accion('leer')
 articulo(49);pulsar(1);requerido('pregunta')
 p.keyboard.press('ArrowUp');requerido('picazos')
 p.keyboard.press('ArrowUp');requerido('entre')
 pulsar(3);requerido('mapa');p.keyboard.press('Escape');requerido('entre')
 pulsar(0);accion('union',3);accion('extension');accion('reserva',3);accion('nuno',3)
 assert etapa(p)=='fin'and 'Nuño' in p.locator('#frase').inner_text()
 segundo=pasos(p)
 pulsar(5);assert p.locator('#fuentes').is_visible()
 pulsar(4);requerido('pregunta')
 assert pasos(p)==segundo
 for w in [375,960,1366]:
  p.set_viewport_size({'width':w,'height':720})
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  pulsar(2);articulo(49);pulsar(1)
 p.close()
 return {'origen':'Gamepad API estándar simulada en Chromium. No se conectó un dispositivo físico.',
   'sin_venta':final,'venta':segundo,'en_espera':fase,'anchuras':[375,960,1366],
   'controles':['A sólo en foco','A sostenido','pulsación simultánea','reconexión con A','cruceta y ratón en facsímil',
   'regreso a respuesta desde mapa y folio','zoom y movimiento','cambio explícito de perfil','revisión y reinicio confirmados','aviso después de recarga']}
def probar():
 informe={'errores':[]}
 src=(A/'Cuaderno.html').read_bytes()
 with sync_playwright()as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--disable-dev-shm-usage','--disable-gpu','--no-sandbox'])
  informe['navegador']=b.version
  x,y=[teclado(b,doc,informe['errores'])for doc in [antecedente(),src]]
  assert x['pasos']==y['pasos']
  assert x['tab_hasta_opcion']['entre']==9 and x['tab_hasta_opcion']['union']==8
  assert y['tab_hasta_opcion']['entre']==2 and y['tab_hasta_opcion']['union']==3
  informe.update(antes=x,despues=y,mando=mando(b,src,informe['errores']))
  b.close()
 assert not informe['errores'],informe['errores']
 (D/'Controles.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2)+'\n')
 print('Teclado, ratón y mando simulado verificados')
if __name__=='__main__':probar()
