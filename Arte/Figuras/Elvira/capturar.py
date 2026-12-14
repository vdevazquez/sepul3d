"""Fotogramas de Elvira en la escena del juego. No modifica la página empaquetada."""
from pathlib import Path
import base64, json, sys, hashlib, argparse, os
E=Path(__file__).resolve().parent
P=E.parents[2]/'Pruebas'
sys.path.insert(0,str(P))
from browser import abrir,sync_playwright

def firma(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def opciones():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--salida',type=Path,default=E/'Vistas')
    parser.add_argument('--juego',type=Path,default=P.parent/'PrototipoWeb/Jugar.html')
    parser.add_argument('--resolucion',default='1152x720')
    parser.add_argument('--serie',type=Path,default=E/'serie.json')
    parser.add_argument('--comprobar-web',action='store_true')
    parser.add_argument('--solo-web',action='store_true',help='Verifica las vistas existentes sin dibujar nuevas tomas')
    parser.add_argument('--sin-msaa',action='store_true',help='Inspección previa de menor coste')
    parser.add_argument('--consola',action='store_true',help='Admite listas JSON de tomas por entrada estándar')
    return parser.parse_args()

def fotografiar(opts,serie,p,cuaderno):
    salida=opts.salida
    salida.mkdir(exist_ok=True,parents=True)
    formas=['base','postura','viaje']
    vestuario=E/'vestuario.mjs'
    camaras=E/'camaras.js'
    p.evaluate('() => {window.estudio?.liberar();'+vestuario.read_text().replace('export function vestuario','function vestuario')+';window.estudio=vestuario(game.stage.nodes.elvira)}')
    for lote in serie:
        estado=lote.get('estado','inicio')
        ticks=lote.get('pasos',36)
        datos=None
        if estado!='inicio':
            ruta=next((P/'Mision/Partidas').glob(estado+'_*.json'))
            datos=json.loads(ruta.read_text())
            cuaderno.setdefault('partidas',{})[ruta.name]=firma(ruta)
        registro=p.evaluate('''([datos,ticks,andar,charla])=>{
            if(game.menu)game.close()
            game.resume(datos||window.origen)
            game.stage.pisadas.soltar()
            const {w}=game
            w.data.lab=true
            if(andar==='subida')Object.assign(w.data,{entry:-1,p:game.arranqueSubida.slice(),a:-1.145,yaw:-1.145})
            game.applyLayers()
            if(andar==='subida'){
                w.updateNPCs()
                w.startWalk(game.hill)
            }
            const entrada=andar?w.pos[andar]:null
            for(let i=0;i<ticks;i++){
                const [x,y]=w.data.p
                const g=entrada?Math.atan2(entrada[0]-x,entrada[1]-y)-w.data.yaw:0
                const u=andar==='recto'?{y:1}:entrada&&i<ticks-18?{x:Math.sin(g)*.47,y:Math.cos(g)*.47}:{}
                game.tick(1/60,u)
                w.camera(1/60,game.opt.eye,game.opt.gentle)
            }
            game.draw(Math.min(ticks/60,.8),true)
            if(charla)game.press('use')
            return [game.w.data.p,game.w.speed,game.w.data.s.ramal,game.menu]
        }''',[datos,ticks,lote.get('andar'),lote.get('charla')])
        print(estado,registro,flush=True)
        if lote.get('charla') and registro[3]!='talk':
            raise RuntimeError('No se abrió el diálogo al pulsar E')
        print(p.evaluate(camaras.read_text()),flush=True)
        for q in lote['tomas']:
            camara=None
            for forma in q.get('formas',formas):
                nombre=q.get('id',q['vista'])+'_'+forma+'.jpg'
                resultado=p.evaluate('x=>window.encuadre(x)',{**q,'forma':forma})
                if camara is None:
                    camara=resultado['matriz']
                if resultado['matriz']!=camara:
                    raise RuntimeError('La cámara cambió entre variantes')
                if resultado['vista']!='juego':
                    assert abs(camara[13]-resultado['cotaSuelo']-1.65)<1e-8
                destino=salida/nombre
                destino.write_bytes(base64.b64decode(resultado.pop('img')))
                resultado['guion']=dict(lote)
                resultado['sha256']=firma(destino)
                resultado['vestuario']=firma(vestuario)
                resultado['camaras']=firma(camaras)
                cuaderno['tomas'][nombre]=resultado
                print(nombre,'%.2f m a cabeza'%resultado['aCabeza'],destino.stat().st_size,flush=True)
                (salida/'registro.json').write_text(json.dumps(cuaderno,ensure_ascii=False,indent=2)+'\n')

def comprobar_web(navegador):
    p=navegador.new_page()
    errores=[]
    p.on('pageerror',lambda error:errores.append(str(error)))
    origen='http://127.0.0.1:8397/'
    def pagina_local(route):
        url=route.request.url
        if url==origen+'Comparar.html':
            return route.fulfill(status=200,content_type='text/html; charset=utf-8',body=(E/'Comparar.html').read_text())
        if url.startswith(origen+'Vistas/') and url.endswith('.jpg'):
            ruta=E/'Vistas'/Path(url).name
            if ruta.is_file():
                return route.fulfill(status=200,content_type='image/jpeg',body=ruta.read_bytes())
        route.abort()
    p.route('**/*',pagina_local)
    try:
        p.goto(origen+'Comparar.html')
        for ancho,alto in ((1280,720),(390,844)):
            p.set_viewport_size(dict(width=ancho,height=alto))
            n=p.locator('#tomas button').count()
            assert n>=5
            for i in range(n):
                p.locator('#tomas button').nth(i).click()
                for k in ('postura','viaje'):
                    if p.locator('#'+k).is_disabled():
                        continue
                    p.locator('#'+k).click()
                    p.locator('[data-lado="0"]').click()
                    p.evaluate('() => Promise.all(Array.from(document.images,x=>x.decode()))')
                    leida=p.evaluate("""() => [
                        document.getElementById('der').naturalWidth,
                        document.getElementById('corte').value,
                        document.documentElement.scrollWidth,
                        innerWidth
                    ]""")
                    assert leida[0] and leida[1]=='0' and leida[2]<=leida[3]+1,leida
                p.locator('[data-lado="50"]').click()
                p.locator('#corte').press('ArrowRight')
                assert p.locator('#sobre').input_value()=='51'
            print('Comparador comprobado',ancho,alto,n,flush=True)
        assert not errores,errores
    finally:
        p.close()

def main():
    opts=opciones()
    if opts.solo_web:
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),
                                args=['--no-sandbox','--disable-dev-shm-usage'])
            try:
                comprobar_web(b)
            finally:
                b.close()
        return
    ancho,alto=map(int,opts.resolucion.split('x'))
    pagina=opts.juego.resolve()
    cuaderno={'página':firma(pagina),'resolucion':[ancho,alto],'programa':firma(Path(__file__)),'msaa':not opts.sin_msaa,'tomas':{},'errores':[]}
    with sync_playwright() as pw:
        b,p=abrir(pw,ancho,alto,qs='?qa=1&sinMSAA' if opts.sin_msaa else '?qa=1',game=pagina)
        try:
            p.set_default_timeout(120000)
            p.on('pageerror',lambda error:cuaderno['errores'].append(str(error)))
            p.wait_for_function('()=>window.game?.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===window.game?.totalModelos')
            p.evaluate("""()=>{
                window.origen=structuredClone(game.w.data)
                Object.assign(game.opt,{eco:false,light:true,scale:1,solar:556,eye:false,names:false,traces:false,debug:false})
                game.stage.resize()
            }""")
            cuaderno['WebGL']=p.evaluate("""()=>{
                const gl=game.stage.renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info')
                return ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)
            }""")
            print('Preparado',cuaderno['página'][:12],cuaderno['WebGL'],flush=True)
            if not opts.consola:
                fotografiar(opts,json.loads(opts.serie.read_text()),p,cuaderno)
            else:
                for s in sys.stdin:
                    if s.strip()=='fin':break
                    try:
                        if s.strip()=='web':
                            comprobar_web(b)
                            continue
                        serie=json.loads(s if s.strip() else opts.serie.read_text())
                        fotografiar(opts,serie,p,cuaderno)
                    except Exception as e:
                        print('Fallo de la serie',str(e),flush=True)
                    print('Preparado',flush=True)
            if opts.comprobar_web:
                comprobar_web(b)
            if cuaderno['errores']:
                raise RuntimeError(cuaderno['errores'])
        finally:
            b.close()

if __name__=='__main__':main()
