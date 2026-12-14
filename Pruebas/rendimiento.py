"""Fotogramas de WebGL sin captura. No confundir rAF con tiempo de GPU física.

Ejemplos
    MESA=1 ETIQUETA=A_ python Pruebas/rendimiento.py medio 120 ruta
    MESA=1 ETIQUETA=A_ python Pruebas/rendimiento.py 1080p 120 subida --ventanas
    MESA=1 ETIQUETA=A_ python Pruebas/rendimiento.py ligero 6600 ruta --continua
"""
from browser import *
from math import ceil
import sys,statistics,platform,hashlib
profiles={'1080p':(1920,1080,1,True),'ligero':(1280,720,.60,False),'medio':(1280,720,1,True)}
name=sys.argv[1] if len(sys.argv)>1 else '1080p'
width,height,scale,shadow=profiles[name]
limit=int(sys.argv[2]) if len(sys.argv)>2 else 120
route=sys.argv[3] if len(sys.argv)>3 else 'ruta'
mode='ventanas' if '--ventanas' in sys.argv else 'continua' if '--continua' in sys.argv else 'repartida'
assert limit>=12 and route in ('ruta','subida')
def summary(q):
 data=sorted(q);n=len(data)
 return {'n':n,'mediana':round(statistics.median(data),3),'p95':round(data[ceil(.95*n)-1],3),'p99':round(data[ceil(.99*n)-1],3),'max':round(max(data),3),'exceso16_67_pct':round(100*sum(v>16.67 for v in data)/n,3),'exceso33_33_pct':round(100*sum(v>33.333 for v in data)/n,3),'fps_medio':round(1000/statistics.mean(data),3)}
def parametros(path):
 p=Path(path);return p.read_text().strip() if p.exists() else 'sin medir'
def sistema():
 cpu=next((x.split(':')[-1].strip() for x in parametros('/proc/cpuinfo').splitlines() if x.startswith('model name')),platform.processor())
 return {'cpu_visible':cpu,'maquina':platform.machine(),'sistema':platform.system(),'version':platform.release(),'cpu_max':parametros('/sys/fs/cgroup/cpu.max'),'memoria_max_B':parametros('/sys/fs/cgroup/memory.max'),'dri':Path('/dev/dri').exists()}
def concurrencia():
 # El cgroup comparte CPU entre todos los procesos del contenedor.
 return {'carga':list(os.getloadavg()) if hasattr(os,'getloadavg') else None,
    'Blender':sum(1 for f in Path('/proc').glob('[0-9]*/comm') if f.is_file() and leer(f)=='blender')}
def leer(f):
 try:return f.read_text().strip()
 except OSError:return ''
