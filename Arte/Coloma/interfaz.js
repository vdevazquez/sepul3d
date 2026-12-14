const $=id=>document.getElementById(id)
const txt=(id,t)=>$(id).textContent=t
const fmt=(n,d=2)=>n.toLocaleString('es-ES',{minimumFractionDigits:d,maximumFractionDigits:d,useGrouping:false})
function nodo(tipo,contenedor,contenido){
 const n=document.createElement(tipo);if(contenido!=null)n.textContent=contenido
 contenedor.append(n);return n
}
const tabs=Array.from(document.querySelectorAll('[data-tab]'))
let respuestaActiva=null,regresoMapa=false
const seccionActual=()=>tabs.find(t=>t.getAttribute('aria-pressed')==='true').dataset.tab
const disponible=el=>el?.isConnected&&!el.disabled&&el.getClientRects().length>0
function enfocar(el){
 if(!disponible(el))return
 el.focus({preventScroll:true})
 const {top,bottom}=el.getBoundingClientRect()
 const margen=$('ayudaMando').offsetHeight+12
 if(top<10||bottom>innerHeight-margen){
  if(el===$('pregunta'))$('acciones').scrollIntoView({block:'start'})
  else el.scrollIntoView({block:'center'})
 }
}
function volverEjercicio(){
 enfocar(disponible(respuestaActiva)?respuestaActiva:$('pregunta'))
}
$('opciones').addEventListener('focusin',e=>{if(e.target.dataset.accion)respuestaActiva=e.target})
function seccion(k){
 if(!tabs.some(t=>t.dataset.tab===k))return
 for(const t of tabs){
  const activa=t.dataset.tab===k
  t.setAttribute('aria-pressed',String(activa));$(t.dataset.tab).hidden=!activa
 }
 window.scrollTo(0,0)
 if(k==='ejercicio'){regresoMapa=false;volverEjercicio()}
 else if(k==='mapa-panel')enfocar($('mapa'))
 else if(k==='fuentes')enfocar(tabs.find(t=>t.dataset.tab===k))
}
for(const t of tabs)t.onclick=()=>seccion(t.dataset.tab)
const atlas=modelo.Agua_OSM.capas,svg=$('mapa'),x0=435800,y0=4572900
const pixel=([e,n])=>[+(e-x0).toFixed(2),+(y0-n).toFixed(2)]
const limitar=(v,a,b)=>Math.max(a,Math.min(v,b))
function trazo(coords){return 'M'+coords.map(p=>pixel(p).join(',')).join(' L')}
function dibujar(padre,tipo,attrs,frase){
 const el=document.createElementNS('http://www.w3.org/2000/svg',tipo)
 for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v)
 if(frase!=null)el.textContent=frase
 padre.append(el);return el
}
const fondo=dibujar(svg,'g',{}),capas={},etiquetas={}
const colores=['#a1c6b7','#b2d0b9','#c9d9b8','#daddb8','#e3dfb9','#e9d8b0','#e8c89f','#dcb382','#cda271']
for(const [i,t] of modelo.Relieve_MDT25.bandas.entries()){
 const d=t.poligonos.flat().map(anillo=>trazo(anillo)+' Z').join(' ')
 dibujar(fondo,'path',{d,fill:colores[i],stroke:'#847e5c','stroke-opacity':'.24','stroke-width':1.7,'fill-rule':'evenodd'})
}
for(let x=200;x<2350;x+=500)dibujar(fondo,'path',{d:'M'+x+' 0v1700',stroke:'#60705a',opacity:'.22','stroke-width':1.8})
for(let y=400;y<1700;y+=500)dibujar(fondo,'path',{d:'M0 '+y+'h2350',stroke:'#60705a',opacity:'.22','stroke-width':1.8})
const limites=dibujar(svg,'rect',{x:700,y:100,width:1500,height:1500,stroke:'#6c5849','stroke-width':4,'stroke-dasharray':'16 14',fill:'none'})
for(const k of ['caslilla','duraton']){
 const d=atlas[k].segmentos.map(trazo).join(' ')
 dibujar(svg,'path',{d,stroke:'#f9fbdb','stroke-width':16,fill:'none','stroke-linejoin':'round'})
 capas[k]=dibujar(svg,'path',{d,stroke:'#176583','stroke-width':8,fill:'none','stroke-linejoin':'round'})
}
const rotulos=dibujar(svg,'g',{class:'actuales'})
for(const k of ['villa','picota','union']){
 const [x,y]=pixel(atlas[k].en)
 capas[k]=dibujar(rotulos,'g',{transform:'translate('+x+' '+y+')'})
 if(k==='union'){
  dibujar(capas[k],'circle',{r:24,fill:'#fffced',stroke:'#17516a','stroke-width':6})
  dibujar(capas[k],'circle',{r:9,fill:'#17516a'})
  dibujar(capas[k],'path',{d:'M18 -17l65 -82h80',fill:'none',stroke:'#3c584d','stroke-width':3})
  etiquetas[k]=dibujar(capas[k],'text',{x:90,y:-119,'font-size':53},'Confluencia actual')
 }else{
  etiquetas[k]=dibujar(capas[k],'text',{'font-size':k==='villa'?74:48,'text-anchor':'middle'},atlas[k].nombre)
  if(k==='picota')dibujar(capas[k],'text',{class:'minimo','text-anchor':'middle',y:49},'paraje actual')
 }
}
etiquetas.duraton=dibujar(rotulos,'text',{x:890,y:260,'font-size':60,class:'rio'},'Duratón')
etiquetas.caslilla=dibujar(rotulos,'text',{x:1100,y:1215,'font-size':60,class:'rio'},'Caslilla')
const rosa=dibujar(svg,'g',{}),escala=dibujar(svg,'g',{})
dibujar(rosa,'text',{x:0,y:-63,'text-anchor':'middle',class:'minimo'},'N')
dibujar(rosa,'path',{d:'M0 -47 L26 42 0 25 -26 42Z',fill:'#29493c',stroke:'#fff8e4','stroke-width':3})
const regla=dibujar(escala,'path',{stroke:'#344f41','stroke-width':6,fill:'none'})
const metros=dibujar(escala,'text',{x:0,y:-30,class:'minimo'})
let vistaMapa=[0,0,2350,1700],arrastre=null,actual=1
function orientar(x=0,y=0,w=2350){
 w=limitar(w,500,2350);const h=w*1700/2350
 x=limitar(x,0,2350-w);y=limitar(y,0,1700-h)
 vistaMapa=[x,y,w,h];svg.setAttribute('viewBox',vistaMapa.join(' '))
 const f=w/2350,m=w>=1650?500:w>=750?200:100
 rosa.setAttribute('transform','translate('+(x+118*f)+' '+(y+161*f)+') scale('+f+')')
 escala.setAttribute('transform','translate('+(x+104*f)+' '+(y+h-87*f)+') scale('+f+')')
 regla.setAttribute('d','M0 -16v16h'+m/f+'v-16')
 metros.textContent=m+' m'
 $('restar').disabled=w>=2350;$('sumar').disabled=w<=500
}
function acercar(f){
 const [x,y,w,h]=vistaMapa,nw=limitar(w*f,500,2350)
 orientar(x+(w-nw)*.5,y+(h-nw*1700/2350)*.5,nw)
}
$('sumar').onclick=()=>acercar(.68);$('restar').onclick=()=>acercar(1/.68)
$('centrar').onclick=()=>orientar()
$('cobertura').onclick=e=>{
 const b=e.currentTarget,mostrar=b.getAttribute('aria-pressed')!=='true'
 b.setAttribute('aria-pressed',mostrar)
 limites.style.display=mostrar?'':'none'
}
svg.addEventListener('keydown',e=>{
 const [x,y,w,h]=vistaMapa
 const t={ArrowUp:()=>orientar(x,y-h*.13,w),ArrowDown:()=>orientar(x,y+h*.13,w),ArrowLeft:()=>orientar(x-w*.13,y,w),ArrowRight:()=>orientar(x+w*.13,y,w),'+':()=>acercar(.68),'=':()=>acercar(.68),'-':()=>acercar(1/.68),Home:()=>orientar()}
 if(Object.hasOwn(t,e.key)){e.preventDefault();t[e.key]()}
})
function coordenadas(e){
 const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse())
 txt('coords','UTM 30N · E '+fmt(x0+p.x,1)+' · N '+fmt(y0-p.y,1)+' m')
}
svg.onpointerdown=e=>{
 if(!e.isPrimary)return
 coordenadas(e);svg.setPointerCapture(e.pointerId)
 arrastre=[e.clientX,e.clientY,...vistaMapa,svg.getScreenCTM().a]
}
svg.onpointermove=e=>{
 if(!e.isPrimary)return
 if(arrastre){const [a,b,x,y,w,,f]=arrastre;orientar(x+(a-e.clientX)/f,y+(b-e.clientY)/f,w)}
 coordenadas(e)
}
svg.onlostpointercapture=()=>arrastre=null
svg.onpointerleave=()=>txt('coords','ETRS89 · UTM 30N · EPSG 25830')
const hitos=modelo.Hitos
function elegir(i){
 actual=i;const h=hitos[i],k=h.capa
 orientar()
 for(const b of $('orden').children)b.setAttribute('aria-pressed',String(+b.dataset.i===i))
 for(const a of ['union','picota','caslilla','duraton']){
  etiquetas[a].classList.toggle('foco',k===a)
  if(a==='union')capas[a].firstChild.setAttribute('stroke',k===a?'#ac512d':'#17516a')
  if(a==='caslilla'||a==='duraton'){
   capas[a].setAttribute('stroke',k===a?'#ac512d':'#176583');capas[a].setAttribute('stroke-width',k===a?'13':'8')
  }
 }
 txt('indicio','Folio 11r · líneas '+h.lineas+' tras la rúbrica')
 txt('nombre',h.titulo);txt('observacion',h.observacion);txt('glosa',h.estudio);txt('limite',h.limite)
 txt('certeza',h.certeza+' '+h.localizador)
 const c=k&&atlas[k];$('destacar').hidden=!k
 txt('ubicacion',!k?'Sin punto asignado':c.tipo==='node'?(k==='picota'?'Etiqueta actual':'Nodo moderno')+' · E '+fmt(c.en[0])+' · N '+fmt(c.en[1])+' m':'Eje fluvial actual · OSM '+c.id)
 if(k)txt('destacar',k==='picota'?'Ver el paraje actual':k==='union'?'Ver el nodo actual':'Ver el cauce')
}
hitos.forEach((v,i)=>{
 const b=nodo('button',$('orden'));b.dataset.i=i
 nodo('b',b,v.orden);b.append(v.breve);b.onclick=()=>elegir(i)
})
$('destacar').onclick=()=>{
 const k=hitos[actual].capa
 const centro={union:[342,875],picota:[1877,991],caslilla:[1240,1170],duraton:[1160,415]}[k]
 if(!centro)return
 const w=atlas[k].tipo==='node'?1030:1890
 orientar(centro[0]-w/2,centro[1]-w*850/2350,w)
 if(innerWidth<=990)svg.scrollIntoView({block:'center'})
}
elegir(1)
function descargar(nombre,cadena){
 const a=document.createElement('a')
 a.download=nombre
 a.href=URL.createObjectURL(new Blob([cadena],{type:'application/json'}))
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
for(const s of modelo.Fuentes){
 const li=nodo('li',$('lista'));li.className='caja ficha'
 nodo('div',li,s.autor).className='ceja'
 const enlace=nodo('a',li,s.titulo);enlace.href=s.url;enlace.target='_blank';enlace.rel='noopener noreferrer'
 nodo('p',li,s.localizador);nodo('p',li,s.uso).className='mini'
 if(s.capa){
  const b=nodo('button',li,'Guardar '+s.capa+'.json')
  b.dataset.capa=s.capa
  b.onclick=()=>descargar(s.capa+'.json',archivos[s.capa])
 }
}
const folio=$('folio'),lector=$('lector')
const articulos=[98,49,35,99]
let origenFolio=null,numeroFolio=49
function libro(){
 if(folio.open)return
 origenFolio=seccionActual()==='ejercicio'?
    (disponible(respuestaActiva)?respuestaActiva:$('pregunta')):document.activeElement
 numeroFolio=49
 folio.showModal()
 lector.focus()
 if(!lector.srcdoc)lector.srcdoc=new TextDecoder().decode(Uint8Array.from(atob(textoLector),v=>v.charCodeAt(0)))
 else lector.contentWindow.postMessage({tipo:'folio',articulo:49},'*')
}
function cerrarLibro(){
 if(!folio.open)return
 folio.close()
 if(disponible(origenFolio)&&origenFolio!==document.body)enfocar(origenFolio)
 else enfocar(tabs.find(t=>t.dataset.tab===seccionActual()))
}
folio.addEventListener('cancel',e=>{e.preventDefault();cerrarLibro()})
for(const b of document.querySelectorAll('[data-folio]'))b.onclick=libro
addEventListener('message',e=>{
 if(e.source!==lector.contentWindow||!folio.open)return
 if(e.data?.tipo==='folio-listo')lector.contentWindow.postMessage({tipo:'folio',articulo:49},'*')
 if(e.data?.tipo==='folio-elegido'&&articulos.includes(e.data.articulo))numeroFolio=e.data.articulo
 if(e.data?.tipo==='cerrar-folio')cerrarLibro()
})
const perfiles=modelo.Albas
let indice=0,estado
const ns='sepulveda.coloma.consulta.v1.'
const clave=()=>ns+indice
const aviso=t=>txt('aviso',t)
function almacenar(){
 try{
  localStorage.setItem(clave(),JSON.stringify(estado))
  localStorage.setItem(ns+'seleccion',String(indice))
  txt('guardado','Cotejo guardado en este navegador · '+estado.pasos.length+' decisiones')
 }catch{txt('guardado','Almacenamiento local no disponible. Usa Guardar copia.')}
}
function oir(){
 const s=window.speechSynthesis
 const voz=s?.getVoices().find(v=>v.localService&&/^es[-_]/i.test(v.lang))
 const frase='Título del que matare palomas.'
 txt('voz','Lope · «'+frase+'»'+(voz?'':' · Sin voz española local disponible.'))
 if(!voz)return
 const u=new SpeechSynthesisUtterance(frase)
 u.lang=voz.lang;u.voice=voz;u.rate=.91;s.cancel();s.speak(u)
}
if(window.speechSynthesis)window.speechSynthesis.getVoices()
function pintar(){
 respuestaActiva=null
 const v=ejercicio.vista(estado),c=v.origen
 $('pregunta').dataset.etapa=v.etapa;txt('pregunta',v.titulo);txt('frase',v.escena)
 $('reaccion').hidden=!v.respuesta;txt('reaccion',v.respuesta)
 $('opciones').replaceChildren();$('alba').replaceChildren();$('custodia').replaceChildren();$('diario').replaceChildren();$('memoria').replaceChildren()
 const puesto=c.pan===0&&c.cola===0?['Puesto cerrado · recuento no visible']:[c.pan+' hogazas',c.cola+' en la fila']
 for(const t of ['Día '+c.dia,...puesto])nodo('span',$('alba'),t)
 for(const t of ejercicio.memoria(c))nodo('p',$('memoria'),t)
 txt('caso',perfiles[indice].escenario)
 for(const p of v.opciones){
  const b=nodo('button',$('opciones'),p.texto);b.dataset.accion=p.id
  b.onclick=()=>{
   const n=ejercicio.avanzar(estado,p.id,v.revision)
   if(!n)return
   estado=n;aviso('');txt('voz','');almacenar();pintar()
   if(innerWidth<=990)$('acciones').scrollIntoView({block:'start'})
   enfocar($('pregunta'))
   if(p.id==='leer')libro()
   if(p.id==='oir')oir()
  }
 }
 for(const s of ['Hoja · '+v.custodia,'Entregó · Mencía',v.comprador?'Pagó · Nuño':'Sin comprador','Compañía · '+v.compania])nodo('span',$('custodia'),s)
 for(const [k,t] of Object.entries({visto:'Observaciones',dicho:'Testimonios',deducido:'Deducciones',preguntas:'Lecturas descartadas'})){
  if(!v.diario[k].length)continue
  nodo('h3',$('diario'),t)
  const ul=nodo('ul',$('diario'));for(const nota of v.diario[k])nodo('li',ul,nota)
 }
 $('nuevo').disabled=v.revision===0
}
function perfil(i){
 indice=i;$('perfil').value=i;aviso('');txt('voz','')
 const base=perfiles[i].base
 estado=ejercicio.iniciar(base)
 try{
  const prev=JSON.parse(localStorage.getItem(clave()))
  if(prev)estado=ejercicio.restaurar(prev,base)
  localStorage.setItem(ns+'seleccion',String(indice))
  txt('guardado',prev?'Lectura retomada · '+estado.pasos.length+' decisiones':'El progreso del cotejo se guarda aparte.')
 }catch{txt('guardado','Se abre una consulta nueva. Puedes conservar una copia local.')}
 pintar()
}
function cargarPerfiles(){
 $('perfil').replaceChildren()
 perfiles.forEach((v,i)=>{nodo('option',$('perfil'),v.titulo).value=i})
}
$('perfil').onchange=e=>perfil(+e.currentTarget.value)
const reinicio=$('reinicio')
$('nuevo').onclick=()=>{reinicio.showModal();enfocar($('cancelar'))}
$('cancelar').onclick=()=>{reinicio.close();enfocar($('nuevo'))}
reinicio.addEventListener('cancel',e=>{e.preventDefault();$('cancelar').click()})
$('confirmar').onclick=()=>{
 reinicio.close()
 estado=ejercicio.iniciar(perfiles[indice].base);almacenar();pintar();txt('voz','');aviso('')
 volverEjercicio()
}
$('aMapa').onclick=()=>{
 regresoMapa=true
 const etapa=ejercicio.vista(estado).etapa
 elegir(etapa==='aguas'?6:etapa==='verbo'?0:etapa==='dictamen'||etapa==='destino'?7:1)
 seccion('mapa-panel')
}
$('exportar').onclick=()=>descargar('Cotejo_Coloma.json',JSON.stringify(estado,null,2))
function fichero(id,usar){
 $(id).onchange=async e=>{
  const f=e.currentTarget.files[0];if(!f)return
  $(id).value=''
  try{
   if(f.size>1500000)throw Error()
   usar(JSON.parse(await f.text()))
  }catch{aviso('Archivo incompatible. Se conserva el cotejo actual.')}
 }
}
fichero('importar',doc=>{
 const c=ejercicio.heredar(doc.s||doc,reglas)
 if(!c){aviso('Hace falta una partida válida del primer capítulo con un desenlace. La consulta se mantiene.');return}
 perfiles[5]={titulo:'Partida importada',escenario:'Resumen extraído localmente. La partida de origen no se altera.',base:c}
 cargarPerfiles();perfil(5);almacenar();aviso('Partida leída. Solo se conserva el resumen de sus consecuencias.')
})
fichero('cargar',doc=>{
 const i=[indice,...perfiles.keys()].find(i=>{try{ejercicio.restaurar(doc,perfiles[i].base);return true}catch{return false}})??-1
 if(i===-1){
  const n=ejercicio.restaurar(doc,doc.origen)
  perfiles[5]={titulo:'Cotejo importado',escenario:'Resumen de una consulta externa. Sin verificar la partida original.',base:n.origen}
  cargarPerfiles();perfil(5);estado=n
 }else{perfil(i);estado=ejercicio.restaurar(doc,perfiles[i].base)}
 pintar();almacenar();aviso('Cotejo recuperado.')
})
function reanudar(){
 let seleccion=0
 try{
  seleccion=Number(localStorage.getItem(ns+'seleccion'))
  const registro=JSON.parse(localStorage.getItem(ns+'5'))
  if(registro){
   const base=ejercicio.restaurar(registro,registro.origen).origen
   perfiles[5]={titulo:'Consulta importada',escenario:'Resumen conservado en este navegador. La partida de origen permanece aparte.',base}
  }
 }catch{}
 cargarPerfiles();perfil(Number.isInteger(seleccion)&&perfiles[seleccion]?seleccion:0)
}
reanudar()

// El mando y el teclado recorren el DOM. Sólo los botones de la consulta
// aceptan decisiones. Consultar el mapa o el lector deja intactos los pasos.
function enfocarSiguiente(sentido,grupo,desde=document.activeElement){
 if(!grupo.length)return
 const i=grupo.indexOf(desde)
 if(i>=0)return enfocar(grupo[(i+sentido+grupo.length)%grupo.length])
 const orden=sentido>0?grupo:grupo.slice().reverse()
 const mascara=sentido>0?Node.DOCUMENT_POSITION_FOLLOWING:Node.DOCUMENT_POSITION_PRECEDING
 enfocar(orden.find(el=>desde.compareDocumentPosition(el)&mascara)||orden[0])
}
const respuestas=()=>Array.from($('opciones').querySelectorAll('button[data-accion]')).filter(disponible)
function controles(){
 const zona=$(seccionActual())
 return Array.from(zona.querySelectorAll('button,select,summary,#mapa')).filter(disponible)
}
function cambiarSeccion(d){
 const i=tabs.findIndex(t=>t.dataset.tab===seccionActual())
 seccion(tabs[(i+d+tabs.length)%tabs.length].dataset.tab)
}
function modoMando(activo){
 document.body.classList.toggle('conMando',activo)
 $('pistaLibro').hidden=!activo
 $('ayudaMando').hidden=!activo
 if(!activo)return
 const consejo=reinicio.open?'Cruceta · Elegir　 A · Confirmar　 B · Volver':
 seccionActual()==='mapa-panel'?'← → · Hito　 LT RT · Zoom　 Stick izq. · Mover　 X · Folio　 Y · Cotejar　 LB RB · Sección':
 seccionActual()==='ejercicio'?'↑ ↓ · Elegir　 A · Activar　 X · Folio　 Y · Mapa　 ← → · Alba　 LB RB · Sección':
 '↑ ↓ · Capas　 A · Guardar capa　 Stick der. · Leer　 LB RB · Sección'
 if($('ayudaMando').textContent!==consejo)txt('ayudaMando',consejo)
}
function cambioHorizontal(d){
 if(seccionActual()==='mapa-panel'){
  // Cambiar de hito no decide nada en el cotejo.
  elegir((actual+d+hitos.length)%hitos.length)
  enfocar($('orden').children[actual])
 }else if(seccionActual()==='ejercicio'){
  // El perfil sólo cambia mientras el selector tiene el foco.
  if(document.activeElement!==$('perfil'))enfocar($('perfil'))
  else perfil((indice+d+perfiles.length)%perfiles.length)
 }
}
function pulsarMando(i){
 const el=document.activeElement
 if(folio.open){
  if([1,2,8,9].includes(i))cerrarLibro()
  else if([12,13,14,15].includes(i)){
   numeroFolio=articulos[(articulos.indexOf(numeroFolio)+([12,14].includes(i)?-1:1)+articulos.length)%articulos.length]
   lector.contentWindow.postMessage({tipo:'folio',articulo:numeroFolio},'*')
  }
  return
 }
 if(reinicio.open){
  const opciones=[$('cancelar'),$('confirmar')]
  if(i===1)$('cancelar').click()
  else if([12,13,14,15].includes(i))enfocarSiguiente([12,14].includes(i)?-1:1,opciones)
  else if(i===0&&opciones.includes(el))el.click()
  return
 }
 const k=seccionActual()
 if(i===0){
  if(!controles().includes(el))return
  if(el===$('perfil'))volverEjercicio()
  else if(el===svg)enfocar($('orden').children[actual])
  else if(el.matches('button,summary'))el.click()
 }else if(i===1){
  if(k==='mapa-panel'&&regresoMapa)seccion('ejercicio')
  else if(k==='ejercicio'&&el!==$('pregunta'))enfocar($('pregunta'))
  else if(k!=='mapa-panel')seccion('mapa-panel')
 }else if(i===2)libro()
 else if(i===3){if(k==='ejercicio')$('aMapa').click();else seccion('ejercicio')}
 else if(i===4||i===5)cambiarSeccion(i===4?-1:1)
 else if([6,7].includes(i)&&k==='mapa-panel'){acercar(i===7?.68:1/.68);enfocar(svg)}
 else if(i===8&&k==='ejercicio'){
  const resumen=$('resumen').querySelector('details')
  resumen.open=!resumen.open;enfocar(resumen.querySelector('summary'))
 }else if(i===12||i===13)enfocarSiguiente(i===12?-1:1,controles())
 else if(i===14||i===15)cambioHorizontal(i===14?-1:1)
}
addEventListener('keydown',e=>{
 modoMando(false)
 if(e.ctrlKey||e.metaKey||e.altKey||folio.open||reinicio.open)return
 if(e.key==='Escape'&&regresoMapa&&seccionActual()==='mapa-panel'){
  e.preventDefault();seccion('ejercicio');return
 }
 if(seccionActual()!=='ejercicio'||(e.target!==$('pregunta')&&!e.target.dataset?.accion))return
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){
  const grupo=respuestas()
  if(grupo.length){e.preventDefault();enfocarSiguiente(e.key==='ArrowUp'?-1:1,grupo)}
 }
 if(e.repeat&&['Enter',' '].includes(e.key))e.preventDefault()
})
addEventListener('pointerdown',()=>modoMando(false))

