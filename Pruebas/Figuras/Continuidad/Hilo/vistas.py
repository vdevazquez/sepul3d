"""Tomas en la propia página y comparación de dos pasadas de WebGL."""
from pathlib import Path
import os,sys,json,hashlib,base64
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]))
from browser import abrir,sync_playwright
pagina=Path(os.environ['JUEGO']).resolve()
out=D/os.environ.get('SERIE','Vista')
out.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
datos={'pagina':sha(pagina),'medida':sha(D/'lectura.js'),'capturas':[],'errores':[]}
lector=(D/'lectura.js').read_text()
if os.environ.get('RAYA'):
 from ancla import ampliar
 lector=ampliar(lector)
 datos['ancla']=sha(D/'ancla.py')
def guardar():(out/'tomas.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n')
casos=json.loads(os.environ.get('TOMAS','{"tercera_espera":[[49,1],[180,1],[328,1],[394,1],[448,1],[480,1]],"primera_mirar":[[408,1],[456,1],[462,1,8]],"tercera_ramal":[[478,0],[482,0],[498,0],[550,0],[620,0]],"suave_andar":[[390,1],[432,1]]}'))
with sync_playwright()as pw:
 b,p=abrir(pw,1280,720,qs='?qa=1&inicio=1',game=pagina)
 p.on('pageerror',lambda e:datos['errores'].append(str(e)))
 p.set_default_timeout(370000)
 p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos')
 p.evaluate('()=>window.inicioHilo=structuredClone(game.w.data)')
 print('Lista',datos['pagina'][:10],flush=True)
 for j,(serie,objetivos) in enumerate(casos.items()):
  if j:p.evaluate('()=>{game.resume(inicioHilo);game.stage.pisadas.soltar()}')
  modo,caso=serie.split('_')
  p.evaluate(lector,dict(modo=modo,caso=caso))
  for t in objetivos:
   q=p.evaluate('v=>puntoHilo(...v)',t)
   a=q['detalle']
   f=out/f'{serie}_{t[0]:03}.jpg'
   f.write_bytes(base64.b64decode(q['foto']))
   a.update(archivo=f.name,sha256=sha(f))
   if not a['nivel']:
    ui=f.with_name(f.stem+'_HUD.jpg')
    p.screenshot(path=str(ui),quality=94)
    a.update(hud=ui.name,sha_hud=sha(ui))
   datos['capturas'].append(a);guardar()
   print(f.name,a['grupos'],(a.get('aire')or {}).get('visibles'),(a.get('suelo')or {}).get('visibles'),flush=True)
  p.evaluate('()=>finHilo()')
 b.close()
 guardar()
 assert not datos['errores']
