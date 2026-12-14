// Visor autónomo opcional. Se incluyen únicamente las vistas sintéticas y los puntos de medida.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
const dir=resolve(process.argv[2]||dirname(fileURLToPath(import.meta.url)))
const aut=process.argv[3]
const leer=n=>readFileSync(resolve(dir,n))
const vistas=JSON.parse(leer('Vistas/Miradas.json'))
const cot=JSON.parse(leer('Cotejo.json'))
const v={}
for(const toma of vistas){
 const n=toma.vista+'_'+toma.modo+'.jpg',f=leer('Vistas/'+n)
 if(createHash('sha256').update(f).digest('hex')!==toma.sha256)throw Error('Captura distinta de la prueba '+n)
 v[n]=aut?'data:image/jpeg;base64,'+f.toString('base64'):'Vistas/'+n
}
const {contorno,testas,barrotes}=cot.marcas_px
const puntos=(lista,color)=>lista.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="4.3" fill="'+color+'" stroke="#2d2018" stroke-width="1.5"/>').join('')
const ayuda='<polygon fill="none" stroke="#fff9cd" stroke-width="1.4" points="'+cot.ajuste_condicionado.esquinas_px.join(' ')+'"/>'+
 puntos(contorno.flat(),'#ffdd72')+puntos(testas,'#d7ffec')+puntos(barrotes,'#93e7ff')
