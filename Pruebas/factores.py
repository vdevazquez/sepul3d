"""Diagnóstico de presentación en la entrada a la Plaza de España.
No mide FPS de juego ni duración de GPU. Aísla el coste de distintas opciones en una pose fija.
"""
from browser import BASE,abrir,sync_playwright
from pathlib import Path
import statistics,sys,os,json,hashlib,argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--version',default='H05')
parser.add_argument('--sin-msaa',action='store_true')
parser.add_argument('--muestras',type=int,default=6)
cfg=parser.parse_args()
if not cfg.version.isalnum() or cfg.muestras<2:parser.error('Selecciona versión alfanumérica y al menos dos muestras')
j=(BASE.parent/'PrototipoWeb'/os.environ.get('JUEGO','Jugar.html')).resolve()
dest=BASE/'Rendimiento'
dest.mkdir(exist_ok=True)
p=dest/(cfg.version+'_factores'+('_simple' if cfg.sin_msaa else '')+'.json')
def mediana(v):return round(statistics.median(v),3)
with sync_playwright() as pw:
    b,a=abrir(pw,1920,1080,qs='?qa=1'+('&sinMSAA' if cfg.sin_msaa else ''),game=str(j))
    errores=[]
    a.on('pageerror',lambda e:errores.append(str(e)))
    a.on('console',lambda msg:errores.append(msg.text) if msg.type=='error' else None)
    a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=150000)
    a.evaluate((BASE/'reproducir.js').read_text(),dict(kind='ruta',scale=1,sombras=True))
    # Referencia independiente de simulación, del segundo 0 al 14,75. Un paso
    # cada vez sin dibujar. Se excluye el último dibujo de los tiempos de CPU.
    entrada=a.evaluate("""()=>{
      let t=performance.now(),ref=game.stage.draw,contador=0,coste=0
      game.stage.draw=function(...args){
         coste=performance.now()-t;contador++
         return ref.apply(this,args)
      }
      const avance=advance(885)
      game.stage.draw=ref
      if(contador!==1||!record[0][1])throw Error('Estado de inicio')
      const gl=game.stage.renderer.getContext(),d=gl.getExtension('WEBGL_debug_renderer_info')
      return {pasos:avance.i,tiempo_antes_de_dibujar_ms:coste,
        dispositivo:d?gl.getParameter(d.UNMASKED_RENDERER_WEBGL):'',msaa:gl.getContextAttributes().antialias,
        centro:game.w.data.p,camara:game.stage.cam.matrixWorld.elements,
        proyeccion:game.stage.cam.projectionMatrix.elements,hora:game.opt.solar}
    }""")
    assert entrada['pasos']==885 and entrada['msaa'] != cfg.sin_msaa
    datos=dict(juego_sha256=hashlib.sha256(j.read_bytes()).hexdigest(),navegador=b.version,
      condicion='Pose inmóvil a 14,75 s. Dos órdenes opuestos. Tres dibujos iniciales por condición fuera de medida. Se sincroniza leyendo un píxel central en WebGL2. No se mide FPS ni tiempo de GPU.',
      columnas=['dibujo_hasta_renderizar_ms','renderizar_ms','despues_de_renderizar_ms','lectura_ms','total_sincrono_ms','triangulos','llamadas','reutiliza_sombra'],
      entrada=entrada,series={},resumen={})
    opciones=[(px,mat)for px in (1920,1152,768) for mat in ('solar','material','difusa')]
    print(entrada,flush=True)
    for px,mat in opciones+opciones[::-1]:
        clave=f'{px}_{mat}'
        muestras=a.evaluate("""async ([px,modo,n,e])=>{
         const {stage,draw,opt}=game,rr=stage.renderer,gl=rr.getContext(),c=stage.cam
         const y=Math.round(px*9/16)
         opt.eco=modo==='difusa';opt.light=modo==='solar'
         rr.setSize(px,y,false)
         if(gl.drawingBufferWidth!==px||gl.drawingBufferHeight!==y)throw Error('Tamaño de búfer')
         const animar=()=>new Promise(r=>requestAnimationFrame(r)),reloj=()=>performance.now()
         const pixel=new Uint8Array(4),res=[],original=stage.renderizar
         let t1,t2
         stage.renderizar=function(...v){t1=reloj();original.apply(this,v);t2=reloj()}
         try{
          for(let i=-3;i<n;i++){
           await animar()
           const t0=reloj();draw(0,true);const t3=reloj()
           gl.readPixels(px/2,y/2,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
           const t4=reloj()
           if(gl.getError()||pixel[3]!==255||gl.isContextLost())throw Error('Contexto de prueba')
           if([c.matrixWorld.elements,c.projectionMatrix.elements].some((v,i)=>
             v.some((q,k)=>Math.abs(q-(i?e.proyeccion:e.camara)[k])>1e-7)))throw Error('Se movió la cámara')
           if(i>=0)res.push([t1-t0,t2-t1,t3-t2,t4-t3,t4-t0,rr.info.render.triangles,rr.info.render.calls,
                   Boolean(stage.filtro.resumen?.sol?.reutilizada)])
          }
          return res
         }finally{stage.renderizar=original}
        }""",[px,mat,cfg.muestras,entrada])
        grupo=datos['series'].setdefault(clave,[])
        grupo.extend(muestras)
        datos['resumen'][clave]=[mediana(q) for q in list(zip(*grupo))[:7]]
        print(clave,len(grupo),datos['resumen'][clave],flush=True)
    assert not errores,errores
    b.close()
p.write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
