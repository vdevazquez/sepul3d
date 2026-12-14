"""Simulación de un gamepad estándar desconectable, teclado, ratón y guardado manual.
Solo emula los ejes y botones de la API. No sustituye una prueba con equipo físico.
"""
from browser import *
import hashlib
game=os.getenv('JUEGO','Jugar.html')
dest=BASE/'Web'
path=BASE.parent/'PrototipoWeb'/game
report=dict(juego_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),metodo='Chromium WebGL 2. Inyección de navegador con cuatro ejes y 17 botones analógicos digitales de mapeo estándar en el segundo puerto. Teclado, puntero y almacenamiento local del navegador. Mando físico sin probar.',pruebas=[])
def caso(nombre,ok,detalle=None):
 assert ok,(nombre,detalle)
 report['pruebas'].append({'caso':nombre,'detalle':detalle,'ok':True})
 print(nombre,flush=True)
with sync_playwright() as pw:
 b,a=abrir(pw,1152,648,game=game)
 a.set_default_timeout(65000)
 report['navegador']=b.version
 errors=[]
 a.on('pageerror',lambda e:errors.append(str(e)))
 a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=90000)
 a.evaluate("""()=>{
  const pad={index:1,id:'Simulación local',connected:true,mapping:'standard',
  axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false,value:0}))}
  Object.defineProperty(navigator,'getGamepads',{value:()=>[null,pad.connected?pad:null]})
  window.pad=pad
  window.boton=(i,n=1)=>{
   pad.buttons[i].value=1;pad.buttons[i].pressed=true
   for(let j=0;j<n;j++)game.input(1/60)
   let r={menu:game.menu,active:document.activeElement?.textContent?.trim().slice(-60)}
   pad.buttons[i].value=0;pad.buttons[i].pressed=false;game.input(1/60)
   return r
  }
  game.w.data.lab=true;game.applyLayers();game.w.updateNPCs()
 }""")
 r=a.evaluate('boton(9,8)')
 caso('Menú abre una sola vez al mantener pulsado en puerto 2',r['menu']=='settings' and 'Controles' in r['active'],r)
 r=a.evaluate('boton(13);boton(0)')
 caso('Cruceta y A guardan. Recuperar aparece en el mismo menú',r['menu']=='settings' and a.get_by_text('Recuperar copia manual').count()==1)
 copia=a.evaluate('game.read("manual")')
 r=a.evaluate('''()=>{
 const f=k=>document.querySelector('[data-id="'+k+'"]')
 const ir=k=>{for(let i=0;i<32&&document.activeElement!==f(k);i++)boton(13)}
 ir('gentle')
 let x=game.opt.gentle;boton(0);let cambia=x!==game.opt.gentle;boton(0)
 ir('size')
 let t=game.opt.size;boton(15);let delta=game.opt.size-t;boton(14)
 return {cambia,delta,restaura:t===game.opt.size}
 }''')
 caso('Cámara suave y tamaño de texto con la cruceta',r['cambia'] and r['restaura'] and .049<r['delta']<.051,r)
 r=a.evaluate('boton(1)')
 caso('B vuelve a la calle',not r['menu'])
 r=a.evaluate("""()=>{
 pad.axes=[.13,.14,-.11,.05];let muerto=game.input(1/60)
 pad.axes=[.4,-.92,-.62,.35];pad.buttons[7].pressed=true
 let u=game.input(1/60);game.run(24,u)
 pad.connected=false;let v=game.input(1/60)
 pad.buttons[7].pressed=false;pad.axes=[0,0,0,0];pad.connected=true
 return {muerto,u,v,p:game.w.data.p,pitch:game.w.data.pitch}
 }""")
 caso('Zona muerta, avance, giro, inclinación, carrera y desconexión',not r['muerto']['x'] and not r['muerto']['y'] and not r['muerto']['turn'] and r['u']['run'] and not r['v'].get('run') and r['p']!=copia['p'] and r['pitch']>copia['pitch'],r)
 r=a.evaluate("boton(9);boton(13);boton(13);boton(0)")
 caso('Recuperar la copia conserva cada dato de la partida',not r['menu'] and a.evaluate('game.w.data')==copia,r)
 for i,label,k in [(3,'Mapa','map'),(8,'Diario','book'),(4,'Descanso','talk')]:
  r=a.evaluate('i=>boton(i)',i)
  caso(label,r['menu']==k,r)
  a.evaluate('boton(1)')
 r=a.evaluate('''()=>{
 const antes=game.opt.eye;boton(5);const v=game.opt.eye;boton(5)
 let d=game.w.data
 d.entry=-1;d.m=game.main.at(8.35);game.w.updateNPCs()
 boton(2);let primero=game.w.data.s.ramal;boton(2)
 return {primero,soltada:!game.w.data.s.ramal,alternar:v!==antes&&game.opt.eye===antes}
 }''')
 caso('RB alterna altura de ojos. X toma y suelta el ramal',all(r.values()),r)
 a.evaluate("game.resume(game.read('manual'))")
 a.keyboard.press('h')
 a.get_by_text('Guardar copia manual').click()
 caso('Cambio entre mando y teclado',a.get_by_text('Recuperar copia manual').is_visible())
 a.get_by_text('Controles y reasignación').click()
 a.get_by_text('Avanzar · W').click()
 a.keyboard.press('a')
 caso('Reasignación intercambia dos teclas',a.evaluate("game.opt.keys.up==='KeyA'&&game.opt.keys.left==='KeyW'"))
 a.get_by_text('Restablecer teclas').click()
 a.keyboard.press('Escape')
 a.mouse.move(600,280);a.mouse.down();a.mouse.move(660,310,steps=4);a.mouse.up()
 a.mouse.wheel(0,-120)
 a.wait_for_function('()=>game.w.data.zoom<3.65')
 caso('Arrastre horizontal y rueda',a.evaluate('game.w.data.yaw')!=copia['yaw'])
 a.keyboard.press('h')
 with a.expect_download() as e:a.get_by_text('Exportar JSON',exact=False).first.click()
 doc=json.loads(e.value.path().read_text())
 caso('Exportar JSON conserva también el encuadre',doc==a.evaluate('game.w.data'))
 a.keyboard.press('Escape')
 a.reload()
 a.wait_for_function('()=>window.game!==undefined')
 caso('La copia manual sobrevive a una recarga',a.evaluate('game.read("manual")')==copia)
 caso('Sin errores de ejecución',not errors,errors)
 b.close()
 (dest/'mandos.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
