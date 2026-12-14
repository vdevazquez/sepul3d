"""Compone el álbum HTML sin replicar los JPEG ni requerir un servidor."""
import json,os
from pathlib import Path
D=Path(__file__).resolve().parent
carpeta=Path(os.environ.get('DESTINO',D/'Partida'))
titulos={
 'apoyo_anterior':'El último paso antes de invertir',
 'apoyo':'La huella que se deslizaba',
 'apoyo_posterior':'Sube la bota izquierda',
 'desnivel_giro':'El contacto durante el giro',
 'media_vuelta':'Cambio de pie en la cresta',
 'encuadre_giro':'La bota en el límite del cuadro',
 'recoger':'Un paso corto al frenar',
 'margen_subida':'Margen mínimo junto al Teatro',
 'arranque':'Primera cuesta',
 'desnivel_arranque':'Cruce entre dos caras del pavimento',
 'desnivel_subida':'Máxima separación del apoyo en la Subida',
 'cumbre':'Último repecho',
 'desembarco':'El giro frente a El Salvador',
 'descenso':'Empezar el descenso',
 'bajada':'Regreso al Teatro',
 'ramal':'La mula sigue a Elvira',
 'soltar':'Al soltar el ramal',
 'curva':'Bajada por Barbacana',
 'desnivel_azogue':'El firme al llegar al Azogue',
 'azogue':'Entrada por la puerta',
 'desnivel_ruta':'El apoyo dentro del paso',
 'encuadre_ruta':'Salida por el vano',
 'margen_ruta':'Margen mínimo tras la puerta',
 'grano_vista':'El trigo de la cubierta gastada',
 'grano_detalle':'El grano y las hebras de cáñamo',
 'grano_calle':'Seguir el rastro de la mula',
 'huellas_vista':'Dos raspones en el barro',
 'huellas_detalle':'La rueda corta una sola marca',
 'huellas_calle':'Reconocer las marcas al pasar'
}
leer=lambda f:json.loads(f.read_text(encoding='utf-8'))
series=[('teclas','Cambiar de sentido'),('subida','El Salvador'),('ruta','Camino del Azogue'),('pistas','Indicios')]
coleccion=[]
for clave,nombre in series:
    archivo=leer(carpeta/(clave+'.json'))
    grupo=[]
    for foto,registro in archivo['capturas'].items():
        assert (carpeta/(foto+'.jpg')).stat().st_size>10000
        ficha={'foto':foto,'nombre':titulos[foto]}
        if clave!='pistas':
            ficha.update({k:registro[k] for k in ['m','t','v','indice','pies']})
            ficha['antes']=None
            if foto in ('encuadre_giro','encuadre_ruta'):
                antes=leer(D/'Control/Encuadre'/(clave+'.json'))['capturas'][foto]
                assert antes['indice']==registro['indice']
                assert max(abs(p-q) for p,q in zip(antes['p'],registro['p']))<.0001
                ficha['antes']=antes['pies']
        else:
            ficha.update({k:registro[k]for k in ['triangulos','centro','vertices']})
            ficha['tipo']={'calle':'Seguimiento inclinado','vista':'Primera persona','detalle':'Cámara de inspección'}[foto.split('_')[-1]]
        grupo.append(ficha)
    coleccion.append({'id':clave,'titulo':nombre,'fotos':grupo})
