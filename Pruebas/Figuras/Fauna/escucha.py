"""Visor offline de las dos mezclas. La escala de cada gráfico es independiente."""
from pathlib import Path
import json,wave
import numpy as np
d=Path(__file__).resolve().parent
resultados=json.loads((d/'ensayo.json').read_text(encoding='utf8'))
eventos=resultados['casos']['voces']['eventos']
nombres=['Cargar S1','Cargar S2','Descargar S1','Tomar el ramal','Oveja 1','Oveja 2','Oveja 3']
def forma(archivo):
    with wave.open(str(d/archivo),'rb') as f:
        assert f.getframerate()==24000 and f.getsampwidth()==2 and f.getnchannels()==2
        a=np.abs(np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float))
    picos=np.max(a.reshape(480,-1),axis=1)
    h=np.minimum(39,44*picos/np.max(picos))
    return ' '.join(f'M{i*2+1} {40-v:.1f}v{2*v:.1f}' for i,v in enumerate(h))
text='''<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fauna · Ensayo de escucha · Sepúlveda</title>
<style>
*{box-sizing:border-box}
body{margin:0 auto;max-width:980px;padding:clamp(20px,5vw,56px);background:#121d21;color:#f5efdf;font:16px/1.49 system-ui,sans-serif}
header{display:flex;justify-content:space-between;align-items:center;color:#e8bc78;font-size:.81rem;letter-spacing:.13em;text-transform:uppercase}
h1{font:400 clamp(36px,6.6vw,67px)/1.07 Georgia,serif;margin:1.55rem 0 .75rem}
p{max-width:70ch;color:#bdcaca;margin:.65rem 0}
nav{display:flex;gap:.45rem;flex-wrap:wrap;margin:1.7rem 0 1.15rem;align-items:center}
button{color:#f5efdf;border:1px solid #536465;background:#203036;cursor:pointer;font:inherit;border-radius:4px;padding:.54rem .9rem;text-align:left}
button[aria-pressed=true], button:hover{background:#e8bc78;color:#162227;border-color:#e8bc78}
button:focus-visible{outline:2px solid #f4ede0;outline-offset:3px}
nav span{margin-left:auto;font-variant-numeric:tabular-nums;color:#e8bc78}
#ondas{position:relative;margin:0 0 .7rem;border-top:1px solid #506062;border-bottom:1px solid #506062}
svg{display:block;width:100%;height:100px}
path{fill:none;stroke:#9db7a5;stroke-width:1.4}
#aguja{position:absolute;height:100%;width:2px;left:0;top:0;background:#f7d290}
audio{display:block;width:100%;height:42px}
h2{font:400 1.45rem Georgia,serif;margin:1.7rem 0 .8rem}
#pasos{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(158px,100%),1fr));gap:.54rem}
#pasos button{font-size:.96rem;display:grid;gap:.18rem}
#pasos button.activo{border-color:#e9bd7a;box-shadow:inset 3px 0 #e9bd7a}
#pasos small{font-variant-numeric:tabular-nums;opacity:.73;font-size:.8rem}
footer{padding-top:1rem;margin-top:1.25rem;border-top:1px solid #526568;font-size:.86rem}
a{color:#ecc384}
[hidden]{display:none}
</style>
<body><header><span>Sepúlveda · Los dos sacos</span><span>Sonido</span></header>
<h1>La mula y las tres ovejas</h1>
<p>Escucha las voces solas o con el ambiente del juego. Empieza con el volumen bajo. La mezcla incluye viento, esquilas y música, y suena más fuerte.</p>
<nav><button data-pista="0" aria-pressed="true">Voces solas</button><button data-pista="1" aria-pressed="false">Con el ambiente</button><span id="tiempo">0,0 / 18 s</span></nav>
<div id="ondas">
'''
for i,n in enumerate(['Voces.wav','Mezcla.wav']):
    text+='<svg aria-hidden="true" viewBox="0 0 960 80" preserveAspectRatio="none"'+(' hidden' if i else '')+'><path d="'+forma(n)+'"/></svg>\n'
text+='''<div id="aguja"></div></div>
<audio id="voz" controls preload="metadata" src="Voces.wav"></audio>
<audio id="ambiente" controls preload="metadata" src="Mezcla.wav" hidden></audio>
<h2>Ir al instante de la acción</h2>
<div id="pasos">
'''
for n,v in zip(nombres,eventos,strict=True):
    t=f"{v['inicio']:.2f}".replace('.',',')
    text+=f"""<button data-inicio="{v['inicio']:.5f}" data-fin="{v['fin']:.5f}"><small>{t} s</small>{n}</button>\n"""
text+='''</div>
<footer><p>Montaje de 18 segundos con saltos entre el corral, el puesto y la Subida El Salvador. La altura de cada gráfica se ajusta al pico de su propia pista. Ninguna voz procede de una grabación externa.</p>
<a href="Voces.wav">Voces WAV</a> · <a href="Mezcla.wav">Mezcla WAV</a> · <a href="ensayo.json">Mediciones</a> · <a href="LEEME.md">Método</a></footer>
<script>
const pistas=[...document.querySelectorAll('audio')],ondas=[...document.querySelectorAll('svg')],modos=[...document.querySelectorAll('[data-pista]')],botones=[...document.querySelectorAll('[data-inicio]')]
let elegida=0
function actualizar(){
 const t=pistas[elegida].currentTime
 document.querySelector('#aguja').style.left=Math.min(100,t*100/18)+'%'
 document.querySelector('#tiempo').textContent=t.toFixed(1).replace('.',',')+' / 18 s'
 for(const b of botones)b.classList.toggle('activo',t>=+b.dataset.inicio-.13&&t<+b.dataset.fin+.08)
}
for(const a of pistas){a.volume=.55;a.ontimeupdate=actualizar;a.onseeked=actualizar}
for(const b of modos)b.onclick=()=>{
 const id=+b.dataset.pista
 if(id===elegida)return
 const prev=pistas[elegida],t=prev.currentTime,seguir=!prev.paused
 prev.pause();elegida=id
 for(let i=0;i<2;i++){
   modos[i].setAttribute('aria-pressed',String(i===id))
   ondas[i].toggleAttribute('hidden',i!==id);pistas[i].hidden=i!==id
 }
 const a=pistas[id]
 a.currentTime=t;a.volume=prev.volume;a.muted=prev.muted
 if(seguir)a.play()
 actualizar()
}
for(const b of botones)b.onclick=()=>{
 const a=pistas[elegida]
 a.currentTime=+b.dataset.inicio-.18;a.play()
}
</script></body></html>'''
(d/'Escucha.html').write_text(text,encoding='utf8')
