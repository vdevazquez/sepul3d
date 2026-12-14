"""Coste del controlador y de las dos mallas en el HTML autónomo de la montura.

El coste de escena es una medición con sincronización WebGL forzada, no una
predicción de FPS en una GPU de escritorio. El control sin figuras conserva
la misma cámara, el escenario y el sombreado de contacto bajo los cascos.
"""
from pathlib import Path
import hashlib,json,os,platform,statistics
from resena import abrir_prueba,sync_playwright,base,archivo
salida=base/'Coste.json'
n=int(os.environ.get('PARES','8'))
assert n>=4 and n%2==0
def conservar():
 salida.write_text(json.dumps(registro,indent=2,ensure_ascii=False)+'\n')
def estadistica(a):
 return {'muestras':len(a),'media_ms':statistics.mean(a),'mediana_ms':statistics.median(a),
  'min_ms':min(a),'max_ms':max(a),'p95_ms':sorted(a)[-max(1,len(a)//20)]}
registro={'html':hashlib.sha256(archivo.read_bytes()).hexdigest(),'ancho':1280,'alto':720,
 'mesa':os.environ.get('MESA')=='1','hilos_mesa':os.environ.get('LP_NUM_THREADS'),
 'plataforma':platform.platform(),'errores':[],'dibujo':[],
 'metodo':'Cámara inmóvil tras montar y trotar desde el Trigo. Un píxel leído al terminar cada dibujo. Sin captura de imágenes. Dos calentamientos por condición. Orden AB y BA alternado.'}
with sync_playwright() as pw:
 b,p=abrir_prueba(pw)
 p.on('pageerror',lambda e:registro['errores'].append(str(e)))
 registro['navegador']=b.version
 registro['entorno']=p.evaluate('''()=>{
  const gl=montura.motor.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info')
  return {fabricante:ext&&gl.getParameter(ext.UNMASKED_VENDOR_WEBGL),gpu:ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),
   webgl:gl.getParameter(gl.VERSION),nucleos:navigator.hardwareConcurrency,muestras:gl.getParameter(gl.SAMPLES)}
 }''')
 p.keyboard.press('h')
 # Repetir los mismos tramos de control a tiempo fijo. Cada fila representa
 # la media de un bloque. Los 60 Hz son de la simulación, no del render.
 toma='''()=>{
  const m=window.montura,res={}
  function tramo(nombre,n,entrada={}){
   const t0=performance.now()
   m.avanzar(n,entrada)
   res[nombre]={ms:(performance.now()-t0)/n,tics:n,modo:m.telemetria().modo}
  }
  m.nuevo(0);m.accion('e')
  tramo('aproximar_y_montar',438)
  m.accion('g')
  tramo('trote',228,{w:true,trote:true})
  tramo('frenar',86,{freno:true})
  m.accion('e')
  tramo('bajar',262)
  return res
 }'''
 p.evaluate(toma)
 sim=[p.evaluate(toma)for _ in range(9)]
 registro['control']={'bloques':sim,'por_tic':{k:estadistica([a[k]['ms']for a in sim])for k in sim[0]}}
 p.evaluate("""()=>{
  const m=montura
  m.nuevo(0);m.accion('e');m.avanzar(448,{});m.accion('g');m.avanzar(181,{w:true,trote:true})
  if(m.telemetria().aire!=='Trote')throw Error('El caballo no está trotando')
  const g=m.motor.getContext(),pixel=new Uint8Array(4)
  window.costeMontura=(presente)=>{
   m.simulacion.objeto.visible=presente
   const t0=performance.now()
   m.render()
   g.readPixels(3,3,1,1,g.RGBA,g.UNSIGNED_BYTE,pixel)
   const ms=performance.now()-t0,d=m.telemetria()
   return {ms,presente,triangulos:d.caras,llamadas:d.llamadas,instante:d.t,
    camara:d.camara,ancho:g.drawingBufferWidth,alto:g.drawingBufferHeight,ligero:d.rapido,error:g.getError()}
  }
 }""")
 for ligero in (False,True):
  if ligero:p.keyboard.press('m')
  def dibujar(presente):
   datos=p.evaluate('b=>costeMontura(b)',presente)
   assert datos['ligero']==ligero and datos['error']==0,datos
   return datos
  for modo in [False,True,False,True]:dibujar(modo)
  grupo={'ligero':ligero,'pares':[]}
  registro['dibujo'].append(grupo)
  for i in range(n):
   par=[dibujar(m)for m in ([False,True]if i%2==0 else[True,False])]
   antes,despues=sorted(par,key=lambda r:r['presente'])
   assert antes['camara']==despues['camara']and antes['instante']==despues['instante']
   assert despues['triangulos']-antes['triangulos']==33482
   grupo['pares'].append({'orden':par,'delta_ms':despues['ms']-antes['ms']})
   conservar()
   print(ligero,i,round(antes['ms'],2),round(despues['ms'],2),flush=True)
  for modo,nombre in [(True,'completa'),(False,'sin_figuras')]:
   grupo[nombre]=estadistica([s['ms'] for par in grupo['pares'] for s in par['orden'] if s['presente']==modo])
  grupo['diferencia_por_par']=estadistica([q['delta_ms']for q in grupo['pares']])
  conservar()
 b.close()
 assert not registro['errores']
