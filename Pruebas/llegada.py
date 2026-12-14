"""Prueba de juego libre. Pasos de 60 Hz, sin acelerar el vídeo ni medir FPS."""
from browser import BASE,sync_playwright,abrir,os,json,Path
import hashlib,sys,base64
j=Path(os.environ.get('JUEGO',BASE.parent/'PrototipoWeb/Jugar.html')).resolve()
carpeta=BASE/'Web'/'Llegada'/(sys.argv[1] if len(sys.argv)>1 else 'actual')
carpeta.mkdir(parents=True,exist_ok=True)
r=dict(html=hashlib.sha256(j.read_bytes()).hexdigest(),entradas=[],errores=[],capturas=[])
def tocar(k):
 a.keyboard.press(k)
 r['entradas'].append((a.evaluate('game.w.data.t'),k,a.evaluate('game.menu')))
def guardar():(carpeta/'prueba.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
def foto(k):
 a.screenshot(path=str(carpeta/(k+'.jpg')),quality=94)
 q=a.evaluate("""()=>{const {w,stage,menu}=game,d=w.data
 return {tiempo:d.t,camara:stage.view.position,z:stage.view.z,brazo:stage.view.arm,
  mula:d.m,pk:d.entry-d.hilo.resta,grupos:d.trail.length,oficio:d.s.ramal,
  trigo:w.indicio,caida:stage.scene.getObjectByName('Trigo que cae del remiendo').visible,
  cerca:w.nearby(),menu}
 }""")
 r['capturas'].append(dict(archivo=k+'.jpg',**q));guardar()
 print(k,round(q['tiempo'],3),q['grupos'],q['cerca'],q['menu'],flush=True)
 return q
def mover(n):
 a.evaluate("""n=>{
  let u=game.input(1/60)
  for(let i=0;i<n;i++){
   game.tick(1/60,u);if(!game.menu)game.w.camera(1/60,game.opt.eye,game.opt.gentle)
  }
  game.draw(n/60,true)
 }""",n)
def iniciar():
 a.wait_for_function('!!window.game&&game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=240000)
 mover(0)
def comprobar():
 # Recarga web real. El guardado automático se escribe con pagehide.
 antes=a.evaluate('game.w.data')
 a.reload();iniciar()
 assert a.evaluate("game.read('auto')")==antes
 a.evaluate("game.resume(game.read('auto'))")
 despues=a.evaluate("game.w.data")
 for k in ('hilo','p','a','t','m','ma','entry','trail','s'):assert despues[k]==antes[k],k
 r.setdefault('recargas',[]).append(dict(segundo=antes['t'],grupos=len(antes['trail']),vuelo='vuelo' in antes['hilo']))
 mover(0)
with sync_playwright() as p:
 b,a=abrir(p,1152,648,qs='?qa=1&inicio=1',game=j)
 a.on('pageerror',lambda e:r['errores'].append(str(e)))
 a.set_default_timeout(180000)
 iniciar()
 assert a.evaluate('game.w.data.lab')
 assert foto('01_Los_Fueros')['grupos']==0
 mover(49)
 x=foto('02_Costura')
 assert x['caida'] and x['trigo']==-1
 comprobar()
 mover(131)
 assert foto('03_La_curva')['grupos']>0
 mover(148)
 foto('04_Boca')
 mover(152)
 x=foto('05_Alcance')
 assert 'mula' in x['cerca'] and 'grano' in x['cerca']
 tocar('e')
 assert foto('06_Elegir')['menu']=='pick'
 a.locator('#sheet button').filter(has_text='Trigo').first.click()
 assert foto('07_Indicio')['menu']=='talk'
 a.locator('#sheet button').filter(has_text='Seguir el rastro de trigo').click()
 assert a.evaluate('game.w.data.s.hechos.Grano')
 if a.evaluate('game.menu'):tocar('Escape')
 tocar('r');mover(24)
 assert foto('08_Ramal')['oficio']
 comprobar()
 puntos=a.evaluate('game.w.data.trail')
 mover(64)
 assert a.evaluate('game.w.data.trail')==puntos
 tocar('r')
 tocar('h')
 a.get_by_role('button',name='Nueva partida…').click()
 a.get_by_role('button',name='Empezar de nuevo').click()
 a.keyboard.down('w');mover(11);a.keyboard.up('w')
 q=a.evaluate('game.w.data')
 assert q['p']!=a.evaluate("game.read('auto').p") and not q['trail'] and q['entry']==0
 r['control_directo_en_11_pasos']=q['p']
 if 'impulso' in q:
  comprobar()
  mover(12)
  assert a.evaluate('game.w.data.p')==q['p']
  r['inmovil_sin_teclas']=True
  a.evaluate('d=>game.resume(d)',q)
  a.keyboard.down('w')
  mover(1)
  a.keyboard.up('w')
  from math import dist
  dalta=dist(q['p'],a.evaluate('game.w.data.p'))
  assert abs(dalta-5.2*12/3600)<.00001,dalta
  r['siguiente_paso_m']=dalta
 assert not r['errores']
 r['apto']=True;guardar()
 b.close()
