"""Comprueba lectura de cuaderno, pestañas y foco con ratón, teclado y un mando simulado."""
from browser import *
import sys,hashlib
juego=os.getenv('JUEGO','Jugar.html')
version=sys.argv[1]
carpeta=BASE/'Web'/'Diario'/version
carpeta.mkdir(parents=True,exist_ok=True)
archivo=(BASE.parent/'PrototipoWeb'/juego)
casos=[]
d=dict(sha256=hashlib.sha256(archivo.read_bytes()).hexdigest(),casos=casos,alcance='Playwright envía eventos a Chromium. Mando estándar simulado por la API del navegador. La velocidad de la captura no mide fps.')
def control(p):
 return p.evaluate("""()=>{
   const s=document.getElementById('sheet'),q=s.querySelector('nav'),e=s.querySelector('[aria-current]')
   const r=s.getBoundingClientRect(),u=q?.getBoundingClientRect()
   const activo=e?.getAttribute('aria-controls')
   return {y:s.scrollTop,max:s.scrollHeight-s.clientHeight,alto:s.clientHeight,desborde:s.scrollWidth-s.clientWidth,
    seccion:activo?.split('_')[1],foco:document.activeElement?.id,x:r.left,r:r.right,ancho:innerWidth,
    menu:game.menu,nota:s.querySelector('.memoria')?.textContent??'',barra:u?[u.top-r.top,u.bottom-r.top]:null,
    datos:[game.w.data.s.dia,game.w.data.s.minuto,game.w.data.s.resolucion]}
 }""")
def verificar(p):
 h=control(p)
 assert h['menu']=='book' and h['desborde']<=1 and h['x']>=-1 and h['r']<=h['ancho']+1,h
 assert h['barra'][0]>=-.9 and h['barra'][1]<h['alto']-20,h
 return h
def partida(nombre):
 f=next((BASE/'Mision'/'Partidas').glob(nombre+'*.json'))
 return json.loads(f.read_text(encoding='utf8'))
with sync_playwright() as pw:
 b,p=abrir(pw,960,540,game=juego)
 p.set_default_timeout(90000)
 d['navegador']=b.version
 errores=[]
 p.on('pageerror',lambda e:errores.append(str(e)))
 p.wait_for_function('()=>game.stage.scene.children.filter(c=>c.name.startsWith("Estudio")).length===game.totalModelos')
 p.evaluate("""()=>{
  const pad={index:1,connected:true,mapping:'standard',axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false,value:0}))}
  Object.defineProperty(navigator,'getGamepads',{value:()=>[null,pad]})
  window.pulsa=i=>{for(const fase of [true,false]){
     pad.buttons[i].value=+fase;pad.buttons[i].pressed=fase;game.input(1/60)
  }}
 }""")
 def guardar(n):p.screenshot(path=str(carpeta/(n+'.jpg')),quality=94)
 def boton(i):p.evaluate('i=>pulsa(i)',i)
 for num,muestra,w,h,escala in [(1,'01',960,540,1),(2,'08',960,540,1),(3,'07',1280,720,1.5),(4,'09',390,844,1.5),(5,'03',1536,864,.85)]:
  p.set_viewport_size({'width':w,'height':h})
  p.evaluate("""([ej,e])=>{
   game.resume(ej)
   document.body.style.setProperty('--size',e)
   game.opt.size=e
   game.draw()
  }""",[partida(muestra),escala])
  p.keyboard.press('j')
  inicio=verificar(p)
  assert inicio['foco']=='sheet' and inicio['y']==0 and inicio['seccion']=='visto',inicio
  if muestra in ['01','03']:assert inicio['nota']=='',inicio
  if muestra=='08':assert 'Sol' in inicio['nota'],inicio
  if muestra=='09':assert 'Callé' in inicio['nota'],inicio
  if muestra=='07':assert 'Lope' in inicio['nota'],inicio
  antes=p.evaluate('game.w.data')
  if num in (1,2,3,4):guardar(str(num)+'_Diario')
  p.keyboard.press('PageDown')
  baja=verificar(p)
  assert 0<baja['y']<baja['alto']
  p.keyboard.press('PageUp');assert verificar(p)['y']<=1
  p.keyboard.press('End');fin=verificar(p);assert abs(fin['y']-fin['max'])<=1 and fin['seccion']=='fuentes'
  p.keyboard.press('Home')
  sec=['visto','dicho','falta','recua','fuentes']
  for i,j in enumerate(sec[1:],1):
   p.keyboard.press('ArrowRight');v=verificar(p)
   assert v['seccion']==j,(j,v)
   if num==1 and i==2:guardar('1_Tres_caminos')
  for j in sec[:-1][::-1]:
   p.keyboard.press('ArrowLeft');v=verificar(p)
   assert v['seccion']==j,(j,v)
  p.locator('[data-ap="3"]').click()
  assert verificar(p)['seccion']=='recua'
  p.locator('[data-ap="0"]').click()
  p.mouse.move(w-138,round(h*.5));p.mouse.wheel(0,210)
  p.wait_for_function('()=>document.getElementById("sheet").scrollTop>15')
  rueda=verificar(p)
  p.keyboard.press('Escape')
  boton(8);pad=verificar(p);assert pad['y']==0 and pad['foco']=='sheet'
  boton(13);assert verificar(p)['y']>0
  boton(12);assert verificar(p)['y']<=1
  for j in sec[1:]:
   boton(15);assert verificar(p)['seccion']==j,j
  for j in sec[:-1][::-1]:
   boton(14);assert verificar(p)['seccion']==j,j
  assert p.evaluate('game.w.data')==antes
  boton(1);assert p.evaluate('game.menu')==''
  casos.append(dict(muestra=muestra,escala=escala,w=w,h=h,inicio=inicio,pagina=baja['y'],rueda=rueda['y'],final=fin['y'],ultima=fin['seccion'],pestanas=sec,teclado=True,mando=True,raton=True,mismo_estado=True))
  print(num,w,h,'OK',baja['y'],fin['y'],flush=True)
 b.close()
 assert not errores,errores
 (carpeta/'prueba.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf8')