// Entrada estándar, una activación por pulsación. Al conectar o restablecer
// la ventana se exige primero soltar los botones para evitar decisiones.
let muestreo=0,previos=null,dispositivo='',instante=0
function desconectar(){
 if(muestreo)cancelAnimationFrame(muestreo)
 muestreo=0;previos=null;dispositivo='';instante=0;modoMando(false)
}
function muestra(t){
 muestreo=0
 let mando
 try{mando=Array.from(navigator.getGamepads?.()||[]).find(g=>g&&g.connected!==false&&g.mapping==='standard')}catch{}
 if(!mando||document.hidden){desconectar();return}
 const id=mando.index+'-'+mando.id
 if(id!==dispositivo){dispositivo=id;previos=null;instante=0}
 const dt=instante?limitar((t-instante)/1000,0,.06):0
 instante=t
 const botones=mando.buttons.map(b=>!!b.pressed)
 const eje=i=>Math.abs(mando.axes[i])>.24?mando.axes[i]:0
 const desplazamiento=eje(3)
 const sobreMapa=seccionActual()==='mapa-panel'&&!folio.open&&!reinicio.open
 const mover=sobreMapa&&(eje(0)||eje(1))
 const pulsada=previos?[1,2,3,4,5,6,7,8,9,12,13,14,15,0].find(i=>botones[i]&&!previos[i]):undefined
 if(!previos&&botones.some(Boolean))modoMando(true)
 else{
  previos=botones
  if(pulsada!==undefined){
   modoMando(true)
   // Mientras A esté acompañado de otra pulsación se prioriza navegar.
   if(pulsada!==0||botones.filter(Boolean).length===1)pulsarMando(pulsada)
   modoMando(true)
  }else if((mover||desplazamiento)&&!folio.open&&!reinicio.open){
   modoMando(true)
   if(mover){
    const [x,y,w,h]=vistaMapa
    orientar(x+eje(0)*w*dt*.64,y+eje(1)*h*dt*.64,w)
   }
   if(desplazamiento)window.scrollBy(0,desplazamiento*innerHeight*dt*1.2)
  }
 }
 muestreo=requestAnimationFrame(muestra)
}
function despertar(){if(!muestreo&&!document.hidden)muestreo=requestAnimationFrame(muestra)}
addEventListener('gamepadconnected',despertar)
addEventListener('gamepaddisconnected',()=>{desconectar();despertar()})
document.addEventListener('visibilitychange',()=>{desconectar();despertar()})
despertar()
