from pathlib import Path
from playwright.sync_api import sync_playwright
import time,os,json
BASE=Path(__file__).resolve().parent
def abrir(p,width=1280,height=720,qs='?qa=1',game='Jugar.html',previo=None):
 args=['--enable-precise-memory-info','--no-sandbox','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--disable-background-timer-throttling']
 env=dict(os.environ)
 if os.environ.get('MESA')=='1':
  args+=['--ignore-gpu-blocklist','--use-gl=angle','--use-angle=gl-egl']
  env.update(EGL_PLATFORM='surfaceless',LIBGL_ALWAYS_SOFTWARE='1')
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=args,env=env)
 page=b.new_page(viewport=dict(width=width,height=height),device_scale_factor=1)
 if previo:page.add_init_script(previo)
 page.on('pageerror',lambda e: print('ERROR',e,e.stack,flush=True))
 page.on('console',lambda msg: print('console',msg.text[:500],flush=True) if msg.type in ['error','warning'] else None)
 path=BASE.parent/'PrototipoWeb'/game
 page.route('**/*',lambda route:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=path.read_text()) if route.request.resource_type=='document' else route.abort())
 page.goto('http://127.0.0.1:8397/'+path.name+qs,timeout=180000)
 return b,page
if __name__=='__main__':
 with sync_playwright() as p:
  b,a=abrir(p)
  a.wait_for_timeout(800)
  print(a.evaluate('document.body.innerText.slice(0,600)'))
  a.screenshot(path='/tmp/web0.png')
  b.close()
