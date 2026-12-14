"""Interfaz y transición entre los dos modos. No avanza el reloj de la historia."""
from pathlib import Path
import tempfile,sys,json,hashlib,zipfile,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from browser import abrir,sync_playwright
archivo=Path(sys.argv[1]).resolve();d=Path(sys.argv[2])
d.mkdir(exist_ok=True,parents=True)
r=dict(archivo=archivo.name,sha256=hashlib.sha256(archivo.read_bytes()).hexdigest(),pruebas=[],vistas={},errores=[])
def exige(p,n):
 assert p,n
 print('OK',n,flush=True)
 r['pruebas'].append(n)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 html=archivo
 if archivo.suffix=='.zip':
  html=Path(tmp)/'Jugar.html'
  with zipfile.ZipFile(archivo) as z:
   exige(z.testzip() is None,'Integridad del ZIP de juego')
   html.write_bytes(z.read(html.name))
 r['html']=hashlib.sha256(html.read_bytes()).hexdigest()
 b,a=abrir(pw,1366,823,'?qa=1&inicio=1&sinMSAA',str(html))
 a.set_default_timeout(120000)
 a.on('pageerror',lambda e:r['errores'].append(str(e)))
 a.on('console',lambda msg:r['errores'].append(msg.text[:240]) if msg.type=='error' else None)
 a.wait_for_function("window.game&&document.querySelector('#load').hidden")
 a.evaluate("()=>game.draw(0,true)")
 a.evaluate('()=>document.fonts.ready.then(()=>true)')
 def pulso(k):a.keyboard.press(k)
 def espera():a.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
 def titulo(k):
  espera();print(k,flush=True)
  raw=a.screenshot(path=d/(k+'.jpg'),quality=92)
  r['vistas'][k]={'menu':a.evaluate('game.menu'),'sha256':hashlib.sha256(raw).hexdigest()}
  return raw
 def estado():return a.evaluate("()=>JSON.stringify(game.w.data)")
 def vuelo(k):
  a.wait_for_function("window.visita?.lista")
  titulo(k)
  exige(a.evaluate("()=>game.menu==='aire'")and estado()==s,k+' conserva la partida en pausa')
 s=estado()
 antes=titulo('Inicio')
 pulso('g')
 vuelo('Aire')
 pulso('4');pulso('v')
 vuelo('Barbacana')
 a.keyboard.down('w')
 a.wait_for_function('visita.e.pie[1]>14',timeout=80000)
 a.keyboard.up('w')
 vuelo('Avance')
 pulso('m');vuelo('PlanoLibre');pulso('m')
 pulso('g')
 a.wait_for_function("!game.menu")
 exige(estado()==s,'Regreso exacto al cerrar con G')
 despues=titulo('Vuelta')
 r['inicio_y_regreso_identicos']=antes==despues
 pulso('m');titulo('Mapa')
 a.locator('#map').click()
 exige(a.get_by_text('Ver el tramo más cercano',exact=False).count()==1,'Identificación desde el plano de juego')
 a.locator('#point button').first.click()
 marca=a.evaluate('game.w.marcaMapa.p')
 a.locator('#jVilla').click();titulo('Villa')
 a.locator('#jNorte').click();a.locator('#jMas').click();titulo('Cerca')
 exige(estado()==s and len(marca)==2,'Consulta, zoom y marca no cambian la partida')
 a.locator('#abrirVuelo').click()
 vuelo('DesdeMapa')
 pulso('Escape')
 a.wait_for_function("!game.menu")
 exige(estado()==s,'Regreso exacto al cerrar con Escape')
 pulso('m');a.get_by_text('Quitar marca',exact=False).first.click()
 exige(a.evaluate('!game.w.marcaMapa'),'Marca eliminada en el plano de juego')
 pulso('Escape')
 pulso('h');titulo('Ajustes')
 a.get_by_text('Controles y reasignación').click()
 titulo('Controles')
 a.get_by_text('Avanzar · W').click()
 pulso('z')
 exige(a.evaluate("game.opt.keys.up==='KeyZ'"),'Control de avance reasignado')
 a.get_by_text('Restablecer teclas').click()
 exige(a.evaluate("game.opt.keys.up==='KeyW'"),'Control restaurado')
 pulso('Escape')
 for w,h in [(390,844),(812,375),(320,568)]:
  a.set_viewport_size(dict(width=w,height=h));pulso('m');titulo('Mapa_'+str(w))
  exige(a.evaluate('()=>{const r=document.getElementById("sheet");return r.scrollWidth<=r.clientWidth+1}'),'Ancho del plano de juego a '+str(w)+' px')
  pulso('Escape')
 exige(len(r['errores'])==0,'Sin errores de JavaScript o WebGL')
 b.close()
(d/'Prueba.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