const html=`<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sepúlveda · Bajo el soportal del 18</title>
<style>
*{box-sizing:border-box}
html{background:#192520;color:#f6eddc;font:16px/1.53 system-ui,sans-serif;color-scheme:dark}
body{max-width:1080px;margin:auto;padding:clamp(12px,3vw,30px)}
header{display:flex;align-items:center;justify-content:space-between;font-size:.81rem;letter-spacing:.08em;text-transform:uppercase;color:#cebb97}
h1{font:normal clamp(1.95rem,6vw,3rem)/1.07 Georgia,serif;margin:1.1rem 0 .45rem}
p{margin:.65rem 0;max-width:75ch}strong{color:#fff3ce}
nav{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:15px 0}
button{font-weight:550;font-size:.9rem;min-height:44px;background:transparent;color:inherit;border:1px solid #aeac936b;border-radius:4px;padding:.5rem .76rem;cursor:pointer}
button[aria-pressed=true]{color:#10231b;background:#ebd6a8}
#caja.retrato{max-width:600px;margin:auto}
figure{position:relative;margin:0;aspect-ratio:1024/640;background:#152019;border:1px solid #ac9467;overflow:hidden;--pct:26%}
.retrato figure{aspect-ratio:600/711}
figure img,figure svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;user-select:none}
#antes{clip-path:inset(0 calc(100% - var(--pct)) 0 0)}
#barra{position:absolute;inset:0 auto 0 var(--pct);width:2px;background:#fff2cf;box-shadow:0 0 7px #121913aa;pointer-events:none}
#barra:after{content:"↔";position:absolute;left:1px;top:50%;transform:translate(-50%,-50%);display:grid;place-items:center;width:34px;height:34px;border-radius:50%;color:#142420;background:#ffedc8;font-size:1.3rem}
#caja[data-unica] #barra{display:none}
input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize}
figure:focus-within{outline:2px solid #fff;outline-offset:3px}
.doble{display:flex;justify-content:space-between;align-items:baseline;gap:10px;font-size:.86rem;color:#decca8;margin:.5rem 0}
small{color:#c6c8b9;display:block;max-width:88ch}
hr{border:0;border-bottom:1px solid #aeb8a841;margin:1.35rem 0}
#guia{background:#23372e;padding:.6rem 1rem;margin:.5rem 0;font-size:.92rem}
[hidden]{display:none!important}
a{color:#f4dfb4}
@media(max-width:440px){button{padding:.37rem .53rem;font-size:.87rem}header{font-size:.68rem}.doble{font-size:.75rem}}
</style>
<header><span>Sepúlveda · El peso del agua</span><span>España 18</span></header>
<main><h1>Bajo el soportal del 18</h1>
<p>Desde la plaza, busca el escaparate de la derecha, junto al número 19. Arrastra la línea para ver qué ha cambiado en el modelo.</p>
<nav aria-label="Punto de vista"><button data-v="Galeria">Por la galería</button><button data-v="Boca">Desde fuera</button><button data-v="Ajuste">De cerca</button></nav>
<section id="caja" aria-label="Comparador de Blender">
<div class="doble"><span>Antes · Paño liso</span><span>Ahora · Escaparate en estudio</span></div>
<figure><img id="ahora" alt="Carpintería de madera con cierre metálico, vigas vistas y suelo de lajas"><img id="antes" alt="Versión anterior con el frente inferior sin aberturas">
<svg id="hitos" viewBox="0 0 600 711" aria-hidden="true" hidden>@@HITOS@@</svg>
<div id="barra"></div><input id="p" aria-label="Porcentaje visible del estado anterior" type="range" min="0" max="100" step="1" value="26"></figure>
<nav aria-label="Comparación"><button data-p="100">Antes</button><button data-p="50">Mitad</button><button data-p="0">Ahora</button><button id="marcas" aria-pressed="false">Medidas</button></nav>
<p id="guia" hidden><span style="color:#ffdd72">● 26 marcas del marco</span> · <span style="color:#d7ffec">● 7 vigas</span> · <span style="color:#93e7ff">● 12 barrotes</span><br>Los puntos proceden de una foto publicada en junio de 2026. La línea clara une las cuatro esquinas del rectángulo calculado.</p>
</section>
<p id="lectura" aria-live="polite"></p>
<hr><p><strong>Una escala provisional.</strong> El escaparate del ensayo mide 2,90 × 2,50 m. El reflejo de la esquina de enfrente sitúa el local hacia el 19. Falta medir el vano y nivelar el umbral sobre el terreno.</p>
<small>Ambas vistas son renders de Blender con la misma luz de prueba. Se han omitido carteles, reflejos identificables y detalles del entorno. Las lajas y el segundo tramo del cierre están en estudio. El material de las lajas pertenece a la escena de prueba en Blender.<br><br>Información obtenida de la web de la Asociación Cultural «Arco de la Villa» de Sepúlveda. El Pregonero de Sepúlveda, <a href="https://elpregonerodesepulveda.es/index.php/92-noticias/11045-se-alquila-un-local-comercial-en-plena-plaza-de-espana-de-sepulveda" rel="noreferrer">artículo del 17/06/2026</a>. Consulta del 14/12/2026.<br><br>Geometría derivada de la Dirección General del Catastro, INSPIRE Buildings 40227, edición del 21/08/2026. Interpretación de proyecto sin carácter oficial. Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es.<br>Referencia del alzado superior de Luis Rogelio HM, <a href="https://commons.wikimedia.org/wiki/File:Sepulveda_-_037_(31411256005).jpg" rel="noreferrer">Sepulveda - 037</a>, 30/08/2009, <a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noreferrer">CC BY-SA 4.0</a>. Las vistas no incluyen fotografías.</small>
</main><script>
const fotos=@@VISTAS@@
const texto={Galeria:"Por encima del cierre asoman las viguetas. El pilar del 19 queda a la derecha.",Boca:"La toma abarca la boca occidental. El resto de la planta baja aún carece de datos suficientes para restituir sus aberturas.",Ajuste:"Esta cámara repite el encuadre del anuncio. Activa Medidas para superponer las referencias extraídas de la fotografía."}
const $=id=>document.getElementById(id)
let vista='Galeria',mostrar=false
function mover(n){
 $('p').value=n
 document.querySelector('figure').style.setProperty('--pct',n+'%')
 $('caja').toggleAttribute('data-unica',Number(n)===0||Number(n)===100)
 for(const b of document.querySelectorAll('[data-p]'))b.setAttribute('aria-pressed',b.dataset.p==n)
}
function actualizar(){
 for(const b of document.querySelectorAll('[data-v]'))b.setAttribute('aria-pressed',b.dataset.v===vista)
 $('caja').classList.toggle('retrato',vista==='Ajuste')
 $('marcas').setAttribute('aria-pressed',mostrar)
 $('hitos').toggleAttribute('hidden',!mostrar)
 $('guia').hidden=!mostrar
 $('lectura').textContent=texto[vista]
 $('antes').src=fotos[vista+'_A.jpg']
 $('ahora').src=fotos[vista+'_B.jpg']
}
for(const b of document.querySelectorAll('[data-v]'))b.onclick=()=>{vista=b.dataset.v;mostrar=false;actualizar()}
for(const b of document.querySelectorAll('[data-p]'))b.onclick=()=>mover(b.dataset.p)
$('marcas').onclick=()=>{vista='Ajuste';mostrar=!mostrar;if(mostrar)mover(0);actualizar()}
$('p').oninput=()=>mover($('p').value)
mover(26);actualizar()
</script></html>
`.replace('@@HITOS@@',ayuda).replace('@@VISTAS@@',JSON.stringify(v))
const archivo=aut?resolve(aut):resolve(dir,'Comparar.html')
writeFileSync(archivo,html)
console.log(archivo,Buffer.byteLength(html))
