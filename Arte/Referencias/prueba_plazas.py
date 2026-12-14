from playwright.sync_api import sync_playwright
from pathlib import Path
import json
import re,hashlib,csv,shutil
from urllib.parse import unquote,urlparse
r=Path(__file__).parent.resolve()
def local(route):
    # Captura todas las solicitudes en memoria. No hay servidor ni conexión a red.
    url=urlparse(route.request.url)
    ruta=(r.parent.parent/unquote(url.path).lstrip('/')).resolve()
    if url.hostname!='cuaderno.invalid' or not ruta.is_relative_to(r.parent.parent) or not ruta.is_file():
        route.abort()
        return
    route.fulfill(path=ruta)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'))
 datos={}
 for w,h in [(1440,1080),(390,844)]:
    p=b.new_page(viewport=dict(width=w,height=h));errores=[]
    p.on('pageerror',lambda e: errores.append(str(e)))
    p.route('**/*',local)
    p.goto('https://cuaderno.invalid/Arte/Referencias/Plazas.html')
    p.wait_for_function('document.querySelector("#medida").textContent.length>0')
    control=p.evaluate("""()=>{
      const out={longitud:datos.eje.length, firmes:datos.firmes.length,objetos:datos.muebles.length,con_suelo_a_medio_metro:0}
      for(let i=0;i<datos.eje.length;i++){
          marcar(i)
          const [s,x,y,z,pend,tran,d]=datos.eje[i]
          if(document.documentElement.scrollWidth>innerWidth)throw Error('Ancho')
          if(el('medida').textContent!==num(s)+' m')throw Error('Estación')
          if(el('z').textContent!==num(900+z)+' m')throw Error('Cota')
          if(el('pend').textContent!==pct(pend)||el('per').textContent!==pct(tran))throw Error('Pendiente')
          if(d<=.5)out.con_suelo_a_medio_metro++
      }
      return out
    }""")
    assert control['longitud']==control['con_suelo_a_medio_metro']==261
    assert control['firmes']==9 and control['objetos']==9
    for btn in p.locator('[data-s]').all():
        btn.click()
        assert p.locator('#paso').input_value()==btn.get_attribute('data-s')
        assert btn.get_attribute('aria-pressed')=='true'
    p.locator('[data-s="183"]').click()
    for f in ['suelo','norte','castillo','carcel']:
        btn=p.locator(f'[data-f="{f}"]')
        btn.click()
        assert btn.get_attribute('aria-pressed')=='true'
        p.wait_for_function("[...document.images].every(im=>im.complete && im.naturalWidth>0)")
        assert p.locator('#foto').get_attribute('src').endswith(('norte'if f=='suelo'else f)+'.jpg')
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if w==1440 and f=='suelo':p.screenshot(path=str(r/'Capturas'/'Plazas.png'),full_page=True)
        if w==390 and f=='castillo':p.screenshot(path=str(r/'Capturas'/'Plazas_movil.png'),full_page=True)
        p.locator('#soloFoto').click()
        assert p.locator('#mezcla').input_value()=='100'
        p.locator('#soloModelo').click()
        assert p.locator('#mezcla').input_value()=='0'
        p.locator('#mezcla').press('ArrowRight')
        assert p.locator('#mezcla').input_value()=='1' and not p.locator('#barra').is_hidden()
    p.locator('#perfil').click(position={'x':29,'y':20})
    assert int(p.locator('#paso').input_value())<40
    assert not errores
    datos[w]=dict(**control,vistas=4,errores=errores)
    p.close()
 datos['motor']=b.version
 datos['metodo']='Chromium con Playwright sin red. Se recorren todas las estaciones y se alternan fotografía y modelo en cuatro pares.'
 datos['sha256']={fn:hashlib.sha256((r/fn).read_bytes()).hexdigest()for fn in ['Plazas.html','Perfil_plazas.csv','Capturas/Contexto_suelo.png','Capturas/Contexto_norte.png','Capturas/Contexto_Trigo.png','Capturas/Contexto_castillo.png']}
 (r/'prueba_plazas.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(datos[390])
 b.close()
