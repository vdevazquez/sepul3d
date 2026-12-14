"""Ejes de control. Secuencias de entradas con motor a 60 Hz. No usar para medir FPS."""
from browser import *
import sys
which=sys.argv[1] if len(sys.argv)>1 else 'Actual'
dest=BASE/'Revision'/which
dest.mkdir(exist_ok=True,parents=True)
script=(BASE/'reproducir.js').read_text()
with sync_playwright() as p:
 b,a=abrir(p,1024,576,game=os.getenv('JUEGO','Jugar.html'))
 for kind in ['ruta','subida']:
  if kind=='subida':a.reload()
  a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=180000)
  if '--cruces' in sys.argv and kind=='ruta':a.evaluate((BASE/'maniobra.js').read_text())
  a.evaluate(script,dict(kind=kind,debug="--colisiones" in sys.argv))
  steps=[0,5,15,22,30,41,45,47,48,50,60,75,85,90,93,96,97.5,98,100,102,105,106,106.5,107,110,115,120] if kind=='ruta' else [0,15,30,45,60,75,81,90,115,130,145,160,170]
  if '--corto' in sys.argv:steps=[0,5,22,30,41,48,60,75,93,106.5,110] if kind=='ruta' else [0,15,44,75,91,135,150]
  if '--cruces' in sys.argv and kind=='ruta':steps=sorted(set(steps+[19.5,21,23,24,25,26,27,41.45,42.05,48.27,48.9,49,51,51.2,51.5,52,53,54,55,56,57,88]))
  for t in steps:
   r=a.evaluate('t=>advance(60*t)',t)
   a.screenshot(path=str(dest/('%s_%06.2f.jpg'%(kind,r['i']/60))),quality=91)
   if r['done']:break
  report=a.evaluate('({eventos:record,muestras:metrics})')
  if '--cruces' in sys.argv and kind=='ruta':report['cruces']=a.evaluate('controlesCruce')
  report['campos']=['segundo','distanciaEje','desvio','este','norte','brazo','zCamara','velocidad','ramal','yaw']
  (dest/(kind+'.json')).write_text(json.dumps(report,ensure_ascii=False))
  print(kind,report['eventos'],flush=True)
 b.close()
