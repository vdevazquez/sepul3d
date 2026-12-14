"""Contraste visual con fotografías abiertas desde la propia escena."""
from browser import *
from PIL import Image,ImageChops
import sys,hashlib,base64
version=sys.argv[1]
folder=BASE/'Web'/'Fotografias'/version
folder.mkdir(parents=True,exist_ok=True)
game=os.getenv('JUEGO','Jugar.html')
meta=json.loads((BASE.parent/'PrototipoWeb'/'vistasFoto.json').read_text())
result={'juego_sha256':hashlib.sha256((BASE.parent/'PrototipoWeb'/game).read_bytes()).hexdigest(),'tomas':[]}
def estado(a,k,t):
 a.wait_for_function('p=>{const e=document.getElementById("inspeccion");return e.dataset.toma===p[0]&&Number(e.dataset.luz)===p[1]}',arg=[k,t],timeout=60000)
def datos(a):
 return a.evaluate('''() => {
  const box=id=>document.getElementById(id).getBoundingClientRect()
  const t=box('pareja'),r=box('navegarCampo'),z=box('pieCampo')
  return {x:t.x,y:t.y,w:t.width,h:t.height,superior:t.y-r.bottom,inferior:z.top-t.bottom,
    cabe:['navegarCampo','pieCampo'].every(id=>{let e=document.getElementById(id);return e.scrollWidth<=e.clientWidth+1}),
    titulo:document.querySelector('#creditoFoto').innerText,href:document.querySelector('#creditoFoto').href}
 }''')
def guardar(a,nombre,id):
 data=a.evaluate('k=>document.getElementById(k).toDataURL("image/jpeg",.965).split(",")[1]',id)
 (folder/(nombre+'.jpg')).write_bytes(base64.b64decode(data))
with sync_playwright() as pw:
 b,a=abrir(pw,1440,900,game=game)
 errores=[];a.on('pageerror',lambda e: errores.append(str(e)))
 a.on('console',lambda msg: errores.append(msg.text) if msg.type=='error' else None)
 a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=180000)
 a.evaluate("()=>{game.w.data.lab=true;game.applyLayers();game.w.updateNPCs();game.draw()}")
 antes=a.evaluate('game.w.data')
 a.keyboard.press('m')
 a.get_by_role('button',name='Fotos reales y modelo 3D').click(timeout=45000)
 estado(a,'F01',540)
 for v in meta:
  k=v['id'];a.select_option('#estacion',k)
  estado(a,k,540)
  act=datos(a)
  print(k,act['w'],act['h'],act['superior'],act['inferior'],flush=True)
  assert act['cabe'] and abs(act['w']/act['h']-v['W']/v['H'])<.0005
  assert act['href']==v['origen'] and v['autor'] in act['titulo']
  assert act['superior']>=-1 and act['inferior']>=-1
  a.keyboard.press('c');a.keyboard.press('c');a.keyboard.press('c');a.keyboard.press('c') if float(a.input_value('#separar'))!=50 else None
  a.screenshot(path=str(folder/(k+'_Vista.jpg')),quality=95)
  guardar(a,k+'_Base','antes')
  for t in (540,720,906):
   if t!=540:a.keyboard.press('l')
   estado(a,k,t)
   guardar(a,k+'_'+str(t),'despues')
  a.keyboard.press('l');estado(a,k,540)
  archivos=[Image.open(folder/(k+'_'+str(t)+'.jpg')) for t in [540,720,906]]
  assert all(q.size==(v['W'],v['H']) and q.convert('L').getextrema()[1]>30 for q in archivos)
  assert all(ImageChops.difference(archivos[0],x).getbbox()for x in archivos[1:])
  result['tomas'].append(dict(id=k,**act))
 if '--rapido' not in sys.argv:
  a.keyboard.press('f');estado(a,'C01',540)
  elegido=meta[-1]['id']
  a.keyboard.press('f');estado(a,elegido,540)
  with a.expect_download() as e:a.locator('#descargarCampo').click()
  dl=e.value
  dl.save_as(folder/dl.suggested_filename)
  assert elegido+'_0900' in dl.suggested_filename
  for x,y in [(390,844),(844,390),(1280,720)]:
   a.set_viewport_size(dict(width=x,height=y))
   a.wait_for_timeout(300)
   act=datos(a)
   assert act['cabe'] and act['superior']>=-1 and act['inferior']>=-1,act
   mx,my=act['x']+.32*act['w'],act['y']+.7*act['h']
   a.mouse.move(mx+50,my);a.mouse.down();a.mouse.move(mx,my,steps=6);a.mouse.up()
   assert abs(float(a.input_value('#separar'))-32)<.6,(x,y,act,a.input_value('#separar'))
   a.screenshot(path=str(folder/('Ajuste_'+str(x)+'.jpg')),quality=95)
   result['tomas'].append(dict(id=elegido,pantalla=[x,y],**act))
 a.keyboard.press('Escape')
 a.wait_for_function('()=>!game.menu')
 assert a.evaluate('game.w.data')==antes
 assert not errores,errores
 b.close()
 result['comprobaciones']=['fotos con licencia','tres horas solares','encuadre conserva relación de aspecto','misma partida tras la visita']
 (folder/'control.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print('Fototeca comprobada.',flush=True)
