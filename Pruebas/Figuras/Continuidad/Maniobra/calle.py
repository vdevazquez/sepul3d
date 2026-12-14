"""Verificar con la escena empaquetada los instantes seleccionados por el ráster auxiliar."""
from pathlib import Path
import base64, json, os, sys, hashlib
D=Path(__file__).resolve().parent
P=D.parents[2]
sys.path.insert(0,str(P))
from browser import abrir,sync_playwright
juego=Path(os.environ['JUEGO']).resolve()
identificador=os.environ.get('SERIE','Actual')
carpeta=D/identificador/'Calle'
carpeta.mkdir(exist_ok=True,parents=True)
firma=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
opciones=os.environ.get('MODOS','tercera').split(',')
guion=P/'reproducir.js'
maniobra=Path(os.environ.get('MANIOBRA',D/'ManiobraV2.js'))
registro={'guion':firma(guion),'maniobra':firma(maniobra),'pagina':firma(juego),'resolucion':[1280,720],
 'motor_hz':60,'toma_hz':30,'modos':{},'errores':[]}
def guardar():
 (carpeta/'registro.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
def lista(k):return {int(i) for i in os.environ.get(k,'').split(',') if i}
def comprobar():
 with sync_playwright() as pw:
  navegador,p=abrir(pw,1280,720,game=juego)
  p.set_default_timeout(480000)
  p.on('pageerror',lambda error:registro['errores'].append(str(error)))
  p.wait_for_function('()=>window.game?.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===window.game?.totalModelos')
  print(identificador,registro['pagina'][:10],flush=True)
  p.evaluate('''() => {
   window.origen=structuredClone(game.w.data)
   const r=game.stage.renderer
   window.renderOriginal=r.render.bind(r)
  }''')
  for j,nombre in enumerate(opciones):
   salir=carpeta/nombre;salir.mkdir(exist_ok=True)
   if j:p.evaluate('''()=>{game.stage.renderer.render=renderOriginal;game.resume(origen);game.stage.pisadas?.soltar?.()}''')
   p.evaluate('''([eye,gentle])=>{game.opt.eye=eye;game.opt.gentle=gentle}''',[nombre.startswith('primera'),'suave' in nombre])
   if j:p.evaluate('()=>game.draw(1/60)')
   p.evaluate(maniobra.read_text())
   p.evaluate(guion.read_text(),dict(kind='ruta'))
   elegidas=lista('FOTOS');pares=lista('PARES')
   if not elegidas:
    elegidas={26,27,28,30,40,660,810,818,1220,1244,1448,1467,1530,1531,1537,1538,1543,1590,1591,1596,1648}
   control=D/identificador/(nombre+'.json')
   motor=json.loads(control.read_text()) if control.exists() else None
   if motor and not lista('PARES'):
    for k in ['viajero1','viajero2']:
     for a in ['paso0Mula','paso1Mula','contraRostro']:
      h=motor['vistas'][k]['maximos'][a]
      if h['x']>.001:pares.add(h['n'])
   if not pares:pares={1244,1467,1537,1538}
   elegidas.update(pares)
   p.evaluate((D/'parejas.js').read_text(),dict(tomas=sorted(elegidas),dobles=sorted(pares)))
   datos=registro['modos'][nombre]={'fotos':[]}
   while True:
    b=p.evaluate('()=>avanceConFotos()')
    for f in b['fotos']:
     info=f['info']
     n=f['n']
     path=salir/('%04d.jpg'%n)
     path.write_bytes(base64.b64decode(f['jpg']))
     info['jpeg']=firma(path);info['par']=f['par']
     datos['fotos'].append(info)
     print(nombre,n,f['par'] and round(f['par']['porcentaje'],3),flush=True)
    datos['hasta']=b['n'];datos['acciones']=b['registro']
    guardar()
    if b['fin'] or (os.environ.get('CORTO') and b['n']>max(elegidas)):break
   if not os.environ.get('CORTO'):
    assert len(datos['acciones'])==5 and all(k[1] is True for k in datos['acciones'][:4])
   assert {i['n'] for i in datos['fotos']}==elegidas
  navegador.close()
 guardar()
 assert not registro['errores']
if __name__=='__main__':comprobar()
