"""Prueba de interacción, coincidencia de las cámaras y vistas de referencia."""
from browser import *
import math,sys,hashlib,base64,tempfile
from PIL import Image,ImageChops
carpeta=BASE/'Web'/os.getenv('VISTAS','Vistas');carpeta.mkdir(exist_ok=True,parents=True)
seleccion=sys.argv[1:] or ['C35','C38','C49','C05','C12','C54','C32','C24','C18','C53','C19','C07']
game=os.getenv('JUEGO','Jugar.html')
vistas=json.loads((BASE.parent/'PrototipoWeb'/'vistas.json').read_text())
if '--todo' in seleccion:seleccion=[v['id'] for v in vistas]
salida={'firma':hashlib.sha256((BASE.parent/'PrototipoWeb'/game).read_bytes()).hexdigest(),'registros':[]}
def imagen(a,clave,final):
 data=a.evaluate('k=>document.getElementById(k).toDataURL("image/jpeg",.937).split(",")[1]',clave)
 with final.open('wb') as f:f.write(base64.b64decode(data))
def q(a,id):
 a.wait_for_function('q=>document.getElementById("inspeccion").dataset.toma===q',arg=id,timeout=60000)
def click(a):
 a.keyboard.press('m')
 a.get_by_role('button',name='Comparar fachadas a pie de calle').click(timeout=15000)
def test(p):
 b,a=abrir(p,1344,756,game=game)
 errors=[];a.on('pageerror',lambda e: errors.append(str(e)))
 a.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos',timeout=90000)
 a.evaluate("()=>{game.w.data.lab=true;game.applyLayers();game.w.updateNPCs();game.draw()}")
 antes=a.evaluate('game.w.data')
 click(a);q(a,'C01')
 assert a.evaluate("game.menu==='vista'&&game.visita.vistas.length") == len(vistas)
 a.keyboard.press('ArrowRight');q(a,'C02')
 a.keyboard.press('ArrowLeft');q(a,'C01')
 for code in seleccion:
  row=next(v for v in vistas if v['id']==code)
  a.select_option('#estacion',code)
  q(a,code)
  info=a.evaluate('''() => {
   let v=document.getElementById('inspeccion')
   let datos={...v.dataset}
   datos.estado=document.getElementById('estadoCampo').textContent
   datos.pie=document.getElementById('datoCampo').textContent
   return datos
  }''')
  assert info['toma']==code
  for k,n in [('antes','Base'),('despues','Ensayo')]:imagen(a,k,carpeta/(code+'_'+n+'.jpg'))
  im1,im2=[Image.open(carpeta/(code+'_'+n+'.jpg')) for n in ('Base','Ensayo')]
  px=ImageChops.difference(im1,im2).convert('L').histogram()
  info['cambio_mayor_8_sobre_255_pct']=round(100*sum(px[9:])/sum(px),3)
  assert min(im1.convert('L').getextrema()[1],im2.convert('L').getextrema()[1])>20
  print(code,info['cambio_mayor_8_sobre_255_pct'],flush=True)
  salida['registros'].append(info)
  if code in ('C01','C35','C38','C24','C49','C54','C53','C32','C73','C74','C75','C77','C78','C79','C80','C81','C82','C86','C89','C90','C91','C92','C93'):
   a.screenshot(path=str(carpeta/(code+'_Comparar.jpg')),quality=95)
 a.select_option('#estacion','C35');q(a,'C35')
 a.mouse.move(750,420);a.mouse.down();a.mouse.move(245,420,steps=4);a.mouse.up()
 z=float(a.input_value('#separar'));assert abs(z-245/1344*100)<.1,z
 a.keyboard.press('c');assert float(a.input_value('#separar'))==50
 a.keyboard.press('l')
 a.wait_for_function('()=>document.getElementById("inspeccion").dataset.luz==="720"')
 with a.expect_download() as e:a.locator('#descargarCampo').click()
 dl=e.value
 path=carpeta/dl.suggested_filename
 dl.save_as(path)
 assert 'C35_1200' in dl.suggested_filename and Image.open(path).size[0]==1344
 a.set_viewport_size(dict(width=390,height=844))
 a.wait_for_function('()=>document.getElementById("antes").width===390',timeout=30000)
 a.screenshot(path=str(carpeta/'Movil.jpg'),quality=92)
 assert a.evaluate("['navegarCampo','pieCampo'].every(id=>{let e=document.getElementById(id);return e.scrollWidth<=e.clientWidth+1})")
 a.keyboard.press('Escape')
 a.wait_for_function('()=>!game.menu')
 assert a.evaluate('game.w.data')==antes
 assert not errors,errors
 salida.update(dict(comprobaciones=['acceso desde el mapa','ida y vuelta','cambio de vista','divisor por puntero y C','luz a mediodía','descarga PNG','barras en 390 × 844','sin cambio de posición, tiempo ni estado del relato'],navegador=b.version))
 b.close()
 (carpeta/'control.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n')
 print('Cuaderno verificado',len(seleccion),flush=True)
with sync_playwright() as pw:test(pw)
