"""Contrasta el perfil de ahorro frente a la misma partida con la iluminación completa."""
from browser import *
import sys,hashlib,base64,io
from PIL import Image,ImageStat
tag=sys.argv[1] if len(sys.argv)>1 else 'Actual'
nombre=os.getenv('JUEGO','Jugar.html')
out=BASE/'Rendimiento'/('Ahorro_'+tag)
out.mkdir(parents=True,exist_ok=True)
registro={'archivo':hashlib.sha256((BASE.parent/'PrototipoWeb'/nombre).read_bytes()).hexdigest(),'escenas':[]}
def abrirVista(v):
 b=base64.b64decode(v.split(',')[1])
 foto=Image.open(io.BytesIO(b)).convert('RGB')
 assert min(ImageStat.Stat(foto).stddev)>9
 return foto
with sync_playwright() as pw:
 for ruta,segundos in [('ruta',[0,15,45,75,97.25,107]),('subida',[0,30,74,116,146])]:
  b,a=abrir(pw,1280,720,game=nombre)
  errores=[]
  a.on('pageerror',lambda e: errores.append(str(e)))
  a.on('console',lambda msg:errores.append(msg.text) if msg.type=='error' else None)
  a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=120000)
  a.evaluate((BASE/'reproducir.js').read_text(),dict(kind=ruta))
  a.evaluate("""()=>{
    window.medirAhorro=(t)=>{
     const {w,opt,stage,draw}=game,{renderer:r,cam,scene,filtro:f}=stage, gl=r.getContext()
     advance(Math.round(t*60))
     const estado=JSON.stringify(w.data)
     const tomar=eco=>{
      opt.eco=eco;stage.resize()
      draw(0,true)
      const meshes=[]
      scene.traverseVisible(o=>{if(o.isMesh)meshes.push(o.uuid)})
      const foto=r.domElement.toDataURL('image/png')
      return {p:w.data.p,camara:cam.position.toArray(),registro:f.resumen.vista,
       ancho:gl.drawingBufferWidth,alto:gl.drawingBufferHeight,
       error:gl.getError(),perdida:gl.isContextLost(),foto,objetos:meshes.join(',')}
     }
     const normal=tomar(false),economico=tomar(true),vuelta=tomar(false)
     const igual=normal.foto===vuelta.foto,estadoIgual=estado===JSON.stringify(w.data)
     return {normal,economico,igual,estadoIgual}
    }
  }""")
  for t in segundos:
   r=a.evaluate('t=>medirAhorro(t)',t)
   assert not errores,errores
   e,r0=r['economico'],r['normal']
   assert e['objetos']==r0['objetos'] and e['camara']==r0['camara'] and r['estadoIgual']
   assert e['registro']['tri']==r0['registro']['tri']
   assert (e['ancho'],e['alto'])==(768,432) and (r0['ancho'],r0['alto'])==(1280,720)
   for k,v in [('Luz',r0),('Ahorro',e)]:
    assert not v['perdida'] and v['error']==0
    v['mallasVisibles']=len(v.pop('objetos').split(','))
    foto=abrirVista(v.pop('foto'))
    foto.save(out/f'{ruta}_{t}_{k}.jpg',quality=92,optimize=True)
   registro['escenas'].append(dict(ruta=ruta,segundo=t,**r))
   print(ruta,t,e['registro']['tri'],r['igual'],flush=True)
   assert r['igual']
  a.keyboard.press('h')
  a.locator('input[data-id=eco]').click()
  assert a.evaluate("game.read('options').eco&&game.opt.eco&&game.stage.renderer.domElement.width===768")
  a.keyboard.press('Escape')
  a.reload(timeout=120000)
  assert a.evaluate("game.opt.eco&&game.stage.renderer.domElement.width===768")
  a.keyboard.press('h')
  a.locator('input[data-id=eco]').click()
  assert a.evaluate("!game.read('options').eco&&!game.opt.eco&&game.stage.renderer.domElement.width===1280")
  b.close()
registro['interfaz']='Cambio por H, persistencia al reiniciar, restauración de la resolución anterior en las dos pruebas.'
(out/'registro.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
