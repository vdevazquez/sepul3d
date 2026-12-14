"""Control del HTML entregable, sin modificarlo. Procedencia HTTP local simulada para probar persistencia."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from argparse import ArgumentParser
import os,json,hashlib
R=Path(__file__).resolve().parent
def sha(data): return hashlib.sha256(data).hexdigest()
def leer(nombre): return json.loads((R/nombre).read_text())
def prueba(fichero,chromium='/usr/bin/chromium'):
    html=fichero.read_bytes()
    glb={x:sha(((R.parent if x=='Margen' else R.parents[1]/'Referencias')/(x+'_ensayo.glb')).read_bytes())for x in ('Margen','Curva','Peana')}
    informes=dict(html=sha(html),bytes=len(html),guardas=sha((R/'Guardas.json').read_bytes()))
    errores=[];avisos=[];inesperada=[]
    url='http://127.0.0.1:7787/Juego.html?qa=1&verificar=1&ahorro=1'
    def importar(rt):
        if rt.request.url==url:
            rt.fulfill(body=html,content_type='text/html;charset=utf-8')
        else:
            inesperada.append(rt.request.url[:180]);rt.abort()
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=chromium,headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--renderer-process-limit=2','--num-raster-threads=1'])
        informes['chromium']=b.version
        pg=b.new_page(viewport={'width':480,'height':270},device_scale_factor=1)
        pg.on('pageerror',lambda e:(errores.append(str(e)[:400]),print('ERROR',str(e)[:400],flush=True)))
        pg.on('console',lambda e:(errores if e.type=='error'else avisos).append(e.text[:400])if e.type in('error','warning')else None)
        pg.route('**/*',importar)
        pg.set_default_timeout(120_000)
        def listo():
            pg.wait_for_function('window.game&&window.sumasGLB&&Object.keys(sumasGLB).length===game.totalModelos')
            assert not errores,errores
        pg.goto(url,wait_until='load')
        listo()
        q=pg.evaluate("""() => {
          const s=game.stage,gl=s.renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
          return {renderer:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),lotes:game.totalModelos,
            glb:Object.fromEntries(['Margen','Curva','Peana'].map(k=>[k,sumasGLB[k]])),
            plano:game.w.data.plano,copas:s.flight.capas.seto.children.map(o=>o.name),
            triangulosES01:s.scene.getObjectByName('Firme_ES01').geometry.index.count/3,error:gl.getError()}
        }""")
        print('HTML',informes['html'],q,flush=True)
        assert q['glb']==glb and q['copas']==leer('Activacion.json')['nombres'] and q['plano']==10 and q['error']==0
        assert q['triangulosES01']==leer('Capturas/Lectura.json')['vistas']['P77']['Conjunto']['es01']
        informes['motor']=q
        partidas=pg.evaluate((R/'prueba_navegador.js').read_text(),leer('Guardas.json'))
        assert len(partidas)==10 and sum(v['ajuste']for v in partidas)==7
        informes['partidas']=partidas
        print('Partidas',len(partidas),flush=True)
        guarda=pg.evaluate("()=>game.read('manual')")
        pg.reload(wait_until='load')
        listo()
        persistencia=pg.evaluate("""antes=>{
          const g=game,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
          const salida={}
          for(const k of ['manual','auto']){
            const d=g.read(k)
            if(!eq(d,antes))throw Error('Se perdió la partida '+k)
            g.resume(d)
            salida[k]={igual: eq(d,g.w.data),correccion:g.w.ajustePlano,plano:g.w.data.plano}
          }
          return salida
        }""",guarda)
        assert all(m==dict(igual=True,correccion=False,plano=10)for m in persistencia.values()),persistencia
        informes.update(persistencia=persistencia,errores=errores,avisos=avisos,solicitudes_ajenas=inesperada)
        print('Tras recarga',persistencia,'Avisos',avisos,'Red externa',inesperada,flush=True)
        assert not errores and not inesperada,(errores,inesperada)
        b.close()
    return informes
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('html',type=Path)
    p.add_argument('--chromium',default=os.getenv('CHROMIUM','/usr/bin/chromium'))
    p.add_argument('--guardar',action='store_true')
    a=p.parse_args()
    informe=prueba(a.html,a.chromium)
    if a.guardar:(R/'Produccion.json').write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
