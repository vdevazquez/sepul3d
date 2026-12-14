"""Visor sin red de dos revisiones de la cámara sobre una misma trayectoria."""
from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
def leer(n):
    return json.loads((d/n/'datos.json').read_text(encoding='utf8'))
a,b=leer('Control'),leer('Partida')
assert a['partida']==b['partida']
assert a['archivo']!=b['archivo']
fichas={
    'ida_690':'Ida · Entrada bajo el dintel',
    'ida_791':'Ida · El saco junto a la jamba',
    'ida_834':'Ida · Giro a la salida',
    'vuelta_311':'Vuelta · De frente al vano',
    'vuelta_483':'Vuelta · Cambio de hombro',
    'vuelta_588':'Vuelta · Los dos pasan bajo el arco',
    'vuelta_656':'Vuelta · El costado de la mula',
    'suave_496':'Vuelta · Con movimiento reducido',
    'retomar_750':'Ida · Recuperar el ramal',
    'reunir_750':'Vuelta · Recuperar el ramal'
}
lista=[]
for antiguo,actual in zip(a['casos'],b['casos'],strict=True):
    assert antiguo['nombre']==actual['nombre']
    for par in zip(antiguo['fotos'],actual['fotos'],strict=True):
        x,y=par
        assert x['imagen']==y['imagen'] and x['i']==y['i']
        assert abs(x['m']-y['m'])<1e-5 and abs(x['p']-y['p'])<1e-5
        clave=Path(x['imagen']).stem
        for carpeta,foto in zip(['Control','Partida'],par):
            ruta=carpeta+'/'+foto['imagen']
            assert foto['sha256']==hashlib.sha256((d/ruta).read_bytes()).hexdigest()
            foto['src']=ruta
        lista.append(dict(titulo=fichas[clave],par=par))
