"""Reproduce sin alterar el HTML. Los datos no son una medida de rendimiento."""
from pathlib import Path
import base64, json, os, sys, hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from browser import abrir,sync_playwright
juego=Path(os.environ['JUEGO']).resolve() if 'JUEGO' in os.environ else D.parents[2]/'PrototipoWeb/Jugar.html'
identificador=os.environ.get('SERIE','Muestra')
carpeta=D/identificador
carpeta.mkdir(exist_ok=True)
toma=D.parents[1]/'reproducir.js'
firma=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
opciones=os.environ.get('MODOS','tercera,suave,primera').split(',')
conservar=[int(n) for n in os.environ.get('FOTOS','').split(',') if n]
registro={'medir':firma(D/'medir.js'),'pagina':firma(juego),'guion':firma(toma),'resolucion':[1280,720],
 'motor_hz':60,'toma_hz':30,'subdivisor':int(os.environ.get('DIVISOR',2)),'modos':{},'errores':[]}
def guardar():
 (carpeta/'registro.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
def comprobar():
 with sync_playwright() as pw:
  navegador,p=abrir(pw,width=1280,height=720,game=juego)
  p.set_default_timeout(180000)
  p.on('pageerror',lambda error:registro['errores'].append(str(error)))
  p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=430000)
  print(identificador,registro['pagina'][:10],flush=True)
  p.evaluate('''() => {
   const s=game.stage, r=s.renderer, presentar=r.render.bind(r)
   window.real=false
   r.render=(...args)=>{if(window.real)return presentar(...args)}
   window.origen=structuredClone(game.w.data)
  }''')
  for j,nombre in enumerate(opciones):
   if j:p.evaluate('''()=>{game.resume(origen);game.stage.pisadas?.soltar?.()}''')
   p.evaluate('''([eye,gentle])=>{game.opt.eye=eye;game.opt.gentle=gentle}''',[nombre.startswith('primera'),'suave' in nombre])
   # Tras reanudar un mundo nuevo se reproduce el primer encuadre del juego.
   # En el primer modo lo hizo ya la propia carga de la página.
   if j and not os.environ.get('SINREINICIO'):p.evaluate('()=>game.draw(1/60,false)')
   p.evaluate(toma.read_text(),dict(kind='ruta',debug=False,scale=1,sombras=True))
   p.evaluate((D/'medir.js').read_text(),dict(divisor=registro['subdivisor'],fotos=conservar if j==0 else []))
   medidas=[];tomas=[]
   for _ in range(120):
    bloque=p.evaluate('()=>controlContinuidad()')
    medidas.extend(bloque['filas'])
    for item in bloque['fotos']:
     ruta=carpeta/(nombre+'_%04d.jpg'%item['n'])
     ruta.write_bytes(base64.b64decode(item['datos']))
     tomas.append({'archivo':ruta.name,'sha256':firma(ruta),'n':item['n']})
    if bloque['fin']:break
    if len(medidas)%720==0:print(nombre,len(medidas),flush=True)
   datos=p.evaluate('()=>({acciones:record,tics:i,estado:game.w.info,esquema:campos,modelos:game.totalModelos})')
   campos=datos.pop('esquema')
   (carpeta/(nombre+'.json')).write_text(json.dumps({'columnas':campos,'cuadros':medidas},ensure_ascii=False,separators=(',',':'))+'\n')
   datos['fotos']=tomas
   datos['n']=len(medidas)
   datos['saltos']=[]
   antes=None
   for fila in medidas:
    v=dict(zip(campos,fila))
    if antes and v['visible']!=antes['visible']:
     datos['saltos'].append([antes,v])
     print(nombre,antes['n'],v['n'],v['visible'],antes['potencial'],v['potencial'],flush=True)
    antes=v
   registro['modos'][nombre]=datos
   guardar()
   assert bloque['fin'] and len(medidas)>1450
   assert datos['acciones'][0][1] and datos['acciones'][1][1]
  if os.environ.get('CARPO'):
   from Carpo.tomas import capturar
   capturar(p,juego,D/'Carpo'/os.environ.get('CARPO','Vista'))
  navegador.close()
 guardar()
 assert not registro['errores']
if __name__=='__main__':comprobar()
