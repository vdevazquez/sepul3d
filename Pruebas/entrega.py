"""Verifica el fichero ZIP de distribución en un contexto limpio del navegador.
El origen HTTP se intercepta en memoria para poder ejecutar las mismas pruebas con file:// deshabilitado.
"""
from browser import *
import zipfile,tempfile,hashlib,sys
dest=BASE/'Web'
path=Path(sys.argv[1]) if len(sys.argv)>1 else BASE.parent/'Jugar/Sepulveda.zip'
out=Path(sys.argv[2]) if len(sys.argv)>2 else dest
out.mkdir(exist_ok=True,parents=True)
report={'zip':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'controles':[]}
def check(b,value):
 assert b,value
 report['controles'].append(value);print('OK',value,flush=True)
with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(path) as z,sync_playwright() as pw:
 check(z.testzip() is None,'ZIP íntegro')
 check(all(hashlib.sha256(z.read(p)).hexdigest()==v for v,p in (s.split('  ',1) for s in z.read('CONTENIDO.sha256').decode().splitlines())),'Manifiesto SHA-256 completo')
 html=Path(tmp)/'Jugar.html';html.write_bytes(z.read('Jugar.html'))
 b,a=abrir(pw,1152,648,qs='?qa=1&verificar',game=str(html))
 report['navegador']=b.version
 errors=[]
 a.on('pageerror',lambda e: errors.append(str(e)))
 a.on('console',lambda msg:errors.append(str(msg.text)[:240]) if msg.type=='error' else None)
 a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=180000)
 if 'capas.json' in z.namelist():
  esperados={q['archivo']:q['control'] for q in json.loads(z.read('capas.json'))}
  sumas=a.evaluate("""async ()=>{
    const r={}
    for(const [k,v]of Object.entries(window.controlesCapa)){
      const a=new TextEncoder().encode(JSON.stringify(v))
      const q=await crypto.subtle.digest('SHA-256',a)
      r[k]=Array.from(new Uint8Array(q),b=>b.toString(16).padStart(2,'0')).join('')
    }
    return r
  }""")
  report['sumasCapas']=sumas
  check(sumas==esperados,'Los dos modelos de elevación y la oclusión de Blender conservan todos sus valores en Chromium')
 if 'geometria.json' in z.namelist():
  esperados=sorted(q['sha256']for q in json.loads(z.read('geometria.json')))
  sumas=a.evaluate('window.sumasGLB')
  report['sumasGLB']=sumas
  check(sorted(sumas.values())==esperados,'Los '+str(len(esperados))+' modelos recuperados en Chromium tienen el SHA-256 del GLB de Blender')
 report['modelos']=a.evaluate('game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).map(c=>c.name)')
 n=a.evaluate('''()=>{let n=0;game.stage.scene.traverse(m=>n+=m.userData.ao||0);return n}''')
 check(n>420000,'Oclusión por vértice de Blender en '+str(n)+' muestras')
 def shot(name):
  a.screenshot(path=str(out/(name+'.jpg')),quality=92)
 if '--movimiento' in sys.argv:
  a.set_default_timeout(120000)
  p=BASE/'Movimiento'
  (out/'movimiento').mkdir(exist_ok=True)
  banco=a.evaluate((p/'entreactos.js').read_text())
  (out/'movimiento'/'teclas.json').write_text(json.dumps(banco,ensure_ascii=False,indent=1)+'\n')
  check(banco['iguales'],'Teclado a 10 cadencias de dibujo simuladas, toque de 5 ms, frenadas y pérdida de foco')
  for vez in [1,2]:
   a.keyboard.press('h')
   a.locator('#sheet button').filter(has_text='Nueva partida').first.click()
   a.locator('#sheet button').filter(has_text='Empezar de nuevo').first.click()
   a.evaluate('game.run(4)')
   check(a.locator('#intro').is_visible(),'Título al empezar la partida '+str(vez))
   if vez==1:
    shot('movimiento/Inicio')
    a.keyboard.down('w')
    a.evaluate('()=>{const u=game.input(1/60);game.run(20,u)}')
    a.keyboard.up('w')
    check(not a.locator('#intro').is_visible(),'Vista libre al empezar a andar con W')
    shot('movimiento/Andar')
    a.evaluate('game.run(35)')
   else:
    a.evaluate('game.run(36)')
    check(a.locator('#intro').is_visible(),'El título no hereda la retirada de la partida anterior')
  a.keyboard.press('h')
  with a.expect_file_chooser() as fc:
   a.locator('#sheet button').filter(has_text='Importar JSON').first.click()
  dia=next(n for n in z.namelist() if n.startswith('Partidas/09'))
  fc.value.set_files({'name':Path(dia).name,'mimeType':'application/json','buffer':z.read(dia)})
  a.wait_for_function("()=>game.menu===''")
  a.evaluate('game.run(5)')
  a.keyboard.press('e')
  a.evaluate('game.run(1)')
  data=a.evaluate('game.w.data')
  a.evaluate('game.run(75)')
  shot('movimiento/Charla')
  check(a.evaluate("game.menu==='talk'&&game.stage.actuacion.dialogo==='ines'") and data==a.evaluate('game.w.data'),'Inés habla sin adelantar la jornada')
  a.keyboard.press('Escape')
  a.evaluate('game.run(1)')
  a.evaluate('game.run(30)')
  check(a.evaluate("game.stage.cam.zoom===1&&!game.stage.cam.view?.enabled&&!document.body.classList.contains('conversa')"),'Se recupera la proyección jugable al salir')
 script=(BASE/'reproducir.js').read_text()
 for kind,ts in [('ruta',[0,15,30,41,45,60,75,93,106.5,108]),('subida',[0,14,36,45,77,112,151])]:
  a.evaluate("game.resume(game.spawn())")
  a.evaluate(script,dict(kind=kind))
  for t in ts:
   r=a.evaluate('t=>advance(60*t)',t)
   shot(kind+'_'+str(t))
  ev=a.evaluate('record')
  check(r['done'] and len(ev)==(3 if kind=='ruta' else 2) and all(v[-1]!='Paso bloqueado. Recuperas el control.' for v in ev),kind+' completa con movimiento a 60 Hz')
  if kind=='ruta':check(ev[0][1] and ev[1][1],'Tomar y soltar la mula')
  report[kind]=ev
 report['partidas']=[]
 for f in sorted(name for name in z.namelist() if name.startswith('Partidas/')and name.endswith('.json')):
  g=json.loads(z.read(f))
  val=a.evaluate('''s=>{game.resume(s);const w=game.w;return {p:w.data.p,m:w.data.m,s:w.data.s,pan:w.state.pan,cola:w.state.cola}}''',g)
  assert all(val[k]==g[k]for k in ('s','p','m')),f
  if int(Path(f).name[:2])>=7:
   a.evaluate('game.draw(0,true)')
   shot(Path(f).stem)
  report['partidas'].append(dict(f=f,pan=val['pan'],cola=val['cola']))
 check(len(report['partidas'])>=9,'Cargar '+str(len(report['partidas']))+' partidas sin modificar trama, hora ni coordenadas')
 data=json.loads(z.read(next(s for s in z.namelist() if s.startswith('Partidas/06'))))
 a.evaluate('s=>{game.resume(s);game.draw()}',data)
 def entregar():
  a.keyboard.press('e')
  if a.evaluate('game.menu')=='pick':a.locator('#sheet button').filter(has_text='Inés').first.click()
  a.locator('#sheet button').filter(has_text='Entregar el saco de la derecha').first.click(timeout=20000)
  a.wait_for_function("()=>!!game.stage.porte",timeout=10000)
 entregar()
 a.evaluate('game.run(71)')
 a.keyboard.press('Escape')
 check(a.evaluate("!game.stage.porte && game.w.data.s.sacos.S2==='mula'"),'Cancelación sin entregar S2')
 entregar()
 a.evaluate('game.run(63)')
 shot('Saco_mula')
 a.evaluate('game.run(Math.round(game.stage.porte.duracion*30)-63)')
 shot('Saco_manos')
 a.evaluate('game.run(Math.round(game.stage.porte.duracion*30)-26)')
 shot('Saco_puesto')
 a.evaluate('game.run(35)')
 saved=a.evaluate("game.read('auto').s")
 check(saved['dia']==2 and saved['sacos']==dict(S1='horno',S2='horno') and saved['deuda']['elvira']==1,'Entrega completa S2, día 2, una deuda')
 shot('Alba')
 # El evento pagehide guarda de nuevo con la última fracción de minuto ya simulada.
 # Comparamos el último estado vivo completo y además la decisión del autoguardado del desenlace.
 live=a.evaluate('game.w.data')
 a.reload(timeout=180000)
 recovered=a.evaluate("game.read('auto')")
 report['guardado']={'instante_accion':saved['minuto'],'ultimo_instante':live['s']['minuto'],'recargado':recovered['s']['minuto']}
 check(live==recovered,'Estado idéntico al instante de abandonar la página')
 check(all(saved[k]==recovered['s'][k] for k in ('dia','sacos','deuda','resolucion','revision','historial')),'Decisión del autoguardado intacta al recargar')
 check(not errors,'Sin errores de JavaScript o shaders')
 b.close()
(out/'prueba.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
