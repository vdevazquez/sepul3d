"""En cada foto se pausa el mundo a 60 Hz y se vuelve a dibujar sin la costura.
Teclado real del navegador para V, flechas de giro y elevación."""
from pathlib import Path
import sys,os,json,base64,hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[3]));sys.path.insert(0,str(D.parent))
from browser import abrir,sync_playwright
from ancla import ampliar
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
pagina=Path(os.environ['JUEGO']).resolve()
out=D/os.environ.get('SERIE','Calle')
out.mkdir(exist_ok=True)
d={'pagina':sha(pagina),'ancla':sha(D.parent/'ancla.py'),'medida':sha(D.parent/'lectura.js'),'lector':sha(Path(__file__)),'controles':[],'tomas':[],'errores':[]}
def guardar():(out/'Registro.json').write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
lectura=ampliar((D.parent/'lectura.js').read_text())
lectura=lectura.replace("g.tick(dt,{y,run:caso==='correr',turn})","g.tick(dt,g.input(dt))")
lectura=lectura.replace("eye:modo.startsWith('primera'),","")
lectura=lectura.replace('window.puntoHilo=',"""window.pasarHilo=n=>avanzar(n)
 window.puntoHilo=""")
lectura=lectura.replace('   detalle.aire=medir',"""   const paño=mula.getObjectByName('Rotura y cabos del remiendo')
   if(!paño?.visible)throw Error('Sin costura')
   detalle.cambio=medir(cam,[paño],l)
   detalle.antes=r.domElement.toDataURL('image/jpeg',.97).split(',')[1]
   detalle.angulo=[d.yaw,d.pitch];detalle.vistaOjo=g.opt.eye
   detalle.lomo=cuerpo.matrixWorld.elements
   detalle.aire=medir""")
assert 'g.input(dt)'in lectura
with sync_playwright()as pw:
 b,p=abrir(pw,1280,720,qs='?qa=1&inicio=1',game=pagina)
 p.on('pageerror',lambda e:d['errores'].append(str(e)))
 p.set_default_timeout(350000)
 p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos')
 p.evaluate('()=>window.inicioHilo=structuredClone(game.w.data)')
 print('Inicio',d['pagina'],flush=True)
 planes={'normal':[510,562],'vista':[510,562],'seguir':[562]}
 for j,(serie,tics)in enumerate(planes.items()):
  if j:p.evaluate('()=>{game.resume(inicioHilo);game.stage.pisadas.soltar();delete game.stage.ladoTrigo}')
  ojo=serie!='normal'
  if p.evaluate('()=>game.opt.eye')!=ojo:
   p.keyboard.press('v');d['controles'].append([serie,0,'V'])
  assert p.evaluate('()=>game.opt.eye')==ojo
  p.evaluate(lectura,dict(modo='primera'if ojo else'tercera',caso=serie))
  if serie=='seguir':
   for t,down,k in [(512,True,'ArrowRight'),(512,True,'ArrowDown'),(530,False,'ArrowDown'),(547,False,'ArrowRight')]:
    p.evaluate('t=>pasarHilo(t)',t)
    (p.keyboard.down if down else p.keyboard.up)(k)
    d['controles'].append([serie,t,k,'pulsar'if down else'soltar'])
  for t in tics:
   f=p.evaluate('t=>puntoHilo(t,true)',t)
   q=f['detalle'];q['archivos']={}
   assert q['vistaOjo']==ojo
   for key,pix in [('antes',q.pop('antes')),('despues',f['foto']),('hud',None)]:
    ruta=out/f'{serie}_{t}_{key}.jpg'
    if pix:ruta.write_bytes(base64.b64decode(pix))
    else:p.screenshot(path=str(ruta),quality=95)
    q['archivos'][key]={'nombre':ruta.name,'sha256':sha(ruta)}
   d['tomas'].append(q);guardar()
   print(serie,t,q['cambio']['visibles'],(q.get('aire')or{}).get('visibles'),q['costura'][:2],flush=True)
  p.evaluate('()=>finHilo()')
 b.close()
 guardar()
 assert not d['errores']
