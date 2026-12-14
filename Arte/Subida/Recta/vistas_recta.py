"""Verificación local del HTML autónomo con Chromium y WebGL 2. El documento se entrega interceptando la única petición."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,os,json,base64,time,platform
D=Path(__file__).resolve().parent
S=Path(os.environ.get('S',D.parent)).resolve()
SAL=Path(os.environ.get('RECTA_OUT',D)).resolve()
destino=SAL/'Web'
destino.mkdir(parents=True,exist_ok=True)
def fuente(k):return (SAL/k)if (SAL/k).exists()else D/k
def leer(f):return json.loads(Path(f).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def navegar():
    ancho=int(os.getenv('ANCHO',1152))
    html=fuente('El_Salvador.html').read_bytes()
    taller=leer(fuente('Taller.json'))
    url=f'http://127.0.0.1:7787/Estudio.html?qa=1&verificar=1&ancho={ancho}'
    if not os.getenv('MSAA'):url+='&sinMSAA=1'
    archivo=SAL/'Navegador.json'
    comienzo=time.time()
    cpu='desconocido'
    if Path('/proc/cpuinfo').exists():
        cpu=next((x.split(':')[-1].strip()for x in Path('/proc/cpuinfo').read_text().splitlines()if x.startswith('model name')),cpu)
    informe=dict(html_sha256=sha(html),bytes=len(html),entorno=dict(sistema=platform.platform(),cpu=cpu,afinidad=sorted(os.sched_getaffinity(0))if hasattr(os,'sched_getaffinity')else None,mesa=os.getenv('LP_NUM_THREADS')),
      alcance='Proyecciones fijas y dos sentidos de marcha en el tramo central. Tiempos de redibujo en milisegundos con gl.finish antes de copiar a PNG. La ejecución compartida por software no representa el rendimiento jugable de una GPU dedicada.',
      ajustes=dict(ancho=ancho,msaa=bool(os.getenv('MSAA'))),errores=[],externos=[],avisos=[],vistas=[])
    def guardar():archivo.write_text(json.dumps(informe,ensure_ascii=False,indent=1)+'\n')
    def aviso(tipo,msg):
        campo='errores'if tipo=='error'else'avisos'
        informe[campo].append(msg[:340])
        print(tipo,msg[:225],flush=True)
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--renderer-process-limit=1','--num-raster-threads=1','--no-first-run'])
        informe['entorno']['chromium']=b.version
        pg=b.new_page(viewport={'width':1420,'height':891},device_scale_factor=1)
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
            pg.wait_for_function('window.cuaderno||window.errorVisor')
            def revisar():
                assert not informe['errores'],informe['errores']
                fallo=pg.evaluate('window.errorVisor||null')
                if fallo:raise RuntimeError(fallo)
            revisar()
            datos=pg.evaluate('cuaderno.datos')
            informe['visor']=datos
            print('Control',datos['gl'],datos['ajustes'],datos['inicio_ms'],flush=True)
            sums=pg.evaluate('window.sumasGLB||{}')
            assert len(sums)==datos['modelos']
            assert datos['comprobacion']=={k:q['sha']for k,q in taller['alternativas'].items()}
            informe['edificios_verificados']=len(sums)
            assert not informe['externos']
            assert sum(x['jardin']for x in datos['ajustes'])==taller['soporte']['jardin']
            assert datos['canto']['antes']==taller['soporte']['union']['caras_iniciales']and datos['canto']['despues']==taller['soporte']['union']['caras_finales']
            guardar()
            def capturar(vista,n,codigo=None,**opciones):
                cfg=dict(vista=vista,n=n,pretil=True,muro=True,pico=True,arboles=True,sombras=True,dir=1,s=89.665)
                cfg.update(opciones)
                res=pg.evaluate('(q)=>cuaderno.captura(q)',cfg)
                image=base64.b64decode(res.pop('png').split(',')[1])
                assert len(image)>12000 and res['errorGL']==0
                archivo=codigo or (vista+('_Base'if n==0 else f'_N{n:02d}'))
                if n:assert f'n{n:02d}'in res['activos']
                else:assert not res['activos']
                assert res['estado']==cfg
                assert len(res['huellas'])==(2 if vista.startswith('P')else 0)
                for q in informe['vistas']:
                   a,b=q['estado'],res['estado']
                   if all(a[k]==b[k]for k in('vista','s','dir')):assert q['vista']==res['vista'],archivo
                res['sha256']=sha(image);res['png']=archivo+'.png'
                (destino/res['png']).write_bytes(image)
                informe['vistas'].append(res)
                print(archivo,round(res['ms']),res['px'],res['cara'],res['llamadas'],flush=True)
                guardar();revisar()
            for n in [0,9,10,11]:capturar('R01',n)
            if os.getenv("RESUMEN"):
                for vista in ['K30','K04']:capturar(vista,10)
                for d in [1,-1]:capturar('P1',10,'Perfil_'+('Sube' if d==1 else 'Baja')+'_10',s=89.40,dir=d)
            else:
                for vista in ['C106','K30','K04','R03','R04','R02']:capturar(vista,10)
                capturar('K30',10,'K30_SinCopas',arboles=False)
                capturar('R04',0)
                for n in [9,10,11]:
                    for d in [1,-1]:capturar('P1',n,'Perfil_'+('Sube'if d==1 else'Baja')+f'_{n:02d}',s=89.40,dir=d)
                capturar('P2',10,'Detras_Sube',s=89.76)
                capturar('P2',10,'Detras_Baja',s=89.66,dir=-1)
            assert len(set(m['sha256']for m in informe['vistas']if m['estado']['vista']=='R01'))==4
            def evento(selector,tipo='click',valor=None):
                return pg.evaluate("""([s,t,v])=>{
                  const x=document.querySelector(s)
                  if(t==='click')x.click()
                  else if(t==='tecla')document.dispatchEvent(new KeyboardEvent('keydown',{code:v,bubbles:true,cancelable:true}))
                  else{x.value=v;x.dispatchEvent(new Event(t,{bubbles:true}))}
                  return cuaderno.estado()
                }""",[selector,tipo,valor])
            def turno():
                pg.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
                revisar();guardar()
                print("Turno",len(sec),flush=True)
            sec=[]
            informe["acciones"]=sec
            sec.append(evento('#reset'))
            sec.append(evento('[data-n="9"]'))
            sec.append(evento('body','tecla','KeyB'))
            assert sec[-1]['n']==0
            turno()
            sec.append(evento('body','tecla','KeyB'))
            assert sec[-1]['n']==9
            turno()
            sec.append(evento('#muro'));assert not sec[-1]['muro']
            sec.append(evento('#elegir','change','P1'))
            sec.append(evento('#paso','input','323'))
            assert abs(sec[-1]['s']-(88.61+2.11*.323))<1e-8
            turno()
            sec.append(evento('#cambiar'));assert sec[-1]['dir']==-1
            sec.append(evento('#impulso'));assert sec[-1]['rodando']
            turno()
            sec.append(evento('#impulso'));assert not sec[-1]['rodando']and sec[-1]['s']<sec[-2]['s']
            sec.append(evento('#reset'))
            turno()
            sec.append(evento('#ayuda'));assert pg.evaluate('document.querySelector("#guia").open')
            pg.evaluate('document.querySelector("#guia").close()')
            informe['acciones']=sec
            informe['encaje']={}
            for w,h in [(1420,891),(768,942),(390,820)]:
                pg.set_viewport_size(dict(width=w,height=h));turno()
                estado=pg.evaluate("""()=>{
                  const cx=document.querySelector("canvas").getBoundingClientRect()
                  return {ancho:innerWidth,alto:innerHeight,total:document.documentElement.scrollWidth,lienzo:[cx.x,cx.y,cx.width,cx.height]}
                }""")
                assert estado['total']<=w+1 and estado['lienzo'][2]>200
                informe['encaje'][str(w)]=estado
            informe['visor']=pg.evaluate('cuaderno.datos')
            assert len(informe['visor']['pruebas'])==2
            assert not informe['externos']
            informe['tiempo_pared_s']=round(time.time()-comienzo,2)
            informe['verificado']=True
            print('Prueba completa',len(informe['vistas']),informe['visor']['pruebas'],informe['tiempo_pared_s'],flush=True)
        finally:
            guardar()
            b.close()
if __name__=='__main__':navegar()

