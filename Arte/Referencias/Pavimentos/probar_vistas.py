"""Prueba A/B del paño T02 sin red. Compilar primero con construir.mjs en la misma carpeta temporal."""
from pathlib import Path
from urllib.parse import urlparse
import os,json,statistics,hashlib,time,argparse,sys
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
P=D.parents[2]
def hashde(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def motor(api,mesa):
    args=['--no-sandbox','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--disable-background-networking',
          '--disable-background-timer-throttling','--renderer-process-limit=1']
    env=dict(os.environ)
    env.update(LP_NUM_THREADS='1',OMP_NUM_THREADS='1')
    if mesa:
        args+=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=gl-egl']
        env.update(EGL_PLATFORM='surfaceless',LIBGL_ALWAYS_SOFTWARE='1')
    return api.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=args,env=env)
def medir(api,tmp,mesa,salida):
    start=time.monotonic()
    visor=(tmp/'T02.js')
    rutas={'/T02.js':visor,'/Carcel.glb':P/'Arte/Geometria/Carcel_ensayo.glb'}
    for n in ('Encuentro','Moviles'):rutas['/'+n+'.glb']=D.parent/(n+'_ensayo.glb')
    assert all(f.is_file()for f in rutas.values())
    browser=motor(api,mesa)
    try:
        page=browser.new_page(viewport=dict(width=960,height=540),device_scale_factor=1)
        def local(route):
            uri=urlparse(route.request.url)
            if uri.netloc!='t02.test':return route.abort()
            if uri.path=='/':
                return route.fulfill(status=200,content_type='text/html',body='<!doctype html><meta charset="utf-8"><title>T02</title><body><script src="/T02.js"></script>')
            if uri.path not in rutas:return route.abort()
            route.fulfill(status=200,content_type='text/javascript'if uri.path.endswith('.js')else'model/gltf-binary',body=rutas[uri.path].read_bytes())
        page.route('**/*',local)
        problemas=[];avisos=[]
        def problema(e):
            problemas.append(str(e)[:600])
            print('Aviso',problemas[-1],flush=True)
        page.on('pageerror',problema)
        def consola(msg):
            if msg.type=='error':problema(msg.text)
            if msg.type=='warning':avisos.append(msg.text[:240])
        page.on('console',consola)
        page.set_default_timeout(120000)
        page.goto('https://t02.test/',wait_until='load')
        if problemas and page.evaluate('!window.T02&&!window.fallo'):raise RuntimeError('Carga interrumpida. '+problemas[-1])
        page.wait_for_function('()=>window.T02||window.fallo')
        if page.evaluate('!!window.fallo'):raise RuntimeError(page.evaluate('window.fallo'))
        info=page.evaluate('window.T02.info')
        print('Perfil',info,flush=True)
        def paso(tipo,vista,n):
            return page.evaluate('v=>window.T02.dibujar(...v)',[tipo,vista,n])
        tibia=[paso(o,'Plaza',1)for o in 'ABL']
        registros=[]
        for orden in ('ABL','BLA','LAB','ALB'):
            for o in orden:
                r=paso(o,'Plaza',3)
                assert r['calls']==tibia[0]['calls'] and r['triangles']==tibia[0]['triangles']
                registros.append(r)
            print('Serie',orden,round(time.monotonic()-start,1),'s',flush=True)
        capturas={}
        for vista in ('Plaza','Piedra','Puerta'):
            for tipo in 'ABL':
                nome=f'{vista}_{tipo}.jpg'
                m=paso(tipo,vista,1)
                page.screenshot(path=str(salida/nome),type='jpeg',quality=94)
                capturas[nome]=dict(sha256=hashde(salida/nome),pose=m['pose'])
        assert not problemas,problemas
        resumen={}
        for t in 'ABL':
            a=sorted(k for r in registros if r['tipo']==t for k in r['tiempos'])
            resumen[t]=dict(cuadros=len(a),mediana_ms=round(statistics.median(a),3),p90_ms=a[int(.9*(len(a)-1))],max_ms=max(a))
        info.update(navegador=browser.version,criterio='Paño de prueba en WebGL2. Solo Cárcel, Encuentro, Moviles y terreno local. PCF 1024, sombra fija. Las tres texturas residen a la vez. Intervalos con lectura de píxel síncrona. Sin personajes, misión ni interfaz. Ejecución compartida con otros trabajos.',
            modos={'A':'Losa repetida de 512 px','B':'Única de 2048 × 1024','L':'Única de 1024 × 512'},
            referencias={n:hashde(p)for n,p in rutas.items()},texturas={p:hashde(D/p)for p in ('carcel.js','Texturas.json','Ligero/Texturas.json')},
            preparacion=tibia,medianas=resumen,series=registros,capturas=capturas,avisos=avisos)
        (salida/'WebGL.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        print('Medianas',resumen,flush=True)
    finally:
        browser.close()
        print('Duración',round(time.monotonic()-start,1),'s',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tmp',type=Path)
    parser.add_argument('--salida',type=Path)
    p=parser.parse_args()
    out=p.salida or p.tmp
    out.mkdir(exist_ok=True,parents=True)
    with sync_playwright()as api:medir(api,p.tmp,os.getenv('MESA')=='1',out)
