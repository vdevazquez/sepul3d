"""Empareja recortes de las dos ortofotografías locales a escala común."""
import json
from pathlib import Path
d=Path(__file__).resolve().parent
r=d.parents[2]
fotos=[r/'Arte/Referencias/IGN/PNOA_2023_07_25cm.jpg',r/'Arte/Subida/PNOA_expedita_2025.jpg']
for p in fotos:assert p.is_file() and list(map(float,p.with_suffix('.jgw').read_text().split()))==[.25,0,0,-.25,437025.125,4572274.875]
objs=json.loads((r/'Arte/Geometria/objetos_pnoa.json').read_text())
valores={o['id']:o for o in json.loads((d/'contraste.json').read_text())['objetos']}
html="""<!doctype html>
<html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sepúlveda · Alzados del vuelo</title>
<style>
*{box-sizing:border-box}
body{background:#152227;color:#f6efdb;max-width:1450px;margin:auto;padding:2vw 3vw 4rem;font:15px/1.45 system-ui,sans-serif}
h1{font:400 clamp(2rem,4vw,3.8rem)/1.08 Georgia,serif;margin:1rem 0}
p{max-width:89ch;color:#d7dfdc}
nav{display:flex;align-items:center;gap:1.2em;position:sticky;top:0;padding:1em 0;z-index:3;flex-wrap:wrap;background:#152227}
label{cursor:pointer}
input{accent-color:#efbb6c;vertical-align:middle}
button{color:#152227;background:#efbb6c;border:0;border-radius:.32em;cursor:pointer;font:inherit;padding:.45em .82em}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(345px,100%),1fr));gap:1.65rem}
main.ampliado{grid-template-columns:repeat(auto-fit,minmax(min(625px,100%),1fr))}
article{min-width:0;border-top:1px solid #72818b;padding-top:.45rem}
h2{display:flex;gap:.8em;align-items:baseline;margin:0;font:500 1.24rem Georgia,serif}
h2 small{color:#bed0b4;font:500 .9rem system-ui,sans-serif}
code{font:13px/1.5 ui-monospace,monospace;color:#d8d1c5}
h2 small.duda{color:#ffbe72}
.pareja{display:grid;grid-template-columns:1fr 1fr;gap:2px;margin:.45rem 0}
.foto{position:relative;overflow:hidden;aspect-ratio:1;background:#27353a}
img{position:absolute;height:auto;max-width:none;image-rendering:pixelated}
.foto span{position:absolute;top:.3rem;left:.3rem;background:#112126d8;color:#fcf4e3;padding:.18em .42em;font-size:.81rem}
.foto i{position:absolute;top:50%;left:50%;border:1.5px solid #ffdc7f;box-shadow:0 0 0 1px #13242e70}
.foto b{position:absolute;bottom:.4em;left:.5em;width:12.5%;display:block;text-align:center;border-bottom:3px solid #fff;color:#fff;text-shadow:0 0 2px #151515;font-size:.72rem;white-space:nowrap}
.ocultar .foto i{display:none}
.filtrar article:not(.pendiente){display:none}
footer{margin-top:2rem;color:#c4cac6;font-size:.86rem}
a{color:#f3be74}
@media print{body{background:white;color:black}nav{display:none}article{break-inside:avoid}code,p,footer,h2 small{color:#444}}
</style>
<body>
<h1>Sepúlveda entre dos vuelos</h1>
<p>El contorno de julio de 2023 se sitúa sobre las mismas coordenadas en ambos vuelos. Cada vista abarca 16 × 16 m con el norte arriba y una escala de 2 m. Los desplazamientos de la ortoimagen expedita de 2025 pueden alterar la posición aparente de las copas. El percentil 95 de los retornos filtrados estima la altura de vegetación sobre la cota central del terreno.</p>
<nav><label><input id="linea" type="checkbox" checked> Contorno de 2023</label>
<label><input id="dudas" type="checkbox"> Solo copas sin apoyo suficiente</label>
<button id="tam" type="button" aria-pressed="false">Ampliar</button>
<small>ETRS89 / UTM 30N · EPSG 25830 · 25 cm/px</small></nav>
<main>
"""
for o in objs:
    k=o['id'];v=valores[k];m=v['modelo'];pendiente=m.get('apoyo')==False
    razon='altura de diseño' if o['tipo']=='vehiculo' else ('provisional' if pendiente else 'p95 LiDAR')
    clase='pendiente' if pendiente else ''
    tono='duda' if pendiente else ''
    alto=f"{m['alto']:.2f}".replace('.',',')
    html+=f"""<article id="{k}" class="{clase}"><h2>{k}<small class="{tono}">{alto} m · {razon}</small></h2>
<code>E {v['este']:.2f} · N {v['norte']:.2f}</code><div class="pareja">"""
    for p,t in zip(fotos,['Jul 2023','Exp. 2025']):
        url='../../../'+p.relative_to(r).as_posix()
        estilo=f"width:{450/16*100}%;left:{50-(225+o['x'])*100/16}%;top:{50-(225-o['y'])*100/16}%"
        borde='50%' if o['tipo']=='copa' else '3%'
        marco=f"width:{o['ancho']*100/16}%;height:{o['largo']*100/16}%;border-radius:{borde};transform:translate(-50%,-50%) rotate({o['azimut']}deg)"
        html+=f"""<div class="foto"><img decoding="async" alt="Vista {t} de {k}" src="{url}" style="{estilo}"><i style="{marco}"></i><span>{t}</span><b>2 m</b></div>"""
    retornos=f" · {v['retornosFiltrados']} de {v['muestras']} retornos filtrados" if o['tipo']=='copa' else ''
    html+=f"""</div><code>{o['largo']} × {o['ancho']} m · {o['azimut']}°{retornos}</code></article>\n"""
html+="""</main>
<footer>IGN · Obra derivada de PNOA MA julio de 2023 y de PNOA LiDAR, ortoimágenes expeditas, tercera cobertura 2025, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> scne.es. LiDAR de 2025, Junta de Castilla y León · ITACyL. <a href="contraste.json">Mediciones</a> · <a href="LEEME.md">Método y límites</a>.</footer>
<script>
const caja=document.querySelector('main'),accion=document.querySelector('#tam');
document.querySelector('#linea').onchange=e=>caja.classList.toggle('ocultar',!e.target.checked);
document.querySelector('#dudas').onchange=e=>caja.classList.toggle('filtrar',e.target.checked);
accion.onclick=()=>{const grande=caja.classList.toggle('ampliado');accion.textContent=grande?'Reducir':'Ampliar';accion.setAttribute('aria-pressed',String(grande))};
</script></body></html>"""
(d/'Comparar.html').write_text(html,encoding='utf8')
