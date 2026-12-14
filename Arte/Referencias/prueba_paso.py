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
    p.goto('https://cuaderno.invalid/Arte/Referencias/Paso_azogue.html')
    p.wait_for_function('document.getElementById("cuenta").textContent.length>0')
    p.locator('#cambios').check()
    if w==1440:p.screenshot(path=str(r/'Capturas'/'Paso_azogue.png'),full_page=True)
    p.locator('#cambios').uncheck()
    for b0 in p.locator('button[data-i]').all():
        b0.click()
        assert p.locator('#paso').input_value()==b0.get_attribute('data-i')
        assert p.locator('#'+(b0.get_attribute('data-d')or 'ida')).get_attribute('aria-pressed')=='true'
    p.locator('#anterior').click();assert p.locator('#paso').input_value()=='50'
    p.locator('#siguiente').click();assert p.locator('#paso').input_value()=='51'
    control=p.evaluate("""()=>{
      const out={}
      for(const d of ['ida','vuelta']){
        for(const [i,t] of datos.vistas.entries()){
          const rama=t.tramo+'_'+d
          const c=out[rama]??={estaciones:0,rayos:0,primero:{},estaciones_visibles:{},tapado:{X:0,Y:0},cambios:0}
          document.getElementById(d).click()
          paso.value=i
          paso.dispatchEvent(new Event('input'))
          if(document.documentElement.scrollWidth>innerWidth)throw Error('Ancho')
          if(!document.getElementById('cuenta').textContent.includes(' '+(i+1)+' de'))throw Error('Estación')
          const a=abrir(t[d].antes),b=abrir(t[d].despues)
          c.estaciones++
          c.rayos+=a.length
          for(let j=0;j<a.length;j++){
            c.primero[b[j]]=(c.primero[b[j]]||0)+1
            if(a[j]!==b[j])c.cambios++
          }
          for(const k of new Set(b))c.estaciones_visibles[k]=(c.estaciones_visibles[k]||0)+1
          for(const k of ['X','Y'])c.tapado[k]+=t[d].tapado[k]
        }
      }
      return out
    }""")
    if w==1440:
        datos['control']=control
        datos['tipos']=p.evaluate("Object.fromEntries(Object.entries(tonos).map(([k,v])=>[k,v[1]]))")
        datos['sha256_GLB']=p.evaluate('datos.hashes')
    else:assert datos['control']==control
    count=sum(z['rayos']for z in control.values())
    assert count==1213056
    assert not errores
    datos[w]=dict(rayos_por_montaje=count,visitas=104,errores=errores)
    p.close()
 datos['motor']=b.version
 datos['metodo']='Playwright sin red, sobre vistas precalculadas en Blender. Doble sentido, dos escenarios y oclusión del jardín.'
 (r/'prueba_paso.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2),encoding='utf-8')
 print(datos[390])
 b.close()