assert len(titulos)==sum(len(g['fotos']) for g in coleccion)
pagina='''<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sepúlveda · La cámara y el suelo</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#eae5d7;background:#132322;font:16px/1.45 system-ui,sans-serif}
main{width:min(96vw,1320px);margin:0 auto;padding:15px 0}
header,nav,footer,.linea,.acciones,aside{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
header,.linea,footer,aside{justify-content:space-between}
header{margin-bottom:11px}h1{font:500 clamp(20px,2.1vw,32px) Georgia,serif;margin:3px 0}h2{font:500 clamp(18px,2.15vw,30px) Georgia,serif;margin:0}
small,footer,aside{font-size:13px;color:#c0cbc1}header small{color:#ebb868;text-transform:uppercase;letter-spacing:.13em}
a{color:#f4c985;text-decoration:none}
button{color:#dbe4db;cursor:pointer;background:#243634;border:1px solid #4d645e;border-radius:4px;padding:.47rem .73rem;font:inherit;font-size:14px}
button:focus-visible,a:focus-visible{outline:2px solid #fcd07e;outline-offset:3px}
button:hover{border-color:#f0c47e}button[aria-pressed=true]{background:#e8bc78;color:#1b2826;border-color:transparent}
figure{margin:0;background:#0a1010;position:relative;overflow:hidden}
#imagen{margin:0 auto;position:relative;max-width:min(100%,123vh);aspect-ratio:16/9}
img{display:block;width:100%;height:auto}#imagen img{position:absolute;inset:0}
#estado{position:absolute;top:3%;left:2%;padding:4px 10px;background:#11201ff2;color:#fff4d8;border:1px solid #c0aa6b;font-size:13px}
#estado:empty,[hidden]{display:none!important}
.punto{position:absolute;width:18px;height:18px;transform:translate(-50%,-50%);border-radius:50%;border:2px solid var(--tinta);box-shadow:0 0 0 1px #0e0b0b}
.punto:before{content:attr(data-lado);position:absolute;left:var(--offset);bottom:15px;padding:0 6px;border:1px solid var(--tinta);color:var(--tinta);background:#121c1bef;font-size:13px}
.linea{margin-top:11px}aside{margin:.4rem 0;color:#e1dfce}#numeros{font-variant-numeric:tabular-nums;color:#f5c376}
#pasos{display:flex;gap:6px;overflow-x:auto;padding:.45rem 0;scrollbar-color:#506761 #182724}
#pasos button{flex:1;min-width:92px;padding:0;border:2px solid transparent;overflow:hidden}
#pasos button[aria-pressed=true]{border-color:#f2bf75}#pasos span{display:block;font:12px/1.8 system-ui}
footer{padding-top:.6rem;border-top:1px solid #48615a}
@media(max-width:850px){nav{gap:4px}button{padding:.37rem .53rem;font-size:13px}header{justify-content:center}header div{text-align:center}#pasos button{min-width:80px}}
@media(max-width:480px){main{width:94vw}nav{display:grid;grid-template-columns:1fr 1fr;width:100%}.acciones{width:100%}#posicion{margin-left:auto}footer{align-items:flex-start}}
</style>
<main>
<header><div><small>Sepúlveda · El peso del agua</small><h1>La cámara y el suelo</h1></div><nav id="secciones" aria-label="Recorridos"></nav></header>
<figure><div id="imagen"><img id="foto" width="1280" height="720" alt=""><div id="marcas"></div><span id="estado"></span></div></figure>
<div class="linea"><h2 id="titulo" aria-live="polite"></h2><div class="acciones"><button id="anterior" aria-label="Imagen anterior">←</button><button id="siguiente" aria-label="Imagen siguiente">→</button><button id="pies" aria-pressed="false">Marcar pies</button><button id="control" aria-pressed="false">Ver antes</button><a id="original" target="_blank" rel="noopener">Abrir JPG ↗</a></div></div>
<aside><div id="numeros"></div><div id="posicion"></div></aside>
<div id="pasos" aria-label="Vistas del recorrido"></div>
<footer><span>Capturas de Three.js a 1 280 × 720. Las cotas son del modelo. Los edificios y los acabados son provisionales.</span><span><a href="../Comparar.html">Comparar la pisada</a> · <a href="../La_pisada.mp4">Ver vídeo</a></span></footer>
</main>
<script>
const series=/* DATOS */;
const q=id=>document.getElementById(id);
let seccion=0,indice=0,control=false,pies=false;
const fmt=(n,d=2)=>n.toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d});
const seleccionar=(b,v)=>b.setAttribute('aria-pressed',String(v));
const leyendas=['Vista','Detalle','Calle','Vista','Detalle','Calle'];
function cargar(j,i=0){
  seccion=j;
  const grupo=series[j];
  [...q('secciones').children].forEach((b,k)=>seleccionar(b,k===j));
  q('pasos').replaceChildren();
  grupo.fotos.forEach((v,k)=>{
    const b=document.createElement('button'),img=document.createElement('img'),t=document.createElement('span');
    img.src=v.foto+'.jpg';img.alt='';img.loading='lazy';b.title=v.nombre;
    t.textContent=v.tipo?leyendas[k]:fmt(v.t,3)+' s';
    b.append(img,t);b.onclick=()=>mostrar(k);q('pasos').append(b);
  });
  mostrar(i);
}
function mostrar(i){
  control=false;
  const n=series[seccion].fotos.length;indice=(i+n)%n;
  const bloque=q('pasos'),b=bloque.children[indice];
  [...bloque.children].forEach((p,k)=>seleccionar(p,k===indice));
  bloque.scrollLeft=b.offsetLeft-bloque.offsetLeft-(bloque.clientWidth-b.clientWidth)*.5;
  pintar();
}
function pintar(){
  const v=series[seccion].fotos[indice],fuente=(control?'../Control/Encuadre/':'')+v.foto+'.jpg';
  q('foto').src=fuente;q('foto').alt=v.nombre;q('titulo').textContent=v.nombre;
  q('original').href=fuente;
  q('control').hidden=!v.antes;q('pies').hidden=!!v.tipo;
  q('control').textContent=control?'Ver revisión':'Ver antes';
  q('estado').textContent=v.antes?(control?'Antes del ajuste':'Cámara revisada'):'';
  seleccionar(q('control'),control);seleccionar(q('pies'),pies);
  q('marcas').replaceChildren();
  if(v.tipo){
    q('numeros').textContent=v.tipo+' · '+v.triangulos+' triángulos';
    q('posicion').textContent='ETRS89 / UTM 30N · '+fmt(437250+v.centro[0])+' E · '+fmt(4572050-v.centro[2])+' N';
    return;
  }
  const apoyo=control?v.antes:v.pies;
  q('numeros').textContent='Cuadro '+v.indice+' · '+fmt(v.t,3)+' s · Metro '+fmt(v.m)+' · '+fmt(v.v)+' m/s';
  q('posicion').textContent=apoyo.map((p,j)=>(j?'Dcha.':'Izq.')+(p.enSuelo?' apoyo':' vuelo')).join(' · ');
  if(pies)apoyo.forEach((p,k)=>{
    const [x,y]=p.pantalla,b=document.createElement('i');b.className='punto';
    b.style.left=(x+1)*50+'%';b.style.top=(1-y)*50+'%';
    b.style.setProperty('--tinta',p.enSuelo?'#92e2b2':'#ffd084');b.style.setProperty('--offset',k?'16px':'-28px');
    b.dataset.lado=k?'D':'I';q('marcas').append(b);
  });
}
series.forEach((s,j)=>{
 const b=document.createElement('button');b.textContent=s.titulo;b.onclick=()=>cargar(j);q('secciones').append(b);
});
q('anterior').onclick=()=>mostrar(indice-1);q('siguiente').onclick=()=>mostrar(indice+1);
q('control').onclick=()=>{control=!control;pintar()};
q('pies').onclick=()=>{pies=!pies;pintar()};
document.onkeydown=e=>{
  if(e.code==='ArrowRight'||e.code==='ArrowLeft'){e.preventDefault();mostrar(indice+(e.code==='ArrowRight'?1:-1))}
};
cargar(0,5);
</script>
</html>'''
(carpeta/'Ver.html').write_text(pagina.replace('/* DATOS */',json.dumps(coleccion,ensure_ascii=False,separators=(',',':'))),encoding='utf-8')
