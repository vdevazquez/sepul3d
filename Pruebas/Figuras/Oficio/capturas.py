"""A/B en la misma sesión de Chromium sobre geometría y poses idénticas."""
import base64,json,os,subprocess,sys,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
destino=Path(os.environ.get('DESTINO',d))
versiones=os.environ.get('VERSIONES','AB')
w=int(os.environ.get('ANCHO',1080));h=int(os.environ.get('ALTO',684))
repetir=int(os.environ.get('PASADAS',5))
mesa=os.environ.get('MESA')=='1'
for clave in versiones:(destino/clave).mkdir(exist_ok=True,parents=True)
with tempfile.TemporaryDirectory() as carpeta,sync_playwright() as pw:
 js=Path(carpeta)/'banco.js'
 subprocess.run(['node',d/'preparar.mjs',js],check=True)
 args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage']
 env=dict(os.environ)
 if mesa:
    args+=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=gl-egl']
    env.update(EGL_PLATFORM='surfaceless',LIBGL_ALWAYS_SOFTWARE='1')
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=args,env=env)
 page=browser.new_page(viewport={'width':w,'height':h})
 page.set_default_timeout(120000)
 errores=[]
 page.on('pageerror',lambda e: errores.append(str(e)))
 page.on('console',lambda a: errores.append(a.text)if a.type=='error'else None)
 page.set_content('<style>body{margin:0}</style>')
 page.add_script_tag(path=str(js));assert not errores,errores
 gpu=page.evaluate('''()=>{const gl=document.querySelector("canvas").getContext("webgl2"),e=gl.getExtension("WEBGL_debug_renderer_info");
    return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}''')
 info={}
 for i,caso in enumerate(sys.argv[1:] or page.evaluate('()=>lista')):
    info[caso]={}
    for v in versiones if i%2==0 else versiones[::-1]:
        datos=page.evaluate('q=>window.caso(...q)',[caso,v,repetir])
        assert not errores,errores
        img=datos.pop('img')
        if not mesa:(destino/v/(caso+'.jpg')).write_bytes(base64.b64decode(img.split(',')[1]))
        info[caso][v]=datos
        print(v,caso,datos,flush=True)
    if len(versiones)>1:
        for dato in ['triangles','calls']:assert info[caso]['A'][dato]==info[caso]['B'][dato]
 if set(versiones)==set('AB') and not sys.argv[1:]:
    (destino/('mesa.json'if mesa else 'capturas.json')).write_text(json.dumps({'chromium':browser.version,'motorGrafico':gpu,'tamano':[w,h],'casos':info,'errores':errores},indent=2,ensure_ascii=False)+'\n')
 browser.close()