game=os.getenv('JUEGO','Jugar.html')
folder=BASE/'Rendimiento';folder.mkdir(exist_ok=True)
tag=os.environ.get('ETIQUETA','')
qs=os.getenv('OPCIONES','?qa=1')
launch=concurrencia()
with sync_playwright() as pw:
 t0=time.monotonic()
 b,a=abrir(pw,width,height,qs,game=game)
 errors=[];a.on('pageerror',lambda e: errors.append(str(e)))
 a.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
 a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=120000)
 a.evaluate((BASE/'reproducir.js').read_text(),dict(kind=route,debug=False,scale=scale,sombras=shadow))
 inicio=round(time.monotonic()-t0,3)
 print(name,route,mode,'Todos los modelos cargados. Calentamiento.',inicio,flush=True)
 start=concurrencia()
 data=a.evaluate('''async ([limit,ruta,mode])=>{
 let {w,stage,opt,main,hill,draw}=game,d=w.data,line=ruta==='subida'?hill:main
 const rr=stage.renderer,gl=rr.getContext(),dbg=gl.getExtension('WEBGL_debug_renderer_info')
 const gpu=dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):'sin medir'
 const raf=()=>new Promise(resolve=>requestAnimationFrame(resolve))
 for(let i=0;i<8;i++){draw(0,true);await raf()}
 const times=[],cpu=[],tris=[],calls=[],distancia=[],deltaTicks=[],prep=[],reuso=[],cortes=[],mem=[]
 const todos=ruta==='subida'?8933:6447
 const ventanas=ruta==='subida'?[0,27,51,80,113,144]:[0,14.75,41.25,48,75,97.25]
 if(mode==='ventanas'&&limit>720)throw Error('Máximo de 720 muestras por ventanas.')
 let last=performance.now(),pasada=0
 const muestraMem=()=>{if(performance.memory)mem.push(performance.memory.usedJSHeapSize)}
 muestraMem()
 for(let n=0;n<limit&&legs>0;n++){
   if(mode==='ventanas'&&Math.floor(n*ventanas.length/limit)===pasada){
    const t=Math.round(ventanas[pasada++]*60)
    if(i>t)throw Error('Solape de ventanas')
    advance(t)
    for(let k=0;k<4;k++){draw(0,true);await raf()}
    cortes.push({indice:n,segundo:t/60})
    last=performance.now()
   }
   const end=mode==='repartida'?Math.floor((n+1)*todos/limit):i+1
   const paso0=i
   const t=performance.now()
   advance(end)
   cpu.push(performance.now()-t)
   deltaTicks.push(i-paso0)
   tris.push(rr.info.render.triangles);calls.push(rr.info.render.calls)
   distancia.push(+line.near(d.p).m.toFixed(5))
   prep.push(stage.filtro.resumen?.preparar||0);reuso.push(Boolean(stage.filtro.resumen?.sol?.reutilizada))
   await raf()
   let now=performance.now();times.push(now-last);last=now
   if(n%12===11)muestraMem()
 }
 const final={segundo:i/60,fin:!legs,pk:line.near(d.p).m,estado:w.info}
 muestraMem()
 return {gpu,times,cpu,tris,calls,distancia,deltaTicks,prep,reuso,cortes,final,eventos:record,
   memoriaJS:mem.at(-1),maxJS_MiB:mem.length?Math.max(...mem)/1048576:null,heap_B:mem,resolucion:[gl.drawingBufferWidth,gl.drawingBufferHeight],msaa:gl.getContextAttributes().antialias,ahorro:opt.eco??false,modelos:game.totalModelos,
   timerExt:!!gl.getExtension('EXT_disjoint_timer_query_webgl2'),errorGL:gl.getError(),perdida:gl.isContextLost()}
 }''',[limit,route,mode])
 finish=concurrencia()
 assert not errors,errors
 assert not data['perdida'] and data['errorGL']==0,data['errorGL']
 assert data['resolucion']==[round(width*scale),round(height*scale)]
 if mode in ('repartida','continua'):
  assert data['final']['fin'] and data['final']['estado']=='Fin del recorrido.',data['final']
 if route=='ruta':assert len(data['eventos'])>=2 and all(r[1] is True for r in data['eventos'][:2]),data['eventos']
 if mode!='repartida':assert set(data['deltaTicks'])=={1}
 if mode!='continua':assert len(data['times'])==limit
 desc={'ventanas':'Seis ventanas consecutivas por separado. Un paso de 1/60 s por cuadro. Se excluyen el avance hasta cada ventana y cuatro cuadros de calentamiento local.','continua':'Ruta completa sin saltos, un paso de 1/60 s por cuadro.','repartida':'Muestras repartidas en el recorrido íntegro. El envío incluye varios pasos físicos por cuadro.'}
 result={'motor':'Three.js · Chromium '+b.version,'juego_sha256':hashlib.sha256((BASE.parent/'PrototipoWeb'/game).read_bytes()).hexdigest(),'perfil':name,'pasada':route,'modo':mode,'sombras':shadow,'opciones':qs,
  'método':'rAF y envío JS en ms. Ocho cuadros previos. WebGL2 sin capturas. '+desc[mode]+' Incluye el tiempo de bloqueo de la cola de render en JS. El uso del heap se consulta cada doce cuadros. GPU física y UE sin medir.',
  'hardware':sistema(),'entorno':[launch,start,finish],'arranque_hasta_modelos_s':inicio,'resumen':summary(data['times']),'js':summary(data['cpu']),'datos':data}
 out=folder/(tag+name+'_'+route+('' if mode=='repartida' else '_'+mode)+'.json')
 out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(data['gpu'],data['resolucion'],data['final'],data['eventos'],result['resumen'],result['js'],flush=True)
 b.close()
