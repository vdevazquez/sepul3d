"""Abrir el comparador autónomo con WebGL 2 y comprobar la animación contra la simulación sin pantalla."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,os,json,time,platform
D=Path(__file__).resolve().parent
SAL=Path(os.environ.get('RECTA_OUT',D)).resolve()
destino=SAL/'Apoyos'
destino.mkdir(parents=True,exist_ok=True)
def fuente(k):return (SAL/k)if (SAL/k).exists()else D/k
def leer(f):return json.loads(Path(f).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def navegar():
    ancho=int(os.getenv('ANCHO',1366))
    alto=int(os.getenv('ALTO',804))
    rapido=bool(os.getenv('RESUMEN'))
    html=fuente('Elvira_en_El_Salvador.html').read_bytes()
    montaje=leer(fuente('Comparador.json'))
    medida=leer(fuente('Cuerpo.json'))
    assert sha(html)==montaje['html'] and len(html)==montaje['bytes']
    for k,v in medida['fuentes'].items():assert montaje['fuentes'][k]==v,k
    url='http://127.0.0.1:7787/Elvira.html?comprobar=1'
    if not os.getenv('MSAA'):url+='&sinMSAA=1'
    archivo=SAL/'Comparador_web.json'
    comienzo=time.time()
    cpu='desconocido'
    if Path('/proc/cpuinfo').exists():
        cpu=next((x.split(':')[-1].strip()for x in Path('/proc/cpuinfo').read_text().splitlines()if x.startswith('model name')),cpu)
    informe=dict(html_sha256=sha(html),bytes=len(html),entorno=dict(sistema=platform.platform(),cpu=cpu,afinidad=sorted(os.sched_getaffinity(0))if hasattr(os,'sched_getaffinity')else None,mesa=os.getenv('LP_NUM_THREADS')),
      alcance='Dos superficies sobre el mismo avance. Una única respuesta HTML en memoria. Tiempos de redibujo en milisegundos con gl.finish antes de copiar a PNG. La ejecución compartida por software no representa el rendimiento jugable de una GPU dedicada.',
      ajustes=dict(ancho=ancho,alto=alto,msaa=bool(os.getenv('MSAA'))),errores=[],externos=[],avisos=[],vistas=[],series=[],mandos=[])
    def guardar():archivo.write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
    def aviso(tipo,msg):
        campo='errores'if tipo=='error'else'avisos'
        informe[campo].append(msg[:340])
        print(tipo,msg[:225],flush=True);guardar()
    with sync_playwright()as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--renderer-process-limit=1','--num-raster-threads=1','--no-first-run'])
        informe['entorno']['chromium']=browser.version
        pg=browser.new_page(viewport={'width':ancho,'height':alto},device_scale_factor=1)
        pg.on('pageerror',lambda e:aviso('error',str(e)))
        pg.on('console',lambda e:aviso(e.type,e.text)if e.type in ('error','warning')else None)
        def local(req):
            if req.request.url==url:req.fulfill(body=html,content_type='text/html;charset=utf-8')
            else:informe['externos'].append(req.request.url[:180]);req.abort()
        pg.route('**/*',local)
        pg.set_default_timeout(390_000)
        try:
            pg.goto(url,wait_until='load')
            print('Documento en memoria',flush=True)
            def listo():
                pg.wait_for_function('window.falloCuerpo||window.estudioCuerpo&&document.querySelector("#estado").hidden&&!estudioCuerpo.pruebas.pendiente')
                fallo=pg.evaluate('window.falloCuerpo||null')
                if fallo:raise RuntimeError(fallo)
                assert not informe['errores'],informe['errores']
                return pg.evaluate('estudioCuerpo.pruebas.vista')
            def revisar():
                v=pg.evaluate('estudioCuerpo.comprobar()')
                assert not v['error']
                return v
            def captura(codigo):
                v=revisar()
                sc=pg.evaluate("""()=>{
                  const q=n=>document.querySelector(n).getBoundingClientRect()
                  const w=innerWidth,h=innerHeight
                  const controles=[...document.querySelectorAll('main button,main input')].map(e=>e.getBoundingClientRect())
                  return {w,h,ancho:document.body.scrollWidth,alto:document.body.scrollHeight,
                   desborde:controles.some(b=>b.left<-.01||b.right>w+.01),cabecera:q('header').height,pie:q('footer').height}
                }""")
                assert not sc['desborde'] and sc['ancho']<=sc['w']+1,sc
                image=pg.screenshot(full_page=True,animations='disabled')
                assert len(image)>12000 and v['vista']['dibujos']>10 and v['vista']['triangulos']>10000
                v.update(sha256=sha(image),png=codigo+'.png',pagina=sc)
                (destino/v['png']).write_bytes(image)
                informe['vistas'].append(v)
                print(codigo,round(v['ms']),v['vista']['i'],round(v['vista']['s'],3),v['vista']['triangulos'],flush=True)
                guardar()
            def contrastar():
                v=listo();dir=v['dir'];ritmo=v['ritmo']
                datos=pg.evaluate('estudioCuerpo.leer()')
                filas=[leer(fuente(f'T_{modo}_{dir}_0_{ritmo}.json'))for modo in ['continua','n10']]
                assert len(datos)==len(filas[0])==len(filas[1])
                espacio=angular=0.;apoyos=0
                for i,q in enumerate(datos):
                    for j,serie in enumerate(filas):
                        p=serie[i]
                        assert i==q[0]==p[0]
                        espacio=max(espacio,abs(q[1]-p[1]),abs(q[2]-p[5]),abs(q[3]-p[7]))
                        for pie in [0,1]:
                            angular=max(angular,abs(q[4+4*j+pie]-p[13+12*pie]))
                            if q[6+4*j+pie]!=(p[11+12*pie]<=1.e-6):apoyos+=1
                informe['series'].append(dict(sentido=dir,ritmo=ritmo,muestras=len(datos),max_error_S_Z_v=espacio,max_error_rodilla_grados=angular,distintos_apoyos=apoyos))
                print('Contraste',dir,ritmo,len(datos),espacio,angular,apoyos,flush=True)
                guardar()
                assert espacio<.00002 and angular<.05 and apoyos<=2
            def pulsar(selector):
                pg.locator(selector).click()
                listo()
                informe['mandos'].append(selector)
            def salto(pos):
                pg.evaluate('i=>estudioCuerpo.colocar(i)',pos)
                assert revisar()['vista']['i']==pos
            def tecla(k):
                pg.keyboard.press(k);informe['mandos'].append(k)
                return revisar()['vista']['i']
            listo();informe['inicio_segundos']=round(time.time()-comienzo,3)
            informe['inicio']=pg.evaluate('estudioCuerpo.pruebas')
            captura('Perfil_subida');contrastar()
            if rapido:return
            i=listo()['i']
            assert tecla('ArrowRight')==i+1
            assert tecla('ArrowLeft')==i
            assert tecla('Shift+ArrowLeft')==i-10
            assert tecla('Shift+ArrowRight')==i
            pulsar('[data-vista="volumen"]')
            captura('Volumen_subida')
            pulsar('[data-vista="botas"]')
            captura('Botas_subida')
            pulsar('[data-dir="-1"]')
            contrastar()
            captura('Botas_bajada')
            pulsar('[data-vista="perfil"]')
            captura('Perfil_bajada')
            pulsar('[data-ritmo="correr"]')
            contrastar()
            pulsar('[data-dir="1"]')
            contrastar()
            assert tecla('Home')==0
            assert tecla('End')==listo()['poses']-1
            pulsar('[data-factor=".5"]')
            pulsar('[data-factor=".25"]')
            i=tecla('Home');assert i==0
            pg.keyboard.press('Space')
            pg.wait_for_function('estudioCuerpo.pruebas.vista.i>=3')
            pg.keyboard.press('Space')
            assert not revisar()['vista']['anda']
            informe['mandos'].extend(['Space','Space'])
            pulsar('[data-factor="1"]')
            pulsar('[data-ritmo="andar"]')
            salto(410)
            pulsar('#criterio')
            assert pg.locator('dialog').evaluate('d=>d.open')
            pg.keyboard.press('Escape')
            assert not pg.locator('dialog').evaluate('d=>d.open')
            for w,h in [(948,768),(390,844)]:
                pg.set_viewport_size(dict(width=w,height=h))
                pg.wait_for_function('document.querySelector("#lienzo").clientWidth<=innerWidth')
                captura('Seccion_'+str(w))
            assert not informe['externos'] and not informe['errores']
            informe['final']=pg.evaluate('estudioCuerpo.pruebas')
            informe['completo']=True
        finally:
            informe['segundos']=round(time.time()-comienzo,3)
            guardar();browser.close()
if __name__=='__main__':navegar()
