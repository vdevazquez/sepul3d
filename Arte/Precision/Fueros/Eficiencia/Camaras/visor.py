"""Genera una página local para cotejar pares de fotogramas originales."""
from pathlib import Path
import json,hashlib,sys,re,os
D=Path(__file__).resolve().parent
destino=D/'Comparar.html'
def cargar(k):return json.loads((D/k).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
nombres=[
 'Los Fueros · losas junto al pretil','Los Fueros · giro de las juntas',
 'Los Fueros · encuentro con el Trigo','Plaza del Trigo · junto a los bancos',
 'Barbacana · pie de la terraza','Barbacana · transición lateral',
 'Barbacana · calzada','Puerta del Azogue · fuente',
 'Puerta del Azogue · paso interior','Santos · arranque del jardín',
 'Santos · talud frente al Museo','Santos · vista hacia el Museo',
 'Subida El Salvador · primer tramo','Subida El Salvador · límite del firme',
 'Subida El Salvador · giro','Subida El Salvador · canal y losas']
def datos():
 a,b=[cargar(n+'.json')for n in ['AO3','AO4']]
 m=cargar('Diferencias.json')
 assert a['sesion']==b['sesion']
 assert m['compilaciones']==[f['archivo_sha256']for f in (a,b)]
 assert len(a['capturas'])==len(b['capturas'])==len(m['tomas'])==len(nombres)
 assert a['sesion']['resolucion']==[960,540]
 fotos=[]
 for i,(k,t)in enumerate(m['tomas'].items()):
  assert re.fullmatch(r'[0-9]{2}_[a-zA-Z]+',k)and int(k[:2])==i+1
  p=a['capturas'][k];q=b['capturas'][k]
  for j in ('t','p','camara','fov','entrada','clase'):assert p[j]==q[j]
  for etapa,info in [('AO3',p),('AO4',q)]:
   assert sha(D/(etapa+'_'+k+'.jpg'))==info['sha256']
  if p['framebuffer']==q['framebuffer']:assert t['max']==t['media_rgb']==0
  s=p['clase']=='subida'
  fotos.append(dict(nombre=nombres[i],id=k,t=p['t'],s=s,pk=p['subida' if s else 'pk'],
    x=p['p'][0],y=p['p'][1],igual=p['framebuffer']==q['framebuffer'],
    media=t['media_rgb'],p99=t['p99'],pico=t['max'],sobre=round(t['sobre8']*960*540)))
 return fotos
html="""<!doctype html>
<html lang="es"><meta charset="utf-8">
<meta content="width=device-width,initial-scale=1" name="viewport">
<meta name="color-scheme" content="dark">
<title>Sepúlveda · El peso del agua · Comparar pavimentos</title>
<style>
*{box-sizing:border-box}
body{background:#151b20;color:#f4f1e9;font:16px/1.4 system-ui,sans-serif;margin:0}
main{width:min(100% - 24px,960px);margin:18px auto 26px}
header,nav,.opciones,.datos{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
header{justify-content:space-between;margin-bottom:12px}
header small{letter-spacing:.12em;color:#d9bb85}
h1{font:normal clamp(23px,4vw,31px)/1.15 Georgia,serif;margin:0}
p{font-size:.9rem;margin:8px 0;color:#c6cdd2}
button,select{background:#252f37;border:1px solid #657481;border-radius:4px;color:inherit;font:inherit;padding:7px 11px;min-height:42px;cursor:pointer}
button:hover,button[aria-pressed=true]{background:#dfc590;color:#1d211f;border-color:transparent}
select{min-width:0;flex:auto;width:1px;text-overflow:ellipsis;font-weight:500}
:focus-visible{outline:3px solid #ffe5ae;outline-offset:2px}
.marco{margin:10px 0;position:relative;isolation:isolate;background:#080a0b;aspect-ratio:16/9;--corte:50%}
img{position:absolute;inset:0;display:block;width:100%;height:auto;pointer-events:none}
#antes{clip-path:inset(0 calc(100% - var(--corte)) 0 0)}
#regla{position:absolute;top:0;bottom:0;left:var(--corte);width:2px;background:#ffdfa5;box-shadow:0 0 2px #000}
#regla:after{content:'↔';position:absolute;top:50%;transform:translate(-50%,-50%);text-align:center;background:#16202b;color:#ffdfa5;border-radius:50%;width:29px;line-height:29px;font-size:21px}
#corte{appearance:none;position:absolute;inset:0;margin:0;width:100%;height:100%;background:none;cursor:ew-resize;touch-action:pan-y}
#corte::-webkit-slider-thumb{appearance:none;border:none;width:2px;height:20px;background:none}
#corte::-moz-range-thumb{appearance:none;border:none;width:2px;height:20px;background:none}
.opciones{justify-content:center}
.datos{justify-content:space-between;padding:9px 0 4px;margin-top:10px;border-top:1px solid #414b52;font-size:.92em}
.datos b{font-variant-numeric:tabular-nums;color:#f2d7a4}
a{color:#ebcea0}
#estado{font-variant-numeric:tabular-nums;min-height:1.3em}
@media(max-width:520px){button,select{font-size:14px;padding:6px 7px} .opciones{gap:4px}.opciones button{flex:1}}
</style>
<main>
<header><small>SEPÚLVEDA · EL PESO DEL AGUA</small><h1>El pavimento a ras de calle</h1></header>
<nav aria-label="Elegir encuadre">
<button id="izq" aria-label="Encuadre anterior">◀</button>
<select id="elegir" aria-label="Encuadre"></select>
<button id="der" aria-label="Encuadre siguiente">▶</button>
</nav>
<p id="estado" aria-live="polite"></p>
<div class="marco">
 <img id="despues" alt="AO4, pavimento con recorte local">
 <img id="antes" alt="AO3, pavimento original">
 <span id="regla"></span>
 <input id="corte" type="range" min="0" max="100" value="50" aria-label="Porcentaje visible de AO3" aria-describedby="ayuda">
</div>
<section class="opciones" aria-label="Modo de comparación">
<button id="a" aria-keyshortcuts="1">1 · AO3</button>
<button id="ambas" aria-keyshortcuts="2">2 · Dividir</button>
<button id="b" aria-keyshortcuts="3">3 · AO4</button>
</section>
<div class="datos" aria-live="polite">
<span>Media RGB <b id="media"></b></span><span>Percentil 99 <b id="p99"></b></span>
<span>Máximo <b id="pico"></b></span><span>Píxeles por encima de 8 <b id="sobre"></b></span>
</div>
<p id="ayuda">Desliza sobre la imagen o usa las flechas con la barra enfocada. A la izquierda se ve AO3 y a la derecha AO4. Las teclas 1, 2 y 3 cambian el modo de comparación.</p>
<p>Se muestran los JPEG del juego con el mismo encuadre, sol y paso de simulación. Las medidas proceden del color original a 960 × 540 antes de comprimir. Escala de 0 a 255. La media incluye los tres canales. Las demás medidas usan el mayor cambio absoluto de cada píxel.</p>
<p>Las distancias indican la proyección del personaje en el eje de la prueba. X e Y son metros locales respecto a E 437 250 y N 4 572 050 en ETRS89 UTM 30 N. Los materiales siguen en estudio.</p>
<p><a href="Diferencias.json">Valores por encuadre</a> · <a href="AO3.json">Cámaras AO3</a> · <a href="AO4.json">Cámaras AO4</a> · <a href="../LEEME.md">Método y límites</a></p>
</main>
<script>
const lista=@@LISTA@@
const el=id=>document.getElementById(id),sel=el('elegir'),c=el('corte')
const nf=(n,d)=>n.toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d})
for(const f of lista)sel.add(new Option(f.id.slice(0,2)+' · '+f.nombre,f.id))
function cambio(){
 const f=lista[sel.selectedIndex]
 el('antes').src='AO3_'+f.id+'.jpg'
 el('despues').src='AO4_'+f.id+'.jpg'
 el('estado').textContent=nf(f.t,2)+' s  ·  '+(f.s?'Subida':'Eje principal')+' '+nf(f.pk,1)+' m  ·  X '+nf(f.x,2)+'  Y '+nf(f.y,2)+(f.igual?'  ·  Color idéntico':'')
 for(const k of ['media','p99','pico','sobre'])el(k).textContent=nf(f[k],k==='media'?4:0)
}
function ver(valor){
 c.value=valor
 c.parentNode.style.setProperty('--corte',valor+'%')
 el('regla').hidden=valor===0||valor===100
 for(const k of ['a','b','ambas'])el(k).setAttribute('aria-pressed',k===(valor===100?'a':valor===0?'b':'ambas'))
}
function pasar(s){sel.selectedIndex=(sel.selectedIndex+s+lista.length)%lista.length;cambio()}
sel.onchange=cambio
el('izq').onclick=()=>pasar(-1)
el('der').onclick=()=>pasar(1)
el('a').onclick=()=>ver(100)
el('b').onclick=()=>ver(0)
el('ambas').onclick=()=>ver(50)
c.oninput=()=>ver(+c.value)
document.addEventListener('keydown',e=>{
 if(e.target===sel||e.altKey||e.ctrlKey||e.metaKey)return
 if(['1','2','3'].includes(e.key)){ver(150-50*Number(e.key));e.preventDefault()}
})
cambio()
ver(50)
</script>
</html>"""
def comprobar():
 from playwright.sync_api import sync_playwright
 with sync_playwright()as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--disable-dev-shm-usage','--no-sandbox'])
  p=b.new_page(viewport={'width':1000,'height':920})
  errores=[]
  p.on('pageerror',lambda e:errores.append(str(e)))
  base='http://127.0.0.1:8397/'
  rutas={base+destino.name:('text/html; charset=utf-8',destino.read_bytes())}
  for k in cargar('Diferencias.json')['tomas']:
   for r in ('AO3','AO4'):
    archivo=D/(r+'_'+k+'.jpg')
    rutas[base+archivo.name]=('image/jpeg',archivo.read_bytes())
  def local(route):
   if route.request.url not in rutas:return route.abort()
   tipo,cuerpo=rutas[route.request.url]
   route.fulfill(status=200,content_type=tipo,body=cuerpo)
  p.route('**/*',local)
  p.goto(base+destino.name)
  for i in range(len(nombres)):
   assert p.locator('#elegir').input_value().startswith('%02d_'%(i+1))
   p.evaluate('()=>Promise.all(Array.from(document.images,im=>im.decode()))')
   assert p.evaluate('()=>Array.from(document.images).every(im=>im.naturalWidth===960&&im.naturalHeight===540)')
   p.locator('#der').click()
  p.locator('#izq').click()
  assert p.locator('#elegir').input_value().startswith('16_')
  for k,r in [('1','100'),('3','0'),('2','50')]:
   p.keyboard.press(k);assert p.locator('#corte').input_value()==r
   assert p.locator('#regla').is_visible()==(k=='2')
  p.locator('#corte').focus()
  p.keyboard.press('ArrowRight')
  assert p.locator('#corte').input_value()=='51'
  for width in [320,375,824,1400]:
   p.set_viewport_size({'width':width,'height':920})
   assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth')
   box=p.locator('#corte').bounding_box()
   p.mouse.click(box['x']+.27*box['width'],box['y']+.3*box['height'])
   assert abs(float(p.locator('#corte').input_value())-27)<2
  assert not errores,errores
  print('32 JPEG, 16 pares, 4 anchuras, cambio de encuadre, teclado y ratón verificados')
  b.close()
if __name__=='__main__':
 pagina=html.replace('@@LISTA@@',json.dumps(datos(),ensure_ascii=False,separators=(',',':')))
 if '--guardar'in sys.argv:destino.write_text(pagina)
 assert destino.read_text()==pagina
 if '--probar'in sys.argv:comprobar()
