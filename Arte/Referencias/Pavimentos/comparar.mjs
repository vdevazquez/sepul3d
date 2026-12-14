// Visor autónomo opcional para móvil. Conserva solo las vistas sintéticas y los contadores.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
const dir=resolve(process.argv[2]||dirname(fileURLToPath(import.meta.url)))
const aut=process.argv[3]
const leer=n=>readFileSync(resolve(dir,n))
const m=JSON.parse(leer('WebGL.json'))
const fotos={}
for(const [n,p]of Object.entries(m.capturas)){
 const f=leer('Vistas/'+n)
 if(createHash('sha256').update(f).digest('hex')!==p.sha256)throw Error('Captura distinta de la prueba '+n)
 fotos[n]=aut?'data:image/jpeg;base64,'+f.toString('base64'):'Vistas/'+n
}
const html='<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sepúlveda · Plaza del Trigo</title>'+
'<style>*{box-sizing:border-box}html{background:#192520;color:#f6eddc;font:16px/1.5 system-ui,sans-serif;color-scheme:dark}body{max-width:1020px;margin:auto;padding:clamp(12px,3vw,30px)}header{display:flex;align-items:center;justify-content:space-between;font-size:.81rem;letter-spacing:.08em;text-transform:uppercase;color:#cebb97}h1{font:normal clamp(1.9rem,6vw,3rem)/1.07 Georgia,serif;margin:1.1rem 0 .45rem}p{margin:.65rem 0;max-width:78ch}nav{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin:15px 0}button{font-weight:550;font-size:.9rem;min-height:44px;background:transparent;color:inherit;border:1px solid #aeac936b;border-radius:4px;padding:.5rem .76rem;cursor:pointer}button[aria-pressed=true]{color:#10231b;background:#ebd6a8}figure{position:relative;margin:0;aspect-ratio:16/9;background:#152019;border:1px solid #ac9467;overflow:hidden;--pct:50%}figure img{position:absolute;inset:0;width:100%;height:auto;pointer-events:none;user-select:none}#antes{clip-path:inset(0 calc(100% - var(--pct)) 0 0)}#barra{position:absolute;inset:0 auto 0 var(--pct);width:2px;background:#fff2cf;box-shadow:0 0 7px #121913aa;pointer-events:none}#barra:after{content:"↔";position:absolute;left:1px;top:50%;transform:translate(-50%,-50%);display:grid;place-items:center;width:34px;height:34px;border-radius:50%;color:#142420;background:#ffedc8;font-size:1.3rem}input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize}figure:focus-within{outline:2px solid #fff;outline-offset:3px}.doble{display:flex;justify-content:space-between;align-items:baseline;gap:10px;font-size:.86rem;color:#decca8;margin:.5rem 0}small{color:#c6c8b9;display:block;max-width:88ch}hr{border:0;border-bottom:1px solid #aeb8a841;margin:1.35rem 0}strong{color:#fff3ce}@media(max-width:420px){button{padding:.37rem .53rem;font-size:.85rem}header{font-size:.69rem}.doble{font-size:.76rem}}</style>'+
'<header><span>Sepúlveda · El peso del agua</span><span>T02</span></header><main><h1>Ante la Cárcel del Trigo</h1><p>Arrastra la línea para comparar los pavimentos desde el mismo punto de vista.</p>'+
'<nav id="puntos" aria-label="Punto de vista"><button data-v="Plaza">Plaza</button><button data-v="Piedra">A pie</button><button data-v="Puerta">Portal</button></nav>'+
'<div class="doble"><span>Antes · Losa repetida</span><span id="nivel">Ahora · 2048 px</span></div>'+
'<figure><img id="ahora" alt="Nuevo despiece de losas y paños de piedra menuda"><img id="antes" alt="Versión anterior con losas de textura repetida"><div id="barra"></div><input id="p" aria-label="Porcentaje visible del estado anterior" type="range" min="0" max="100" step="1" value="50"></figure>'+
'<nav id="opciones" aria-label="Comparación"><button data-p="100">Antes</button><button data-p="50">Mitad</button><button data-p="0">Ahora</button><button id="lite" aria-pressed="false">1024 px</button></nav>'+
'<p id="lectura" aria-live="polite"></p><hr><p><strong>La rasante se conserva.</strong> Las dos versiones usan los mismos 1.313 triángulos. La franja junto a la calle mide unos 1,90 m en esta interpretación.</p>'+
'<small>Vistas de prueba generadas con Three.js a 960 × 540. El estudio aísla los cambios del pavimento y omite los personajes, el tráfico y el paisaje lejano. Orientación y escala aproximadas con fotos de 2016 y una vista publicada en 2026. La extensión del dibujo bajo las zonas ocultas, los colores y las juntas requieren comprobación sobre el terreno.</small></main>'+
'<script>const fotos='+JSON.stringify(fotos)+';'+
'const textos={Plaza:"Las hileras junto a la calzada siguen la vuelta de la plaza.",Piedra:"Fíjate en el cambio de tamaño entre las losas de las fajas y las piedras del recuadro.",Puerta:"El despiece continúa hacia el portal. El encuentro con el umbral está pendiente de comprobación."};'+
'const $=id=>document.getElementById(id);let cam="Plaza",modo="B";const p=$("p");'+
'function mover(n){p.value=n;document.querySelector("figure").style.setProperty("--pct",n+"%");for(const b of document.querySelectorAll("[data-p]"))b.setAttribute("aria-pressed",b.dataset.p==n)}'+
'function actualizar(){for(const b of document.querySelectorAll("[data-v]"))b.setAttribute("aria-pressed",b.dataset.v===cam);$("lite").setAttribute("aria-pressed",modo==="L");$("nivel").textContent=modo==="B"?"Ahora · 2048 px":"Ahora · 1024 px";$("lectura").textContent=textos[cam];$("antes").src=fotos[cam+"_A.jpg"];$("ahora").src=fotos[cam+"_"+modo+".jpg"]}'+
'for(const b of document.querySelectorAll("[data-v]"))b.onclick=()=>{cam=b.dataset.v;actualizar()};for(const b of document.querySelectorAll("[data-p]"))b.onclick=()=>mover(b.dataset.p);$("lite").onclick=()=>{modo=modo==="B"?"L":"B";actualizar()};p.oninput=()=>mover(p.value);mover(50);actualizar();</script></html>'
const archivo=aut?resolve(aut):resolve(dir,'Comparar.html')
writeFileSync(archivo,html)
console.log(archivo,Buffer.byteLength(html))
