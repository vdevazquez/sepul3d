import {crearPlano} from './plano.js'
import {radar} from './carta.js'
import {icono,signo,tecla} from './instrumentos.js'
import html from './visita.html'
import {mirador,colores} from './mirador.js'
import {cartografia,visitaLibre,sitios,zonaVisita,terreno,aUTM,direccion} from './territorio.js'
import {height,roads,clamp,dist,path} from './geo.js'
import {norm} from './tramos.js'
import {geografica} from './direccion.js'
const D=Math.PI/180
const nombres=['Volumen catastral','Solo cubierta estudiada','Con algún frente aproximado','Con frente verificado']
const fmt=(n,d=0)=>n.toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d,useGrouping:'always'})
const hora=v=>String(Math.floor(v)).padStart(2,'0')+':'+String(Math.round((v%1)*60)).padStart(2,'0')
const cruce='<button class="avX" aria-label="Cerrar">'+icono('cerrar')+'</button>'
const estados=(i,n=nombres[i])=>'<span><i style="--m:'+colores[i]+'"></i>'+n+'</span>'
const leerCalle=()=>{
 const mapa=new Map()
 for(const [via,tipo,puntos,puente,tunel]of roads){
  if(!via||puente||tunel||puntos.length<2)continue
  const p=path(puntos)
  if(mapa.has(via)&&mapa.get(via).longitud>=p.length)continue
  const centro=p.at(p.length*.5)
  if(terreno(centro))mapa.set(via,{nombre:via,centro,longitud:p.length})
 }
 return [...mapa.values()].sort((a,b)=>a.nombre.localeCompare(b.nombre,'es'))
}
export function comenzar(stage,salir=null){
 document.body.insertAdjacentHTML('beforeend',html)
 const id=k=>document.getElementById('av'+k),root=document.getElementById('aire')
 for(const i of root.querySelectorAll('i[data-icon]'))i.outerHTML=icono(i.dataset.icon)
 const campo=id('Campo'),info=id('Info'),ficha=id('Ficha'),leyenda=id('Estado')
 const carta=cartografia(),v=visitaLibre(carta),m=mirador(stage,v,carta),e=v.e
 const {resumen:r}=carta,calles=leerCalle()
 const teclas=new Set(),sinLeer=new Set(),manos=new Map(),palanca=[0,0],marcas=new Map()
 const parametros=new URLSearchParams(location.search)
 let encendido=false,primera=false,pendiente=false,raf=0,antes=0,ultimaAccion=0,ultimaCalidad=false
 const plano=crearPlano(root,{
  actual:()=>({p:(e.modo==='pie'?e.pie:e.centro).slice(),pie:e.modo==='pie',escala:e.radio,rumbo:e.rumbo}),
  salir:()=>{decidir();rotular()},buscar:carta.buscarParte,calles,
  viaje:(o,aPie)=>{
    if(o.i!=null)elegir(o.i)
    else acercar(o.p)
    if(aPie)bajar(o.p,o.i!=null)
  }
 })
 function abrirPlano(){
  cerrarInfo();avisoActivo('');decidir()
  if(root.classList.contains('limpio'))root.classList.remove('limpio')
  plano.abrir()
 }
 id('Mapa').onclick=id('Radar').onclick=abrirPlano
 id('Quitar').onclick=()=>{plano.quitar();rotular()}
 let stats={},aviso=0,panel='',ultimaVista='',botonPrevio=null,huella='',completo=false
 const pintar=()=>{pendiente=true;if(encendido&&!raf)raf=requestAnimationFrame(paso)}
 const agitar=()=>{ultimaAccion=performance.now();pintar()}
 const avisoActivo=t=>{
    clearTimeout(aviso);id('Toast').hidden=!t
    if(t){id('Toast').textContent=t;aviso=setTimeout(()=>id('Toast').hidden=true,3600)}
 }
 function decidir(){
    manos.clear();palanca[0]=palanca[1]=0;teclas.clear();sinLeer.clear()
    id('Pad').firstElementChild.style.transform=''
    e.velocidad[0]=e.velocidad[1]=0
    antes=0
 }
 function abrir(p=null,rumbo){
   if(encendido)return
   encendido=true;botonPrevio=document.activeElement;primera=true
   v.lugar(0);e.capa='modelo'
   if(p&&terreno(p)){e.lugar=-1;e.centro=p.slice();e.radio=146;if(Number.isFinite(rumbo))e.rumbo=rumbo}
   m.activar();document.body.classList.add('volando')
   root.hidden=false;root.classList.toggle('conJuego',!!salir)
   id('Cerrar').hidden=!salir
   campo.focus({preventScroll:true});decidir();cerrarInfo();avisoActivo('')
   ultimaAccion=-Infinity;pintar()
 }
 function terminar(){
   if(!salir)return
   encendido=false;decidir();cerrarInfo();cancelAnimationFrame(raf);raf=0
   root.hidden=true;root.classList.remove('limpio')
   document.body.classList.remove('volando')
   m.cerrar()
   if(botonPrevio?.isConnected)botonPrevio.focus({preventScroll:true})
   salir()
 }
 function cerrarInfo(){
  panel='';info.hidden=true;info.replaceChildren()
  for(const k of ['Ir','Ayuda','Luz'])id(k).setAttribute('aria-expanded','false')
 }
 function elegir(i){
  cerrarInfo();decidir();avisoActivo('');v.lugar(i);pintar()
 }
 function acercar(p){
  cerrarInfo();decidir()
  if(e.modo==='pie')v.subir()
  Object.assign(e,{lugar:-1,centro:p.slice(),radio:74,picada:52*D,seleccion:null})
  pintar()
 }
 function capa(k){
   if(e.modo==='pie')v.subir()
   e.seleccion=null;e.capa=k;cerrarInfo();avisoActivo('');pintar()
 }
 function bajar(p,preferir=false){
   decidir();cerrarInfo()
   if(!v.pie(p,preferir))avisoActivo('Sin acceso cercano. Acércate a una calle de la zona cartografiada.')
   else {avisoActivo((e.desplazamiento>8?'Vía a '+fmt(e.desplazamiento)+' m del punto. ':'')+(matchMedia('(pointer:coarse)').matches?'Arrastra para mirar. Camina con el mando de la izquierda.':'Arrastra para mirar. Camina con WASD. Pulsa V para volver al aire.'));pintar()}
 }
 function cambiar(){
   if(e.modo==='aire')bajar(e.centro,true)
   else {v.subir();cerrarInfo();decidir();avisoActivo('');pintar()}
 }
 function cenit(){
   if(e.modo==='pie')return
   if(e.vertical&&e.picada>=88*D)e.picada=48*D
   e.vertical=!e.vertical;cerrarInfo();pintar()
 }
 function orbitar(dx,dy){
   e.rumbo+=dx
   if(e.modo==='pie')e.inclinacion=clamp(e.inclinacion+dy,-1.35,1.35)
   else if(Math.abs(dy)>.00001){
     if(e.vertical){e.vertical=false;e.picada=84*D}
     e.picada=clamp(e.picada-dy,18*D,87*D)
   }
 }
 function zoom(factor,x,y){
  if(e.modo==='pie')return
  m.actualizar();const primero=x==null?null:m.mirar(x,y)
  e.radio=clamp(e.radio*factor,24,2050)
  if(primero&&terreno(primero)){
   m.actualizar()
   const segundo=m.mirar(x,y)
   if(segundo)v.mover(primero[0]-segundo[0],primero[1]-segundo[1])
  }
  agitar()
 }
 function panelDe(k){
  if(k===panel){cerrarInfo();return}
  decidir();cerrarInfo();ocultarFicha();avisoActivo('')
  id(k).setAttribute('aria-expanded','true')
  panel=k;info.hidden=false
  if(k==='Ayuda'){
   const tactil=matchMedia('(pointer:coarse)').matches
   info.innerHTML=cruce+'<h2>Controles</h2>'+
    '<nav id="avModos"><button>'+icono('teclado')+'Teclado</button><button>Táctil</button><button>Fuentes</button></nav><div id="avAtajos"></div>'
   const fila=(a,b)=>'<div><span>'+a+'</span><span>'+b.split('|').map(tecla).join('')+'</span></div>'
   const grupo=(a,...items)=>'<h3>'+a+'</h3>'+items.map(x=>fila(...x)).join('')
   const comun=grupo('Vista 3D',['Abrir y cerrar mapa','M'],['Bajar a la calle o volar','V'],['Lugares y calles','L'],['Casco y villa','0|1'],['Ir a un hito','2 – 9'],['Nombres de lugares','U'],['Ocultar y recuperar interfaz','X'],['Controles','H'])
   const aire=grupo('En vuelo',['Mover el centro','WASD'],['Girar e inclinar','Botón derecho'],['Zoom','Rueda'],['Cenital','C'],['Orientar al norte','N'],['Ficha del edificio','Clic'])
   const andar=grupo('A pie',['Caminar','W|A|S|D'],['Acelerar','Mayús'],['Mirar','Arrastrar'],['Mirar con el teclado','←|↑|↓|→'])
   const gps=grupo('En el mapa',['Desplazar','Arrastrar'],['Volver a mi posición','Inicio'],['Elegir un punto','Clic'],['Poner o quitar marca','F'],['Cerrar panel','Esc'])
   const pantallas=[
    comun+(e.modo==='pie'?andar+aire:aire+andar)+gps,
    '<p><strong>Vuelo</strong></p><p>Arrastra con un dedo para mover el centro. Con dos dedos, pellizca para acercar, gira para cambiar la orientación o desliza en vertical para inclinar.</p>'+
    '<p>Toca un edificio para consultar su ficha. Toca dos veces para acercarte. Pulsa A pie para descender a una vía cercana.</p>'+
    '<p><strong>A pie</strong></p><p>Mueve el control izquierdo para caminar y arrastra el resto de la pantalla para mirar. El minimapa gira con la vista. Pulsa Volar para subir.</p>'+
    '<p><strong>Mapa</strong></p><p>El norte queda arriba. Toca el minimapa, escoge un lugar y pulsa Marcar para ver una bandera en el radar. La distancia es en línea recta. La franja ámbar representa escaleras.</p>',
    '<p><strong>El mapa de Sepúlveda</strong></p>'+
    '<p>La flecha turquesa indica tu posición u orientación en el centro de la vista. La bandera rosa señala la marca y la distancia es en línea recta. Las escaleras llevan franjas ámbar. Los anchos son simbólicos. Curvas de nivel del MDT05 cada 10 m.</p>'+
    '<small>ETRS89 / UTM 30N · Recorte de 1,5 km. Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es · MDT05 y ortofoto PNOA MA · IGN / SCNE · CC BY 4.0 · Dirección General del Catastro, 40227 · © OpenStreetMap contributors, ODbL 1.0.</small>'+
    '<small>La ortofoto incluye las sombras y vehículos del vuelo original. En el modelo, algunos tejados conservan su proyección aérea. La vista Avance distingue las fachadas pendientes. La luz y los materiales son aproximaciones. El arbolado se interpreta por grupos de copas del LiDAR de 2025. Las cotas son del terreno.</small>'+
    '<small>Tipografía de The Barlow Project Authors y The Manrope Project Authors · SIL OFL 1.1.</small>'
   ]
   const pestañas=[...id('Modos').children]
   const mostrarModo=n=>{
    id('Atajos').innerHTML=pantallas[n]
    pestañas.forEach((b,i)=>b.setAttribute('aria-pressed',String(n===i)))
   }
   pestañas.forEach((b,i)=>b.onclick=()=>mostrarModo(i))
   mostrarModo(tactil?1:0)
  }else if(k==='Ir'){
   info.innerHTML=cruce+'<h2>Lugares</h2><input id="avBuscar" type="search" autocomplete="off" placeholder="Buscar lugar, calle o parte catastral" aria-label="Buscar un lugar o número de parte"><div class="avLista" id="avLista"></div><small id="avPista"></small>'
   const t=id('Buscar'),lista=id('Lista')
   // Las marcas separan calle y detalle con un punto medio. Se puede
   // buscar el nombre con espacios, coma, guion o sin puntuación.
   const termino=s=>norm(s).replace(/[·,\s–—-]+/g,' ').trim()
   function buscar(){
    const q=termino(t.value)
    lista.replaceChildren()
    const entrada=(txt,f,n)=>{
     const boton=document.createElement('button')
     if(n>=0&&n<=9){const s=document.createElement('span');s.textContent=n;boton.append(s)}
     boton.append(txt);boton.onclick=f;lista.append(boton)
    }
    sitios.forEach(([s],n)=>{if(termino(s).includes(q))entrada(s,()=>elegir(n),n)})
    if(q){
     for(const a of calles)if(termino(a.nombre).includes(q)&&!sitios.some(([s])=>s===a.nombre))entrada(a.nombre,()=>acercar(a.centro))
     const num=q.match(/^(?:parte[ _]*)?(\d{1,4})$/)
     const b=num&&carta.bloques[Number(num[1])]
     if(b)entrada(b.parte,()=>{
       const p=b.min.map((z,i)=>(z+b.max[i])/2)
       if(!terreno(p)){avisoActivo('Parte fuera del recorte visitable.');return}
       acercar(p);v.detalle(p);e.seleccion.b=b;e.seleccion.via=b.fs[0]?.via||zonaVisita(p);e.seleccion.tramo=b.fs[0]?.id
     })
    }
    id('Pista').textContent=lista.childElementCount?(q?'Los nombres de vías provienen de OpenStreetMap.':'Busca por nombre en las '+calles.length+' vías con nombre o por número de parte del inventario.'):'No hay resultados en este recorte.'
   }
   t.oninput=buscar;t.onkeydown=ev=>{if(ev.key==='Enter')lista.querySelector('button')?.click()}
   buscar()
   if(!matchMedia('(pointer:coarse)').matches)t.focus({preventScroll:true})
  }else{
   info.innerHTML=cruce+'<h2>Luz y entorno</h2>'+
    '<label for="avReloj">Hora solar aproximada <b id="avValor">'+hora(e.hora)+'</b></label><input id="avReloj" type="range" min="7.5" max="17" step=".25" value="'+e.hora+'">'+
    '<label><input id="avArboles" type="checkbox"> Vegetación modelada</label>'+
    '<label><input id="avCoches" type="checkbox"> Vehículos modelados</label>'+
    '<label><input id="avCampoExterior" type="checkbox"> Paisaje exterior en 3D</label>'+
    '<label><input id="avSuave" type="checkbox"> Aligerar la escena durante el movimiento</label>'+
    '<small>El paisaje prolonga la vista hasta un recorte de 5 km de lado. El paseo se limita al recorte central de 1,5 km. Luz solar aproximada del 15 de octubre. La foto conserva sus sombras originales.</small>'
   id('Reloj').oninput=ev=>{e.hora=+ev.target.value;id('Valor').textContent=hora(e.hora);agitar()}
   for(const [n,a]of [['Arboles','arboles'],['Coches','coches']]){
    id(n).checked=e[a]
    id(n).onchange=ev=>{
     if(!v.capas(id('Coches').checked,id('Arboles').checked)){
       avisoActivo('Hay un obstáculo en tu posición. Da unos pasos para activarlo.');ev.target.checked=e[a]
     }
     pintar()
    }
   }
   id('CampoExterior').checked=e.panorama
   id('CampoExterior').onchange=ev=>{e.panorama=ev.target.checked;pintar()}
   id('Suave').checked=!completo
   id('Suave').onchange=ev=>{completo=!ev.target.checked;pintar()}
  }
  info.querySelector('.avX').onclick=cerrarInfo
 }
 function ocultarFicha(){
   if(e.seleccion){e.seleccion=null;pintar()}
   ficha.hidden=true
 }
 function tarjeta(){
  ficha.hidden=!e.seleccion
  leyenda.hidden=e.capa!=='avance'||!!e.seleccion||e.modo==='pie'
  if(!e.seleccion){huella='';return}
  const {p,b,via,tramo}=e.seleccion
  if(huella===e.seleccion)return
  huella=e.seleccion
  const [E,N,H]=aUTM(p),[lat,lon]=geografica(p)
  ficha.innerHTML=cruce+'<span class="avTipo">'+(b?b.parte.replace('_',' '):'Terreno')+'</span><h2></h2>'+
    (b?'<div>'+estados(b.estado)+'</div><div>Frentes aproximados<b>'+b.conFrente.length+' / '+b.fs.length+'</b></div><div>Frentes verificados<b>'+b.verificados.length+'</b></div>':'')+
    '<small>ETRS89 · UTM 30N<br>'+fmt(E,1)+' E · '+fmt(N,1)+' N<br>'+lat.toFixed(5)+'°, '+lon.toFixed(5)+'°<br>Rasante aproximada · '+fmt(H,1)+' m</small>'+
    (b?'<small>Una parte catastral puede corresponder a una porción de edificio. '+(tramo?'Tramo cercano '+tramo+'.':'')+'</small>':'')+
    '<button class="avAccion">Bajar a la calle</button>'
  ficha.querySelector('h2').textContent=via||'Sepúlveda'
  ficha.querySelector('.avX').onclick=ocultarFicha
  ficha.querySelector('.avAccion').onclick=()=>bajar(p)
 }
 leyenda.innerHTML='<span class="avTipo">Partes catastrales</span>'+r.porEstado.map((n,i)=>'<div>'+estados(i)+'<b>'+fmt(n)+'</b></div>').join('')+
  '<p>'+fmt(r.frentes[1])+' de '+fmt(r.caras)+' tramos de fachada aproximados. '+fmt(r.frentes[2])+' verificados.</p><small>Toca un edificio para consultar su ficha. Un color puede referirse a un solo frente.</small>'
 function marcar(){
  const usados=[]
  const conTexto=e.etiquetas&&e.modo==='aire'&&!root.classList.contains('limpio')
  const ancho=innerWidth,alto=innerHeight
  const tope=(ancho<740&&alto>510?117:alto<=510?68:98)+(plano.marca?47:0)
  const inferior=alto-(ancho<740&&alto>510?162:alto<=510?70:115)
  const lado=leyenda.hidden&&ficha.hidden?10:Math.max(leyenda.offsetWidth,ficha.offsetWidth)+32
  const orden=e.lugar>1?[e.lugar,2,5,7,3,8,4,6,9,10,12,11,13]:[5,2,8,3,10,6,4,7,9,12,13,11]
  for(const i of new Set([...orden,...sitios.slice(14).map((_,k)=>14+k)])){
   let boton=marcas.get(i)
   const [nombre,p]=sitios[i]
   if(!boton){
    boton=document.createElement('button')
    boton.innerHTML=icono(signo[i]);boton.append(nombre);boton.className='avEtiqueta'
    // Un gesto iniciado en la placa debe poder continuar sobre el terreno.
    boton.onpointerdown=ev=>{campo.onpointerdown(ev);manos.get(ev.pointerId).marca=i}
    boton.oncontextmenu=ev=>ev.preventDefault()
    boton.onwheel=ev=>campo.onwheel(ev)
    boton.onclick=ev=>{if(!ev.detail)elegir(i)}
    id('Marcas').append(boton);marcas.set(i,boton)
   }
   boton.setAttribute('aria-current',String(i===e.lugar))
   boton.hidden=true
   if(!conTexto)continue
   const h=i===8||i===10?13:i===9?12:i===15?21:i===14?9:i===5?7:i===6?8:i===19||i===20?10:i===22||i===25||i===26||i===27?9:1
   const q=m.proyectar(p,e.capa==='foto'?0:h)
   if(!q||q[2]<0)continue
   const [x,y]=q,w=nombre.length*(ancho<710?3.05:3.74)+25
   if(x-w<lado||x+w>ancho-82||y<tope+32||y>inferior)continue
   if(usados.some(([a,b,c])=>Math.abs(a-x)<w+c+4&&Math.abs(b-y)<51))continue
   usados.push([x,y,w])
   boton.style.left=Math.round(x)+'px';boton.style.top=Math.round(y)+'px';boton.hidden=false
  }
 }
 function rotular(){
  const pie=e.modo==='pie'
  const p=pie?e.pie:e.centro
  root.classList.toggle('paseo',pie)
  id('Radar').hidden=!pie
  if(pie)radar(id('Mini'),p,e.rumbo,plano.marca)
  id('Objetivo').hidden=!plano.marca
  if(plano.marca){
   id('Nombre').textContent=plano.marca.nombre
   id('Distancia').textContent=fmt(dist(p,plano.marca.p))+' m'
  }
  if(ultimaVista!==e.modo){
   id('Pie').innerHTML=(pie?icono('aire')+'Volar':icono('pie')+'A pie')+tecla('V')
   ultimaVista=e.modo
  }
  for(const b of root.querySelectorAll('[data-capa]'))b.setAttribute('aria-pressed',String(e.capa===b.dataset.capa))
  id('Movil').hidden=!pie||!matchMedia('(pointer:coarse)').matches&&!navigator.maxTouchPoints
  id('Cenit').setAttribute('aria-pressed',String(e.vertical))
  id('Pin').setAttribute('aria-pressed',String(e.etiquetas))
  id('Luz').hidden=e.capa==='foto'
  id('Hora').textContent=hora(e.hora)
  id('Aguja').setAttribute('transform','rotate('+(-e.rumbo/D)+')')
  id('Zona').textContent=!pie&&e.lugar>=0?sitios[e.lugar][0]:zonaVisita(p,pie?e.apoyo:null)
  const sobrePaso=pie&&e.apoyo?.id
  id('Cota').textContent=(pie?'A pie':e.vertical?'Cenital':'En vuelo')+(sobrePaso?' · Paso a ':' · Suelo a ')+fmt(900+(sobrePaso?e.apoyo.z:height(p)),1)+' m'
  if(!pie){
   const a=m.mirar(innerWidth*.5-40,innerHeight*.5),b=m.mirar(innerWidth*.5+40,innerHeight*.5)
   const k=a&&b&&dist(a,b)/80
   const escala=[500,250,200,100,50,25,20,10,5,2,1,.5].find(n=>n<104*k)
   id('Metro').hidden=!escala
   if(escala){id('Metro').style.width=escala/k+'px';id('Metro').innerHTML='<span>≈ '+String(escala).replace('.',',')+' m</span>'}
  }
  tarjeta();marcar()
 }
 function mostrar(){
   const usar=performance.now()-ultimaAccion<180&&!completo
   const escala=usar?Math.min(.76,980/innerWidth):Math.min(devicePixelRatio||1,2,2240/innerWidth,1600/innerHeight)
   const w=Math.round(innerWidth*escala),h=Math.round(innerHeight*escala)
   const renderer=stage.renderer
   if(renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h,false)
   stats={...m.dibujar(usar),movil:usar,dibujo:(stats.dibujo||0)+1}
   rotular();primera=false;ultimaCalidad=usar
 }
 // Integrar el tramo pendiente antes de liberar una tecla. Una pulsación
 // que quepa entre dos imágenes se procesa al menos un paso de simulación.
 function avanzar(t,pulso=false){
   const dt=antes?clamp((t-antes)/1000,pulso?1/60:0,.15):1/60
   if(!dt)return true
   antes=Math.max(antes,t);sinLeer.clear()
   const k=a=>+teclas.has(a)
   const x=k('KeyD')-k('KeyA')+palanca[0],y=k('KeyW')-k('KeyS')+palanca[1]
   const dx=k('ArrowRight')-k('ArrowLeft'),dy=k('ArrowUp')-k('ArrowDown')
   const corre=k('ShiftLeft')||k('ShiftRight')
   const movimiento=x||y||dx||dy||Math.hypot(...e.velocidad)>.00001
   if(movimiento){
    const n=Math.ceil(dt*60)
    for(let i=0;i<n;i++){
      if(dx||dy)orbitar(dx*dt*1.35/n,dy*dt*1.1/n)
      v.paso(dt/n,x,y,corre)
    }
    ultimaAccion=performance.now();pendiente=true
   }
   return movimiento
 }
 function paso(t){
   raf=0
   if(!encendido||document.hidden)return
   const movimiento=avanzar(t)
   if(pendiente||primera||ultimaCalidad&&performance.now()-ultimaAccion>=180){
    pendiente=false;mostrar()
   }
   if(encendido&&(movimiento||pendiente||ultimaCalidad))raf=requestAnimationFrame(paso)
   else antes=0
 }
 const accion={
  KeyM:abrirPlano,KeyC:cenit,KeyV:cambiar,KeyN:()=>{e.rumbo=0;pintar()},KeyL:()=>panelDe('Ir'),KeyH:()=>panelDe('Ayuda'),
  KeyU:()=>{e.etiquetas=!e.etiquetas;pintar()},KeyX:()=>{cerrarInfo();avisoActivo('');root.classList.toggle('limpio');pintar()},
  Home:()=>elegir(0),NumpadAdd:()=>zoom(.75),Equal:()=>zoom(.75),BracketRight:()=>zoom(.75),NumpadSubtract:()=>zoom(4/3),Minus:()=>zoom(4/3),Slash:()=>zoom(4/3),
  KeyG:terminar,
  Escape:()=>{
    if(root.classList.contains('limpio'))accion.KeyX()
    else if(panel)cerrarInfo()
    else if(e.seleccion)ocultarFicha()
    else if(salir)terminar()
    else if(e.modo==='pie')cambiar()
    else panelDe('Ayuda')
  }
 }
 const movimiento=new Set(['KeyW','KeyS','KeyA','KeyD','ShiftLeft','ShiftRight','ArrowLeft','ArrowUp','ArrowDown','ArrowRight'])
 function teclado(ev){
  if(!encendido||ev.altKey||ev.ctrlKey||ev.metaKey)return
  if(plano.teclado(ev))return
  const c=ev.code,soltar=ev.type==='keyup'
  if(soltar&&teclas.has(c)){
    avanzar(ev.timeStamp,sinLeer.has(c))
    teclas.delete(c);sinLeer.delete(c);pintar();ev.stopImmediatePropagation();return
  }
  if(ev.target.tagName==='INPUT'&&c!=='Escape')return
  const codigoTecla=ev.key==='+'?'NumpadAdd':ev.key==='-'?'NumpadSubtract':c
  const n=c.match(/^Digit(\d)$/)
  const f=n?()=>elegir(Number(n[1])):accion[codigoTecla],mov=movimiento.has(c)
  if(!f&&!mov)return
  ev.preventDefault();ev.stopImmediatePropagation()
  if(soltar)return
  if(mov){
    if(panel)cerrarInfo()
    if(!ev.repeat){
      if(teclas.size)avanzar(ev.timeStamp)
      else if(!antes)antes=ev.timeStamp
      teclas.add(c);sinLeer.add(c);pintar()
    }
    return
  }
  if(!ev.repeat||['+','-'].includes(ev.key))f()
 }
 function dosManos(){
  const [a,b]=manos.values()
  return {x:(a.x+b.x)*.5,y:(a.y+b.y)*.5,l:Math.hypot(a.x-b.x,a.y-b.y),r:Math.atan2(b.y-a.y,b.x-a.x)}
 }
 campo.oncontextmenu=ev=>ev.preventDefault()
 campo.onpointerdown=ev=>{
   const impedir=!!panel
   cerrarInfo();avisoActivo('');campo.focus({preventScroll:true})
   campo.setPointerCapture(ev.pointerId)
   manos.set(ev.pointerId,{x:ev.clientX,y:ev.clientY,n:impedir?10:0,girar:ev.button!==0||ev.shiftKey})
   if(manos.size>1)for(const a of manos.values())a.n=20
 }
 campo.onpointermove=ev=>{
   const a=manos.get(ev.pointerId)
   if(!a)return
   const x=ev.clientX,y=ev.clientY,dx=x-a.x,dy=y-a.y,previo=manos.size===2&&dosManos()
   a.x=x;a.y=y;a.n+=Math.hypot(dx,dy)
   if(a.n<3)return
   if(previo){
    const b=dosManos()
    if(b.l>6&&previo.l>6)zoom(previo.l/b.l)
    orbitar(previo.r-b.r,(previo.y-b.y)*.004)
   }else if(e.modo==='pie')orbitar(dx*.004,-dy*.004)
   else if(a.girar||ev.shiftKey)orbitar(-dx*.005,-dy*.004)
   else {
    const [s,c]=direccion(e.rumbo)
    const k=e.vertical?e.radio/Math.min(innerWidth,innerHeight):.95395*e.radio/innerHeight
    const l=dy*k/(e.vertical?1:Math.sin(e.picada))
    v.mover(-dx*c*k+l*s,dx*s*k+l*c)
   }
   agitar()
 }
 campo.onpointerup=ev=>{
   const a=manos.get(ev.pointerId)
   manos.delete(ev.pointerId)
   if(!a||a.girar||a.n>=4||e.modo==='pie')return
   if(a.marca!=null){elegir(a.marca);return}
   const p=m.mirar(a.x,a.y,true)
   if(!p||!terreno(p)){ocultarFicha();return}
   v.detalle(p);pintar()
 }
 campo.onpointercancel=campo.onlostpointercapture=ev=>manos.delete(ev.pointerId)
 campo.ondblclick=ev=>{
   if(root.classList.contains('limpio')){accion.KeyX();return}
   if(e.modo==='pie')return
   const p=m.mirar(ev.clientX,ev.clientY,true)
   if(p&&terreno(p))acercar(p)
 }
 campo.onwheel=ev=>{
   ev.preventDefault()
   zoom(Math.exp(clamp(ev.deltaY*(ev.deltaMode?.043:.00145),-.58,.58)),ev.clientX,ev.clientY)
 }
 const pad=id('Pad')
 pad.onpointerdown=ev=>{pad.setPointerCapture(ev.pointerId);pad.onpointermove(ev)}
 pad.onpointermove=ev=>{
   if(!pad.hasPointerCapture(ev.pointerId))return
   const r=pad.getBoundingClientRect(),x=ev.clientX-r.left-r.width/2,y=r.top+r.height/2-ev.clientY
   const m=Math.max(34,Math.hypot(x,y))
   palanca[0]=x/m;palanca[1]=y/m
   pad.firstElementChild.style.transform='translate('+x*32/m+'px,'+(-y*32/m)+'px)'
   agitar()
 }
 pad.onlostpointercapture=pad.onpointerup=pad.onpointercancel=()=>{palanca.fill(0);pad.firstElementChild.style.transform='';pintar()}
 for(const [k,f]of Object.entries({Pie:cambiar,Cerrar:terminar,Cenit:cenit,N:accion.KeyN,Pin:accion.KeyU,Mas:accion.Equal,Menos:accion.Minus,Ir:accion.KeyL,Ayuda:accion.KeyH,Luz:()=>panelDe('Luz')}))id(k).onclick=f
 for(const b of root.querySelectorAll('[data-capa]'))b.onclick=()=>capa(b.dataset.capa)
 addEventListener('keydown',teclado,true);addEventListener('keyup',teclado,true)
 addEventListener('resize',()=>{if(encendido)pintar()})
 addEventListener('blur',()=>{if(encendido)decidir()})
 document.addEventListener('visibilitychange',()=>{if(encendido){decidir();if(!document.hidden)pintar()}})
 const api={abrir,terminar,avisar:avisoActivo,get activo(){return encendido},get lista(){return encendido&&!primera&&!pendiente&&!ultimaCalidad},get stats(){return stats}}
 if(parametros.has('qa'))window.visita=Object.assign(api,{v,e,m,carta,plano,elegir,cambiar,capa,pintar,registro:v.registro})
 return api
}
