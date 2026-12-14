"""Genera el contraste local de las dos lecturas. Las ortos se abren desde Arte."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
datos=json.loads((D/'Medida.json').read_text())
plantilla=r'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Barbacana · Dos instantes del vuelo</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:26px clamp(12px,4vw,54px);max-width:1320px;background:#f1eee5;color:#193a3b;font-family:system-ui,sans-serif}main{display:grid;grid-template-columns:1fr 1fr;gap:24px}
h1,h2{font-family:Georgia,serif;font-weight:normal;line-height:1.1}h1{font-size:clamp(26px,4vw,46px);margin:8px 0 14px}h2{font-size:26px;margin:0 0 6px}header{font-size:12px;letter-spacing:.14em;font-weight:750;color:#805532}
p{line-height:1.5;font-size:15px;margin:.5em 0}small,footer{font-size:13px;line-height:1.5}footer{border-top:1px solid #bcb3a1;padding-top:10px;margin-top:20px}.controles,label{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.controles{border-block:1px solid #bcb3a1;justify-content:space-between;margin:18px 0;padding:13px 0}button{font:inherit;color:#193a3b;border:1px solid #193a3b;border-radius:4px;padding:7px 12px;background:transparent;cursor:pointer}button[aria-pressed=true]{background:#193a3b;color:white}input{accent-color:#0b6969;width:clamp(100px,16vw,180px)}output{font-weight:700;min-width:6em}
article{min-width:0}article>small{display:block;margin-bottom:10px}svg{display:block;width:100%;background:#19282b;border-radius:4px}svg text{font-family:system-ui,sans-serif;fill:#f3ebcd;font-size:13px}
.marca{font:600 19px Georgia,serif}.leyenda{display:flex;gap:.5em 1.4em;flex-wrap:wrap;font-size:13px;margin-bottom:18px}.leyenda i{display:inline-block;width:20px;height:4px;margin:0 6px 3px 1px}a{color:inherit}strong{font-weight:620}
@media(max-width:810px){main{grid-template-columns:1fr}.controles,label{gap:8px}button{font-size:14px}}
</style><header>SEPÚLVEDA &nbsp; · &nbsp; BARBACANA &nbsp; / &nbsp; 13 DE SEPTIEMBRE DE 2025</header>
<h1>¿Estaban aparcados?</h1><p>La nube recoge dos carrocerías en una sola pasada. Cada una aparece durante menos de 36 milisegundos. Cambia la velocidad supuesta hacia la plaza para ver cuánto variaría la caja que envuelve los retornos.</p>
<div class="controles"><div><button aria-pressed="true" data-foto="2025">Vuelo de 2025</button> <button aria-pressed="false" data-foto="2023">Julio de 2023</button> <button aria-pressed="false" data-foto="0">Sin foto</button></div>
<label>Hipótesis de marcha <input aria-label="Velocidad supuesta en kilómetros por hora" id="regla" type="range" min="0" max="30" step="5" value="0"><output for="regla" id="vel"></output></label></div>
<div class="leyenda"><span><i style="background:#be8130"></i>Retornos de 2025 y su envolvente</span><span><i style="background:#347d79"></i>Apoyo estimado del muro</span><span><i style="background:#ac9d88"></i>Eje de la calle</span><span>Plaza a la izquierda · Azogue a la derecha</span></div>
<main></main>
<p><strong>Lectura provisional.</strong> El vehículo A queda junto al borde. El B aparece más cerca del eje, en una posición compatible con circulación. El intervalo de tiempo permite varias longitudes plausibles en ambos casos. La imagen de julio de 2023 muestra el pavimento libre en esos mismos puntos. La capa de vehículos de 2023 se mantiene intacta.</p>
<footer>Los puntos se conservan al cambiar de fondo. La distancia PK empieza en el primer vértice de la calle de la Barbacana. El borde se estimó con puntos bajos de la nube y tiene incertidumbre allí donde el vehículo oculta el suelo. La imagen expedita de 2025 puede estar desplazada.<br>
Obra derivada de LiDAR PNOA, ortoimágenes IGN y SCNE, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0 scne.es</a>. © Junta de Castilla y León, ITACyL. Eje © OpenStreetMap contributors, ODbL 1.0. <a href="Medida.json">Datos</a> · <a href="../LEEME.md">Método</a></footer>
<script>const d=@@FICHA@@,raiz=document.querySelector('main'),r=document.getElementById('regla'),vel=document.getElementById('vel')
let anio='2025'
const f=(a,n=2)=>a.toFixed(n).replace('.',',')
const fotos={'2025':'Subida/PNOA_expedita_2025.jpg','2023':'Referencias/IGN/PNOA_2023_07_25cm.jpg'}
function ficha(v){
 const k=+r.value/5,q=v.hipotesis[k],u=v.caja_de_retornos.centro_uw[0],T=d.T,N=d.N,O=d.O
 const X=a=>280+66*(a-u),Y=a=>22-66*a,H=h=>503-54*h
 const tab=(b)=>b.map(([a,y])=>X(a)+','+Y(y)).join(' ')
 const map=a=>(-225-O[0])*a[0]+(225-O[1])*a[1]
 const matriz=[16.5*T[0],-16.5*N[0],-16.5*T[1],16.5*N[1],X(map(T)),Y(map(N))].join(' ')
 const foto=anio==='0'?'':'<image href="../../../../Arte/'+fotos[anio]+'" width="1800" height="1800" opacity=".89" transform="matrix('+matriz+')"/>'
 const linea=(pts,color,dash='')=>'<polyline points="'+tab(pts)+'" fill="none" stroke="'+color+'" stroke-width="2.1" stroke-dasharray="'+dash+'"/>'
 const texto=(x,y,t)=>'<text x="'+x+'" y="'+y+'">'+t+'</text>'
 const media=v.puntos.reduce((r,a)=>r+a[3],0)/v.n
 let planta='',perfil=''
 for(const [e,w,h,t] of v.puntos){
  const x=X(e+(t-media)*q.kmh/3600)
  const punto=y=>'<circle cx="'+x+'" cy="'+y+'" r="3.55" fill="#ffc768" stroke="#4d2a0e" stroke-width="1.1"/>'
  planta+=punto(Y(w));perfil+=punto(H(h))
 }
 const rec='<polygon stroke="#ffcb72" stroke-width="2.2" fill="#ffd56d" fill-opacity=".08" points="'+tab(q.esquinas_uw)+'"/>'
 const sup='<svg role="img" aria-label="Planta y perfil del vehículo '+v.id+'" viewBox="0 0 560 540">'+foto+linea(d.u_w.pie,'#70e6dd')+linea(d.u_w.eje,'#f0e1ba','8 6')+rec+planta
 const dibujo=sup+'<rect x="0" y="339" width="560" height="201" fill="#19282b"/><path d="M20 360h66" stroke="#ffefc8" stroke-width="3"/>'+texto(94,364,'1 m')+texto(245,364,anio==='0'?'Solo puntos de 2025':'Puntos de 2025 · Fondo de '+anio)+'<path d="M70 395H534 M70 449H534 M70 503H534" stroke="#526561"/>'+texto(24,400,'2 m')+texto(24,454,'1 m')+texto(24,508,'0 m')+perfil+texto(147,528,'Altura de los retornos sobre el firme local')+'</svg>'
 return '<article><h2>'+v.id+' · PK '+f(v.s_y_v_suavizados[0])+' m</h2><small>'+v.n+' retornos en '+f(v.duracion_s*1000,1)+' ms · altura máxima '+f(v.h_max)+' m</small>'+dibujo+'<p class="marca">'+f(q.largo)+' × '+f(q.ancho)+' m</p><p>Desplazamiento supuesto en el barrido de '+f(q.desplazamiento_entre_extremos*100,1)+' cm. La anchura y la longitud reflejan los puntos que devolvieron señal. Pueden faltar los extremos.</p></article>'
}
function ver(){
 vel.textContent=r.value+' km/h'
 for(const b of document.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.foto===anio))
 raiz.innerHTML=d.vehiculos.map(ficha).join('')
}
r.oninput=ver
for(const b of document.querySelectorAll('button'))b.onclick=()=>{anio=b.dataset.foto;ver()}
ver()</script></html>'''
(D/'Contraste.html').write_text(plantilla.replace('@@FICHA@@',json.dumps(datos,ensure_ascii=False,separators=(',',':'))))
