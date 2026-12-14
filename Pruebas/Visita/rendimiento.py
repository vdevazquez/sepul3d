"""Recorridos en vuelo y a pie en la visita libre sin capturar imágenes.
Ejecutar con MESA=1 LP_NUM_THREADS=2 para usar la ruta de CPU de Chromium.
"""
import math,sys,hashlib,time,statistics,platform,json,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from browser import abrir,sync_playwright
def resumen(s):
    p=sorted(s)
    n=len(p)
    return dict(n=n,mediana=round(statistics.median(p),3),
                p95=round(p[math.ceil(.95*n)-1],3),p99=round(p[math.ceil(.99*n)-1],3),
                maximo=round(max(p),3))
def preparar(file,carpeta,n=26,w=1280,h=720):
    err=[]
    out=dict(archivo=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
        dimensiones=[w,h],plataforma=platform.platform(),hilos=os.environ.get('LP_NUM_THREADS','desconocido'),
        cpu=next((x.split(':')[-1].strip()for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')),'sin medir'),
        advertencia='Intervalos de presentación rAF sin captura, MSAA desactivado. No es tiempo aislado de GPU. La CPU es compartida.',
        casos=[],errores=err)
    carpeta.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        t=time.monotonic()
        b,a=abrir(pw,w,h,'?qa=1&sinMSAA',str(file.resolve()))
        a.on('pageerror',lambda e:err.append(str(e)))
        a.on('console',lambda msg:err.append(msg.text) if msg.type=='error' else None)
        def listo():a.wait_for_function('window.visita?.lista',timeout=180000)
        listo()
        out['carga_s']=round(time.monotonic()-t,3)
        out['motor']=b.version
        out['datos']=a.evaluate("""()=>{
          const gl=document.querySelector('#view').getContext('webgl2')
          const ext=gl.getExtension('WEBGL_debug_renderer_info')
          return {renderer:ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),
             maxTex:gl.getParameter(gl.MAX_TEXTURE_SIZE),memoriaJS:performance.memory?.usedJSHeapSize,
             inicial:visita.stats}
        }""")
        print('Carga',out['carga_s'],out['datos'],flush=True)
        casos=[(0,'ArrowRight','Casco'),(1,'KeyW','Cenital'),(2,'KeyW','Trigo'),(7,'KeyW','Subida')]
        if '--principal' in sys.argv:casos.extend([(3,'KeyW','España'),(4,'KeyW','Barbacana'),(5,'KeyW','Azogue'),(6,'KeyW','Museo')])
        if '--pena' in sys.argv:casos.extend([(10,'KeyW','Paseo'),(16,'KeyW','Escalera'),(17,'KeyW','Rampa')])
        if '--castron' in sys.argv:casos.append((18,'KeyW','Castrón'))
        if '--ortigales' in sys.argv:
            casos.extend([(21,'KeyW','Ortigales'),(22,'KeyW','Pasarelas'),(23,'KeyW','Paso inferior'),
                          (24,'KeyW','Cuesta de Ortigales'),(26,'KeyW','Acceso 7'),(29,'KeyW','Arcos'),
                          (32,'KeyW','Acceso 4'),(33,'KeyW','Taller · portón'),(35,'KeyW','Garaje')])
        for ref,tecla,nombre in casos:
            if '--vuelo' in sys.argv and ref>1:continue
            if '--pie' in sys.argv and ref<2:continue
            a.evaluate('r=>{visita.elegir(r);if(r>=2)visita.cambiar()}',ref)
            listo()
            antes=a.evaluate('()=>visita.registro()')
            info=a.evaluate("""async ([n,code])=>{
               const inc=t=>document.dispatchEvent(new KeyboardEvent(t,{code,key:code,bubbles:true}))
               const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve))
               let salida=[],prev=visita.stats.dibujo,t0=0
               inc('keydown')
               for(let j=0;salida.length<n&&j<n*4+10;j++){
                  const t=await frame(),s=visita.stats
                  if(s.dibujo===prev)continue
                  prev=s.dibujo
                  if(j>=4&&t0)salida.push([+(t-t0).toFixed(4),s.triangles,s.calls,s.w,s.h,+s.sol])
                  t0=t
               }
               inc('keyup')
               return salida
            }""",[n,tecla])
            listo()
            despues=a.evaluate('()=>visita.registro()')
            assert len(info)==n
            ms,tr,ll,w0,h0,sol=zip(*info)
            z=dict(lugar=nombre,modo=antes['modo'],tecla=tecla,interno=[min(w0),min(h0)],sombra=max(sol),
               ms=resumen(ms),fps=round(1000/statistics.mean(ms),3),triangulos=resumen(tr),llamadas=resumen(ll),
               pct_supera_60=round(100*sum(v>1000/60 for v in ms)/n,3),pct_supera_30=round(100*sum(v>1000/30 for v in ms)/n,3),
               desde=antes['utm'],hasta=despues['utm'],rumbo=[antes['rumbo'],despues['rumbo']])
            print(z,flush=True)
            z['muestras_ms_triangulos_llamadas_ancho_alto_sombra']=info
            out['casos'].append(z)
            (carpeta/'Tiempos.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
        b.close()
    assert not err
if __name__=='__main__':
    args=[int(x) for x in sys.argv[3:] if x.isdigit()]
    preparar(Path(sys.argv[1]),Path(sys.argv[2]),*args)
