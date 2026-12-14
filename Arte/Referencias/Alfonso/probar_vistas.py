"""Prueba sin red de Comparar.html y opcionalmente de su exportación autónoma.
Usa un único navegador sin GPU. Las capturas son de control y quedan fuera del proyecto.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
import json,mimetypes,sys,hashlib,os
D=Path(__file__).resolve().parent
archivos=[D/'Comparar.html']
if len(sys.argv)>1:archivos.append(Path(sys.argv[1]))
pruebas=[]
with sync_playwright()as api:
 navegador=api.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--disable-gpu','--renderer-process-limit=1','--no-sandbox','--disable-dev-shm-usage','--disable-background-networking'])
 try:
  for f in archivos:
   for w,h in [(1380,980),(390,844)]:
    pg=navegador.new_page(viewport=dict(width=w,height=h),device_scale_factor=1)
    errores=[];recursos=[]
    pg.on('pageerror',lambda e:errores.append(str(e)))
    def servir(route):
        u=urlparse(route.request.url)
        if u.netloc!='alfonso.test':route.abort();return
        p=f if u.path=='/'else D/u.path.lstrip('/')
        if p!=f and (not p.is_relative_to(D/'Vistas')or p.suffix!='.png' or f!=archivos[0]):route.abort();return
        recursos.append(p.name)
        route.fulfill(status=200,body=p.read_bytes(),content_type=mimetypes.guess_type(p.name)[0])
    pg.route('**/*',servir)
    pg.goto('https://alfonso.test/')
    info=dict(fichero='local' if f==archivos[0]else 'autónomo',sha256=hashlib.sha256(f.read_bytes()).hexdigest(),ancho=w,alto=h,vistas={})
    for k in ['Hastial','Ruta']:
      pg.locator('#'+k.lower()).click()
      pg.wait_for_function('''()=>Array.from(document.querySelectorAll("img")).every(i=>i.complete&&i.naturalWidth>0)''')
      assert pg.evaluate('document.documentElement.scrollWidth')==w
      assert pg.locator('#panel').get_attribute('data-vista')==k
      n=pg.locator('#panel').bounding_box()
      assert n['x']>=0 and n['x']+n['width']<=w+.1
      assert pg.locator('#anotar').is_disabled()==(k=='Ruta')
      if k=='Hastial':
        pg.locator('#anotar').click()
        assert pg.locator('#hitos').is_visible()
        assert pg.locator('#hitos circle').count()==24
        assert pg.locator('#porc').input_value()=='100'
      pg.locator('#soloAnt').click()
      assert pg.locator('#porc').input_value()=='0'
      pg.locator('#porc').focus();pg.keyboard.press('ArrowRight')
      assert pg.locator('#porc').input_value()=='1'and pg.locator('#hitos').is_hidden()
      pg.locator('#soloAct').click()
      assert pg.locator('#porc').input_value()=='100'
      pg.locator('#panel').click(position={'x':n['width']*.45,'y':n['height']*.5})
      assert abs(int(pg.locator('#porc').input_value())-55)<=1
      pg.evaluate('window.scrollTo(0,0)')
      if os.getenv('SALIDA_VISTAS')and f==archivos[0]:
         pg.screenshot(path=str(Path(os.getenv('SALIDA_VISTAS'))/f'Control_{w}_{k}.png'),full_page=True)
      info['vistas'][k]=dict(ancho=round(n['width'],1),alto=round(n['height'],1),tamanos=pg.evaluate('Array.from(document.images,i=>[i.naturalWidth,i.naturalHeight])'))
    assert not errores,errores
    if f!=archivos[0]:assert recursos==[f.name]
    else:assert set(k for k in recursos if k.endswith('.png'))=={v.name for v in (D/'Vistas').glob('*.png')if v.name.startswith(('Hastial_','Ruta_'))}
    info['archivos']=sorted(set(recursos));info['errores']=errores;pruebas.append(info);pg.close()
 finally:navegador.close()
(D/'Navegador.json').write_text(json.dumps(pruebas,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
print(len(pruebas),'comprobaciones de navegador correctas')
