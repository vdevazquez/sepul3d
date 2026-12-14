"""Compara el búfer RGBA completo al repetir la misma pose con y sin culling.
No estima cadencia. MESA=1 python Pruebas/visibilidad.py identificador
"""
from browser import *
import sys,statistics,hashlib
which=sys.argv[1] if len(sys.argv)>1 else 'Actual'
dest=BASE/'Rendimiento'
dest.mkdir(exist_ok=True,parents=True)
script=(BASE/'reproducir.js').read_text()
result=[]
game=os.getenv('JUEGO','Jugar.html')
out=dest/(which+'_visibilidad.json')
def resumir(r):
 return {k:[q['segundo'],q['antes']['tri'],q['despues']['tri'],q['diferencias'],round(q['msAntes']),round(q['msDespues'])] for k,q in enumerate(r)}
with sync_playwright() as pw:
 for kind,ts in [('ruta',[0,5,14,22,30,41,48,60,75,93,96,98,104,107]),('subida',[0,5,15,30,45,60,75,81,90,115,130,145])]:
  if '--corto' in sys.argv:ts=[0,24,49,76,93,107] if kind=='ruta' else [0,45,89]
  # Evitar que la segunda lectura en la misma pose oculte un fallo transitorio.
  ts=sorted(set(ts+[t+u/60 for t in ([5,48,93]if kind=='ruta'else [45,89])for u in (1,2,3,7)]))
  b,a=abrir(pw,960,540,os.getenv('OPCIONES','?qa=1'),game=game)
  a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=90000)
  a.evaluate(script,dict(kind=kind,debug=False,scale=1,sombras=True))
  gpu=a.evaluate('''()=>{const gl=game.stage.renderer.getContext();return gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)}''')
  info=dict(proyecto=hashlib.sha256((BASE.parent/'PrototipoWeb'/game).read_bytes()).hexdigest(),gpu=gpu,chromium=b.version,ancho=960,alto=540,registro=result)
  for t in ts:
   r=a.evaluate('''t=>{
    const {renderer:r,cam,scene,filtro:f}=game.stage,gl=r.getContext()
    const w=gl.drawingBufferWidth,h=gl.drawingBufferHeight
    const a=new Uint8Array(w*h*4),b=new Uint8Array(a.length),primera=new Uint8Array(a.length)
    const radio=()=>({calls:r.info.render.calls,tri:r.info.render.triangles})
    f.activo=true
    advance(Math.round(60*t))
    const primerPase={...radio(),reutilizada:f.resumen.sol.reutilizada||false}
    gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,primera)
    const paso=(enabled,pix)=>{
      f.activo=enabled
      const now=performance.now()
      r.render(scene,cam)
      gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pix)
      return [radio(),performance.now()-now]
    }
    const [antes,msAntes]=paso(false,a),[despues,msDespues]=paso(true,b)
    let diferencias=0,maximo=0,punto=[],absoluto=0,transitorias=0
    for(let i=0;i<a.length;i+=4){
      let e=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]),Math.abs(a[i+3]-b[i+3]))
      if(a[i]!==primera[i]||a[i+1]!==primera[i+1]||a[i+2]!==primera[i+2]||a[i+3]!==primera[i+3])transitorias++
      if(e>0)diferencias++
      if(e>maximo){maximo=e;punto=[(i/4)%w,h-1-Math.floor(i/4/w)]}
      absoluto+=e
    }
    return {segundo:t,primerPase,transitorias,antes,despues,msAntes,msDespues,detalle:f.resumen,diferencias,maximo,punto,absoluto}
   }''',t)
   r['ruta']=kind;result.append(r)
   print(kind,*resumir([r])[0],r['punto'],r['transitorias'],round(r['detalle']['preparar'],1),flush=True)
   out.write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
  b.close()
assert not any(r['diferencias'] or r['transitorias'] for r in result),'La poda alteró uno o más píxeles'
