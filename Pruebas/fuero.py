"""Abre el facsímil desde la partida, valida las copias y vuelve al mismo instante de juego."""
from browser import *
import sys,hashlib
tag=sys.argv[1] if len(sys.argv)>1 else 'Actual'
nombre=os.getenv('JUEGO','Jugar.html')
out=BASE/'Web'/'Fuero'/tag
out.mkdir(parents=True,exist_ok=True)
carpeta=BASE.parent/'Arte/Coloma/Manuscrito'
fichas=json.loads((carpeta/'Pasajes.json').read_text())
folios={q['folio']:q for q in json.loads((carpeta/'Procedencia.json').read_text())['folios']}
registro={'juego':hashlib.sha256((BASE.parent/'PrototipoWeb'/nombre).read_bytes()).hexdigest(),'lector':hashlib.sha256((carpeta/'Lector.html').read_bytes()).hexdigest(),'casos':[]}
def caso(estado,texto):
 assert estado,texto
 print('OK',texto,flush=True)
 registro['casos'].append(texto)
with sync_playwright() as pw:
 b,a=abrir(pw,1440,810,game=nombre)
 errores=[]
 a.on('pageerror',lambda e: errores.append(str(e)))
 a.on('console',lambda msg:errores.append(msg.text) if msg.type=='error' else None)
 a.set_default_timeout(120000)
 a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=120000)
 a.evaluate("game.w.data.lab=true;game.applyLayers();game.w.updateNPCs();game.draw(0,true)")
 a.keyboard.press('j')
 a.screenshot(path=str(out/'Diario.jpg'),quality=92)
 antes=a.evaluate('game.w.data')
 a.get_by_text('Consultar el Fuero · El aro').first.click()
 marco=a.frame_locator('dialog#fuero iframe')
 def lee(n):
  marco.locator('button[data-num="'+str(n)+'"][aria-pressed="true"]').wait_for(state='visible')
  art=fichas[str(n)]
  return (marco.locator('#titulo').inner_text()==art['tema'] and
   marco.locator('#margen').inner_text().endswith(art['margen']) and
   marco.locator('#edicion').inner_text().endswith('§'+str(n)))
 caso(lee(98),'La entrada del diario muestra el aro en §98, margen 97')
 caso(a.evaluate('game.fuero.activo&&game.menu==="book"'),'El diario permanece abierto detrás de la consulta')
 for n in (98,99,49,35):
  marco.locator(f'[data-num="{n}"]').click()
  caso(lee(n),'Correspondencia de la edición y la copia en §'+str(n))
  marco.locator('#marca').click()
  marco.locator('#guia').wait_for(state='visible')
  a.screenshot(path=str(out/f'Folio_{n}.jpg'),quality=94)
  caja=marco.locator('#lupa').get_attribute('viewBox')
  marco.locator('#mas').click()
  caso(caja!=marco.locator('#lupa').get_attribute('viewBox'),'La lupa cambia el encuadre en §'+str(n))
  marco.locator('#entero').click()
  folio=folios[fichas[str(n)]['folio']]
  with a.expect_download(timeout=15000) as ev:
   marco.locator('#obtener').click()
  copia=ev.value
  caso(copia.suggested_filename==folio['archivo'] and hashlib.sha256(copia.path().read_bytes()).hexdigest()==folio['sha256'],'JPEG íntegro de '+folio['folio'])
 # Se cambia de ratón a mando sin reiniciar la selección.
 a.evaluate("game.press('right')")
 caso(lee(99),'El botón derecho parte del último folio elegido con ratón')
 a.set_viewport_size(dict(width=390,height=844))
 marco.locator('[data-num="98"]').click()
 caso(lee(98),'Pasaje visible en una pantalla de 390 píxeles')
 a.screenshot(path=str(out/'Folio_movil.jpg'),quality=93)
 a.keyboard.press('Escape')
 a.wait_for_function('()=>!game.fuero.activo')
 caso(a.evaluate('game.menu')=='book' and a.evaluate('game.w.data')==antes,'Esc devuelve el mismo diario sin adelantar el reloj, las pruebas ni la posición')
 a.set_viewport_size(dict(width=1280,height=720))
 a.get_by_text('Consultar el Fuero · El aro').first.click()
 caso(lee(98),'Se puede volver a abrir desde el mismo diario')
 a.evaluate("game.press('esc')")
 caso(a.evaluate('game.menu')=='book' and not a.evaluate('game.fuero.activo'),'El botón B vuelve al diario')
 a.keyboard.press('Escape')
 d=json.loads(next((BASE/'Mision/Partidas').glob('03*')).read_text())
 a.evaluate('s=>{game.resume(s);game.draw(0,true)}',d)
 a.keyboard.press('e')
 if a.evaluate('game.menu')=='pick':a.locator('#sheet button').filter(has_text='Lope').first.click()
 antes=a.evaluate('game.w.data')
 a.get_by_text('Consultar el Fuero · El aro').first.click()
 caso(lee(98),'Consulta durante la conversación con Lope')
 marco.locator('#cerrar').click()
 a.wait_for_function('()=>!game.fuero.activo')
 caso(a.evaluate("game.menu==='talk'") and a.evaluate('game.w.data')==antes,'Volver conserva las respuestas de Lope y la acusación fallida')
 caso(not errores,'Sin errores del motor ni de seguridad del navegador')
 b.close()
(out/'registro.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
