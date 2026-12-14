from browser import BASE,abrir,sync_playwright
import hashlib,json,csv
out=BASE/'Web'/'Rescate'
out.mkdir(parents=True,exist_ok=True)
path=out.parent/'Recuperacion.html'
datos={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'vistas':[],'errores':[]}
with sync_playwright() as pw:
 b,p=abrir(pw,1320,940,game=path)
 p.on('pageerror',lambda e:datos['errores'].append(str(e)))
 def capturar(archivo):
  p.screenshot(path=out/(archivo+'.jpg'),full_page=True,quality=95)
  j=p.evaluate('''()=>({id:document.querySelector('#seleccion').textContent,resumen:document.querySelector('#medida').textContent,ancho:innerWidth,contenido:document.documentElement.scrollWidth})''')
  print(archivo,j)
  assert j['ancho']==j['contenido']
  datos['vistas'].append(j)
 capturar('Ramal')
 p.click('#siguiente');assert p.locator('#indice').input_value()=='1'
 p.keyboard.press('ArrowLeft');assert p.locator('#indice').input_value()=='0'
 p.click('#detalle');capturar('Detalle')
 p.click('#detalle')
 for k,n in [('p',1282),('m',1314),('ramal',1527),('pendiente',455)]:
  p.click('[data-k='+k+']')
  assert p.evaluate('Number(document.querySelector("#indice").max)+1')==n
  if k=='m':capturar('Mula')
  p.click('#anterior')
  assert p.locator('#indice').input_value()==str(n-1)
  if k=='pendiente':capturar('Eje')
  p.click('#siguiente');assert p.locator('#indice').input_value()=='0'
 p.click('[data-k=ramal]')
 for w,h in [(390,844),(320,652),(844,390)]:
  p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(120)
  capturar('Pantalla_'+str(w))
 p.click('summary')
 with p.expect_download() as save:p.click('#datos')
 ruta=save.value.path();eje=list(csv.DictReader(ruta.open(encoding='utf-8-sig'),delimiter=';'))
 assert all(row['via']=='292662915'and 437100<float(row['Este_EPSG25830'])<437400 for row in eje)
 assert len(eje)==p.evaluate('data.eje.length')
 datos['eje']=len(eje)
 assert not datos['errores']
 b.close()
(out/'verificado.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n')
