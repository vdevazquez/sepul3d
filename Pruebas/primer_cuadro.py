"""El primer cuadro de la versión jugable. No requiere game, cámara fija ni parámetros de QA."""
from browser import *
import hashlib,sys,math
f=Path(sys.argv[1]).resolve()
out=BASE/'Web'/'Primero'/sys.argv[2];out.mkdir(parents=True,exist_ok=True)
esperados=int(sys.argv[3]) if len(sys.argv)>3 else len(json.loads((BASE.parent/'PrototipoWeb/geometria.json').read_text()))
js="""
const cuenta=window.__comprobacion={modelos:0,errores:[]}
window.addEventListener('error',e=>cuenta.errores.push(String(e.message)))
window.addEventListener('modeloPreparado',()=>cuenta.modelos++)
function leer(){
 const d=JSON.parse(localStorage.getItem('sepulveda.v2.auto'))
 return d&&{t:d.t,p:d.p,m:d.m,grupos:d.trail.length,lab:d.lab,ramal:d.s.ramal}
}
window.addEventListener('pagehide',()=>sessionStorage.setItem('ultimo',JSON.stringify(leer())))
const observador=new MutationObserver(cambios=>{
 if(!document.getElementById('load')?.hidden)return
 observador.disconnect()
 cuenta.cargados=cuenta.modelos
 cuenta.reloj_ms=performance.now()
 cuenta.ultima=leer()
 dispatchEvent(new Event('blur'))
 cuenta.apertura=leer()
 cuenta.sin_qa=typeof window.game==='undefined'
 const sostener=!sessionStorage.getItem('paso')
 if(sostener)dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW',key:'w',bubbles:true,cancelable:true}))
 requestAnimationFrame(()=>{
  if(sostener)dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW',key:'w',bubbles:true,cancelable:true}))
  dispatchEvent(new Event('blur'))
  cuenta.siguiente=leer()
  sessionStorage.setItem('paso','1')
 })
})
observador.observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['hidden']})
"""
r={'html':hashlib.sha256(f.read_bytes()).hexdigest(),'lotes':esperados,'hilo':'Navegador sin ?qa ni eventos sobre el modelo. Se inyecta W en la página al retirarse el velo de carga y se suelta tras el primer cuadro. El evento blur provoca un guardado en cada lectura. La segunda apertura arranca sin tecla. El tiempo de carga depende de la concurrencia de pruebas y del equipo.','pruebas':[]}
def tomar():
 a.wait_for_function("!!window.__comprobacion?.siguiente",timeout=240000)
 d=a.evaluate('window.__comprobacion')
 r['pruebas'].append(d);escribir()
 assert d['sin_qa'] and not d['errores']
 assert d['modelos']==d['cargados']==esperados,d
 assert d['apertura']['lab']
 assert abs((d['siguiente']['t']-d['apertura']['t'])-1/60)<1e-7,d
 return d
def escribir():(out/'prueba.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
with sync_playwright() as pw:
 b,a=abrir(pw,960,540,qs='',game=f,previo=js)
 d=tomar()
 assert d['ultima'] is None and d['apertura']['t']==0
 assert d['apertura']['grupos']==0
 r['primer_paso_mm']=round(math.dist(d['siguiente']['p'],d['apertura']['p'])*1000,6)
 assert abs(r['primer_paso_mm']-5.2/3.6)<1e-5,r['primer_paso_mm']
 a.keyboard.down('w')
 a.wait_for_timeout(620)
 a.keyboard.up('w')
 a.keyboard.press('h')
 a.locator('#sheet').wait_for(state='visible',timeout=90000)
 a.screenshot(path=str(out/'Ajustes.jpg'),quality=92)
 a.reload(timeout=240000)
 d=tomar()
 assert d['ultima']==d['apertura'],d
 assert d['siguiente']['p']==d['apertura']['p'] and d['apertura']['p']!=r['pruebas'][0]['siguiente']['p']
 a.screenshot(path=str(out/'Reanudada.jpg'),quality=94);b.close()
 r['apto']=True;escribir()
 print(r['primer_paso_mm'],r['lotes'],d['siguiente'])