assert len(lista)==len(fichas)
plantilla="""<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sepúlveda · El segundo saco en el Azogue</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#eae5d7;background:#132322;font:16px/1.45 system-ui,sans-serif}
main{width:min(96vw,1376px);margin:0 auto;padding:16px 0}
header,nav,footer,.linea,.acciones,aside{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
header,.linea,footer,aside{justify-content:space-between}
header{margin-bottom:13px}h1{font:500 clamp(22px,2.1vw,32px) Georgia,serif;margin:3px 0}
small,footer,aside{font-size:13px;color:#c0cbc1}header small{color:#ebb868;text-transform:uppercase;letter-spacing:.13em}
a{color:#f4c985;text-decoration:underline;text-underline-offset:3px}
button,select{color:#dbe4db;cursor:pointer;background:#243634;border:1px solid #4d645e;border-radius:4px;padding:.47rem .73rem;font:inherit;font-size:14px}
button:focus-visible,a:focus-visible,select:focus-visible{outline:2px solid #fcd07e;outline-offset:3px}
button:hover{border-color:#f0c47e}button[aria-pressed=true]{background:#e8bc78;color:#1b2826;border-color:transparent}
select{max-width:100%;height:39px}
section{display:grid;grid-template-columns:1fr 1fr;gap:9px}
section.unica{width:min(100%,112vh);margin:auto;grid-template-columns:1fr}
section.unica article:first-child,section.unica.antes article:last-child{display:none}
section.unica.antes article:first-child{display:block}
figure{margin:0;background:#0a1010;position:relative;overflow:hidden}
img{display:block;width:100%;height:auto;aspect-ratio:16/9}
figcaption{position:absolute;inset:auto 0 0 0;padding:16px 13px 10px;background:linear-gradient(transparent,#071a1ac7);font-size:12px}
h2{display:flex;align-items:center;justify-content:space-between;gap:8px;font:500 clamp(18px,2.1vw,25px) Georgia,serif;color:#fed391;margin:9px 0}
article+article h2{color:#80e2c6}
i{position:absolute;width:3.1%;aspect-ratio:1;transform:translate(-50%,-50%);border:2px solid #fac762;box-shadow:0 0 0 1px #0e2829,0 0 0 1px #16302a inset;border-radius:50%;display:none}
i+i{border-color:#74e9c9}
.marca i{display:block}
.linea{margin:12px 0 18px;font-size:14px}
aside{padding:10px 0 0;border-top:1px solid #57746b}
footer{padding:7px 0 0}
@media (max-width:880px){section{grid-template-columns:1fr}header,.linea{gap:12px}nav{width:100%}select{font-size:13px;flex:1;min-width:0}button{padding:.44rem .56rem}main{width:94vw}figcaption{font-size:11px}}
</style>
<main>
<header><div><small>Sepúlveda &nbsp;/&nbsp; El peso del agua</small><h1>El segundo saco en el Azogue</h1></div>
<nav><button id="menos" aria-label="Toma anterior">←</button><select id="foto" aria-label="Toma"></select><button id="mas" aria-label="Toma siguiente">→</button></nav>
</header>
<section id="panel">
<article><h2>Antes <small></small></h2><figure><img alt=""><i></i><i></i><figcaption></figcaption></figure></article>
<article><h2>Revisión <small></small></h2><figure><img alt=""><i></i><i></i><figcaption></figcaption></figure></article>
</section>
<div class="linea"><div id="pk"></div><div class="acciones"><button id="doble" aria-pressed="true">Las dos</button><button id="previa">Antes</button><button id="actual">Revisión</button><button id="puntos" aria-pressed="false">Marcar cabeza y torso</button></div></div>
<aside><span>En ambas vistas, la misma posición y el mismo instante. Los círculos señalan las proyecciones de los testigos de Elvira.</span><a href="Planta.svg">Ver la planta del paso</a></aside>
<footer><span>La abertura y las jambas son provisionales. Las distancias siguen el eje de ensayo.</span><span>Flechas para cambiar de toma · Espacio para alternar</span></footer>
</main>
<script>
const fichas=DATOS,$=k=>document.getElementById(k),panel=$('panel'),foto=$('foto'),metros=n=>n.toFixed(2).replace('.',',');
fichas.forEach(({titulo},i)=>foto.add(new Option(String(i+1).padStart(2,'0')+' · '+titulo,i)));
function ver(i){
 const n=(i+fichas.length)%fichas.length,datos=fichas[n];foto.selectedIndex=n;
 const [v]=datos.par;
 $('pk').textContent='Elvira en '+metros(v.p)+' m · Mula en '+metros(v.m)+' m · Cuadro '+v.i;
 document.querySelectorAll('article').forEach((a,k)=>{
  const t=datos.par[k],img=a.querySelector('img');
  img.alt=(k?'Revisión. ':'Control previo. ')+datos.titulo;img.src=t.src;
  a.querySelector('small').textContent=t.mula?'Mula en escena':'Mula retirada por proximidad';
  a.querySelector('figcaption').textContent='Cámara a cota local '+metros(t.camara[1])+' m';
  a.querySelectorAll('i').forEach((o,j)=>{
   const [x,y]=j?t.torso:t.cabeza;
   o.style.left=(x/12.8)+'%';o.style.top=(y/7.2)+'%';
  });
 });
}
function modo(m){
 panel.classList.toggle('unica',m!==0);panel.classList.toggle('antes',m===1);
 ['doble','previa','actual'].forEach((k,i)=>$(k).setAttribute('aria-pressed',i===m));
}
$('menos').onclick=()=>ver(foto.selectedIndex-1);$('mas').onclick=()=>ver(foto.selectedIndex+1);
foto.onchange=()=>ver(foto.selectedIndex);
$('doble').onclick=()=>modo(0);$('previa').onclick=()=>modo(1);$('actual').onclick=()=>modo(2);
$('puntos').onclick=()=> $('puntos').setAttribute('aria-pressed',panel.classList.toggle('marca'));
document.addEventListener('keydown',e=>{
 if(e.target===foto||e.altKey||e.ctrlKey||e.metaKey)return;
 if(e.code==='Space'&&e.target.tagName!=='BUTTON'){modo(panel.classList.contains('antes')?2:1);e.preventDefault()}
 if(e.code==='ArrowRight')ver(foto.selectedIndex+1);
 if(e.code==='ArrowLeft')ver(foto.selectedIndex-1);
});
ver(3);modo(0);
</script>
</html>"""
(d/'Comparar.html').write_text(plantilla.replace('DATOS',json.dumps(lista,ensure_ascii=False,separators=(',',':'))),encoding='utf-8')
