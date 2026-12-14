import {icono} from './instrumentos.js'
import {comenzar as crearVisitaLibre} from './visita.js'
import {teclado} from './teclas.js'
import {consultaFuero} from './fuero.js'
import {inventario} from './fachadas.js'
import {localizacion} from './direccion.js'
import {cuaderno} from './cuaderno.js'
import {lector,indice} from './lectura.js'
import {rozandoJamba} from './continuidad.js'
import {World,spawn,comienzo,restore,C,angle,bearing,people} from './motor.js'
import {Stage,names} from './escena.js'
import {iniciarPorte} from './porte.js'
import {totalModelos,edificiosListos} from './modelos.js'
import {estorbaLevante} from './recuperarLevante.js'
import {afectaMuretes} from '../Arte/Subida/Ladera/salvar.js'
import {afectaFernan} from './recuperarFernan.js'
import {usarTabicas} from './borde.js'
import {invadido,usarNube,main,hill,arranqueSubida,access,places,height,area,clamp,dist,wall,onStairs,clear,lerp} from './geo.js'
import {ficha,diario} from './mision.js'
import {sobreAdoquin} from './firme.js'
import {Sound} from './sonido.js'
import {oirAnimales} from './fauna.js'
import {chart,coordinates,lookup} from './mapa.js'
const $=n=>document.getElementById(n),sheet=$('sheet'),canvas=$('view')
const defaults={hide:"KeyU",up:'KeyW',down:'KeyS',left:'KeyA',right:'KeyD',run:'ShiftLeft',use:'KeyE',lead:'KeyR',map:'KeyM',aire:'KeyG',book:'KeyJ',rest:'KeyT',eye:'KeyV',settings:'KeyH'}
const keyName={hide:'Ocultar interfaz',up:'Avanzar',down:'Retroceder',left:'Izquierda',right:'Derecha',run:'Correr',use:'Interactuar',lead:'Ramal',map:'Mapa',aire:'Vista aérea',book:'Diario',rest:'Descansar',eye:'Vista',settings:'Ajustes'}
const storeKey='sepulveda.v2.',read=k=>{try{return JSON.parse(localStorage.getItem(storeKey+k))}catch{return null}}
const config=read('options')||{}
const opt={eco:false,porte:true,scale:1,cars:false,trees:true,light:true,debug:false,names:true,traces:false,ortho:false,gentle:false,eye:false,sound:true,size:1,limit:false,mapPhoto:false,...config,keys:{...defaults,...config.keys}}
if(!config.keys?.aire&&Object.values(config.keys||{}).includes('KeyG'))opt.keys.aire=[...'BOFZIKPNGQYX'].map(l=>'Key'+l).find(s=>!Object.values(opt.keys).includes(s))
const padAction={map:'Y',lead:'X',use:'A',eye:'RB',rest:'LB',book:'Vista',settings:'Menú',run:'RT',esc:'B'}
const key=id=>padMode&&padAction[id]||opt.keys[id].replace(/^Key/,'').replace('ShiftLeft','Mayús').replace('Space','Espacio')
const query=new URLSearchParams(location.search),qa=query.has('qa')
if(qa&&query.has('ahorro'))opt.eco=true
const audio=new Sound(),stage=new Stage(opt),fuero=consultaFuero()
const tecladoJuego=teclado()
let w=new World(),menu='',buttons=[],manualKey='',toastTime=0,clock=0,sceneDirty=true,uiTime=0,stored=false,first=true,checkpoint=null,tip='',lastSave=0,blockSave=false,nearby=[],choiceIndex=0,held=false,padLast=[],padMode=false,lastDay=1,usingGuide=false
// El reloj de representación no forma parte del guardado. Permite preguntar
// sin mover al resto de la fila, cambiar las existencias ni consumir jornada.
let elencoDe=null
function situacion(){
 if(elencoDe!==w){
  elencoDe=w
  stage.actuacion={dialogo:null,reloj:w.data.t,segundos:0}
 }
 return stage.actuacion
}
function replica(dialogo){
 const estado=situacion()
 estado.dialogo=dialogo;estado.segundos=0
 document.body.classList.toggle('conversa',!!dialogo)
}
function enEscena(){
 return !fuero.activo&&!registro?.activa&&w.data.s.escena==='calle'&&
  (!menu||menu==='pick'||(menu==='talk'&&situacion().dialogo!==null))
}
let ultimoGesto=-Infinity,arranque=Infinity
audio.enabled=opt.sound
function message(text,seconds=4){
 $('message').textContent=text;$('message').hidden=false;toastTime=clock+seconds
}
function write(k,data){
 try{localStorage.setItem(storeKey+k,JSON.stringify(data));return true}
 catch{if(!stored){stored=true;message('Almacenamiento bloqueado. Exporta la partida desde Ajustes.')}return false}
}
function save(k='auto'){
 if(checkpoint||blockSave)return false
 lastSave=clock
 return write(k,w.data)
}
function applyLayers(){
 if(w.configure(opt.cars,opt.trees))return
 if(!w.configure(false,opt.trees))opt.trees=false
 opt.cars=false;w.configure(false,opt.trees)
 message('Hay un personaje sobre la capa de 2023. Aléjate para poder activarla.',6)
}
let recienCargada=false
function resume(data){
 w=new World(restore(structuredClone(data)))
 recienCargada=true
 applyLayers();if(w.ajustePlano)message('Ajusté la posición a la nueva geometría de la calle. El encargo y la carga se conservan.',7)
 lastDay=w.data.s.dia;first=false;uiTime=0;sceneDirty=true;choiceIndex=0
}
if((!qa&&!read('auto'))||qa&&query.has('inicio')){
 const partida=comienzo();partida.lab=usarNube;w=new World(partida)
}
if(!qa&&read('auto')){
 try{resume(read('auto'))}catch{blockSave=true;message('Guardado incompatible. Carga una copia manual o inicia otra partida en Ajustes.',10)}
}
function settings(){applyLayers();write('options',opt);document.body.style.setProperty('--size',opt.size);stage.resize();toolbar();sceneDirty=true}
function button(label,fn,letter){
 buttons.push(fn)
 return '<button data-n="'+(buttons.length-1)+'"><i>'+(letter??(buttons.length<=9?buttons.length:'·'))+'</i><span>'+label+'</span></button>'
}
let lectura=null,planoActivo=null
function close(){
 replica(null)
 planoActivo?.liberar();planoActivo=null;lectura=null;sheet.onscroll=null
 if(w.data.s.escena!=='calle'){w.act('escena','volver');save()}
 menu='';sheet.hidden=true;sheet.innerHTML='';tecladoJuego.vaciar();manualKey='';buttons=[];sceneDirty=true;uiTime=0
}
function drawPanel(type,tag,name,fn,wide=false){
 replica(null)
 planoActivo?.liberar();planoActivo=null;lectura=null;sheet.onscroll=null
 if(document.pointerLockElement)document.exitPointerLock()
 held=false;tecladoJuego.vaciar();w.stop();menu=type;buttons=[];first=false;sceneDirty=true
 sheet.className=wide?'wide':type==='book'?'diario':''
 sheet.classList.toggle('mandos',['map','settings','keys','trials'].includes(type))
 sheet.innerHTML='<button class="close" title="Volver · Esc" aria-label="Volver">×</button><div class="cap">'+tag+'</div><h1>'+name+'</h1>'+fn()
 sheet.hidden=false;sheet.scrollTop=0;sheet.querySelector('.close').onclick=close
 for(let b of sheet.querySelectorAll('button[data-n]')){
  const fn=buttons[+b.dataset.n]
  b.onclick=()=>{audio.init();if(b.isConnected)fn()}
 }
 if(type==='book')lectura=lector(sheet)
 else if(padMode)sheet.querySelector('button[data-n]')?.focus()
 $('prompt').hidden=true;$('intro').hidden=true;$('message').hidden=true
}
const stamp=s=>String(Math.floor(s.minuto/60)).padStart(2,'0')+':'+String(Math.floor(s.minuto%60)).padStart(2,'0')
let delivering=null,hidden=false
function finishTransfer(cancel=false){
 if(!delivering)return
 const fn=delivering.done,destino=stage.porte.inspeccion.apartado?.destino
 stage.porte.liberar();stage.porte=null;delivering=null;stage.pisadas.soltar()
 tecladoJuego.vaciar();held=false;sceneDirty=true;uiTime=0
 if(cancel)message('Traslado cancelado. El saco sigue donde estaba.')
 else fn(destino)
}
function startTransfer(action,done){
 close()
 const carrying=action.startsWith('cargar')
 stage.pisadas.soltar()
 stage.porte=iniciarPorte(stage,w,action.slice(-2),carrying)
 if(!stage.porte.inspeccion.margen){
  stage.porte.liberar();stage.porte=null;sceneDirty=true
  message('Falta sitio para girarte con la carga. Aparta la mula unos pasos con el ramal y vuelve a intentarlo.',6)
  return
 }
 stage.pasoPorte=-stage.porte.preparar
 delivering={done,carrying,name:(carrying?'Cargando':'Entregando')+' el saco '+action.slice(-1),step:0}
 $('message').hidden=true
 audio.cloth(.065)
}
// La cola no sustituye al interlocutor de la misión. El jugador puede hablar
// con quien tenga delante aunque no haya aceptado el porte de Inés.
function preguntarFila(id,anotado=false){
 const v=w.enLaFila().find(c=>c.id===id)
 if(!v){close();message('Ya no está a tu alcance.');return}
 const rev=w.data.s.revision
 const f=ficha(w.data.s,id)
 drawPanel('talk','Plaza del Trigo  /  En la fila',f.nombre,()=>{
  let h='<p><small>Junto a ti · '+v.rasgo+'</small></p>'
  if(v.anotada)h+='<p class="answer">Elvira · '+v.pregunta+'</p>'
  h+='<p>'+f.texto+'</p>'
  if(anotado)h+='<p><small>Cuaderno de Elvira · Me han dicho</small></p>'
  for(const a of f.opciones)h+=button(a.texto,()=>{
   const r=w.act(id,a.id,rev)
   if(!r.ok){close();message(r.texto);return}
   save();audio.cloth(.052);preguntarFila(id,true)
  })
  if(w.enLaFila().length>1)h+=button('Oír a otra persona de la fila',elegirFila)
  if(w.nearby().includes('ines'))h+=button('Volver al puesto de Inés',()=>talk('ines'))
  return h+button('Seguir andando',close,'↩')
 })
 replica(id)
}
function elegirFila(){
 const fila=w.enLaFila()
 if(!fila.length){close();message('Acércate a la fila.');return}
 if(fila.length===1){preguntarFila(fila[0].id);return}
 drawPanel('pick','Plaza del Trigo  /  En la fila','¿Con quién hablas?',()=>
  fila.map(v=>button(v.nombre+' · '+v.rasgo+(v.anotada?' · Anotado':''),()=>preguntarFila(v.id))).join('')+
  (w.nearby().includes('ines')?button('Volver al puesto de Inés',()=>talk('ines')):'')+
  button('Seguir andando',close,'↩'))
}
function botonFila(){
 return w.enLaFila().length?button('Hablar con la gente de la fila',elegirFila):''
}
function talk(k,answer=''){
 const d=w.data,s=d.s,rev=s.revision
 const f=ficha(s,k,w.context(k)),person=people.includes(k),narr=s.escena!=='calle'
 drawPanel('talk',narr?'Escena del relato · ficción':k==='descanso'?'Tiempo y recua':person?'Los dos sacos  /  Conversación':'Los dos sacos  /  Inspección',f.nombre||'Elvira',()=>{
  let h=(answer?'<p class="answer">'+answer+'</p>':'')+'<p>'+f.texto+'</p>'
  if(k==='ines')h+='<p><small>'+w.state.horario+' · '+w.state.pan+' hogazas · '+w.state.cola+' en la fila</small></p>'
  for(const a of f.opciones){
   const destino=a.id==='pedirAyuda'&&!w.reunida()?
      (w.state.carga?' · Volver junto a la mula cargada':' · Que te traigan la mula'):''
   h+=button(a.texto+destino,()=>{
    const done=destinoMula=>{
    const r=w.act(k,a.id,rev);audio.chime(590,.017)
    if(r.ok){
     if(destinoMula){w.data.m=destinoMula.slice();w.ms=0;w.updateNPCs()}
     save();sceneDirty=true
    }
    if(w.data.s.escena!=='calle'){talk('escena',r.texto);return}
    if(r.amanecer||['volver','tomar','soltar','reunir','noche'].includes(a.id)||r.recuperar||r.volverMula||!r.ok){
      close();message((r.amanecer?'Día '+s.dia+' · ':'')+r.texto,6);return
    }
    talk(k,r.texto)
    }
    if(opt.porte&&/^(des)?cargarS[12]$/.test(a.id))startTransfer(a.id,done)
    else done()
   })
  }
  if(!narr&&['ines','grano','mula'].includes(k))h+=botonFila()
  if(!narr)h+=button('Seguir andando',close,'↩')
  if(s.hechos.AroAusente&&['lope','domingo','cuenta','escena'].includes(k))h+=button('Consultar el Fuero · El aro',()=>fuero.abrir(98),'§')
  return h
 })
 if(!narr&&person)replica(k)
}
const gateNear=()=>dist(w.data.p,[0,75.5])<6.4
function lab(){
 const d=w.data
 if(d.lab&&(gateNear()||dist(d.m,[0,75.5])<5)){
   message('Sal del entorno inmediato del arco con la mula antes de restituir el volumen original.');return
 }
 if(!d.lab&&(afectaMuretes(d)||afectaFernan(d.p,d.m,d.ma,d.s.ramal)||estorbaLevante(d)||rozandoJamba(d.p,C.radioElvira)||rozandoJamba(d.m,C.radioMula)||invadido(d.p,C.radioElvira)||invadido(d.m,C.radioMula))){
   close();message('Hay un obstáculo en esa posición. Aléjate antes de activar el ensayo.');return
 }
 w.stop();d.lab=!d.lab;applyLayers();close();save();message(d.lab?'Ensayo de arquitectura · Paso provisional en el Azogue.':'Referencia original del Catastro.')
}
function interact(){
 let candidates=w.nearby()
 if(w.data.s.ramal&&(candidates.length>1||w.enLaFila().length))candidates=candidates.filter(k=>k!=='mula')
 if(gateNear()&&!w.data.lab){
  drawPanel('gate','Parte 0591 · Catastro','Puerta del Azogue',()=>'<p>La maqueta cierra este paso. Para llegar a Domingo por el eje blanco puedes entrar en el ensayo. La forma y el gálibo son provisionales.</p>'+button('Entrar en el ensayo',lab)+candidates.map(k=>button(names[k],()=>talk(k))).join('')+button('Conservar la referencia',close))
 }else if(!candidates.length&&w.enLaFila().length)elegirFila()
 else if(!candidates.length)message('Acércate a una persona, un rastro o una cuenta. M abre el mapa.')
 else if(candidates.length===1)talk(candidates[0])
 else drawPanel('pick','A tu alcance','¿Qué buscas?',()=>candidates.map(k=>button(names[k]+' · '+dist(w.pos[k],w.data.p).toFixed(1)+' m',()=>talk(k))).join('')+botonFila())
}
function rope(){
 const d=w.data
 const r=w.act('mula',d.s.ramal?'soltar':'tomar')
 message(r.ok||r.escalera?r.texto:'Acércate a la mula o pide ayuda con '+key('rest')+'.',3);if(r.ok)save()
}
function notebook(){
 const s=w.data.s,l=diario(s,w.contextoDiario())
 drawPanel('book','Cuaderno de Elvira · Día '+s.dia,'Los dos sacos',()=>{
 let h=indice()
 h+='<div class="avisoLectura">'+(padMode?'Cruceta horizontal para cambiar de sección · Vertical para leer':'← → Secciones · Av Pág para seguir leyendo')+'</div>'
 if(s.deuda.elvira||s.resolucion!=='abierta'){
  const nota=s.deuda.elvira?'Debo a Sol un viaje.':s.resolucion==='publica'?'Lope restituyó los dos sacos.':s.resolucion==='silencio'?'Callé y perdí el adelanto.':'Inés recibió los dos sacos.'
  h+='<div class="memoria">'+nota+' <small>'+stamp(s)+'</small></div>'
 }
 for(const [k,n] of [['visto','He visto'],['dicho','Me han dicho'],['falta','Me falta']]){
  h+='<h2 id="diario_'+k+'">'+n+'</h2><ul>'+(l[k].length?l[k].map(u=>'<li>'+u+'</li>').join(''):'<li>Sin anotaciones.</li>')+'</ul>'
 }
 h+='<h2 id="diario_recua">La recua</h2><p>'+['S1','S2'].map((k,i)=>'Saco '+(i+1)+' · '+(s.hechos.MarcaCorral||s.sacos[k]!=='corral'?s.sacos[k]:'sin localizar')).join('<br>')+'</p><p>'+w.state.oferta+'</p>'
 return h+button('Consultar el mapa',mapMenu)+button('Cerrar el cuaderno',close)+
   '<h2 id="diario_fuentes">Fuentes históricas</h2><p><small>Del Trigo al Azogue · Otoño de 1300. Consulta opcional de una copia de principios del siglo XVI. Lo que leas aquí queda fuera del testimonio de Elvira.</small></p>'+button('Consultar el Fuero · El aro',()=>fuero.abrir(98),'§')
 })
}
function march(line,dir){
 if(line.near(w.data.p).d>4.5){message('Acércate primero al trazado del mapa.');return}
 if(line!==main&&w.data.s.ramal){message('Suelta el ramal antes de subir.');return}
 close();w.startWalk(line,dir);usingGuide=true
 message('Marcha asistida · Usa las teclas de movimiento para desviarte.',3)
}
let registro,origenFicha
const visita=cuaderno(stage,()=>{
 if(registro?.pendiente){
  menu=origenFicha;sheet.hidden=false
  $('veil').hidden=hidden;draw(0,true);registro.abrir(w.data.p)
 }else{close();$('veil').hidden=hidden;draw(0,true)}
})
function verFachada(codigo){
 const foto=codigo.startsWith('F')
 const i=(foto?visita.fotos:visita.vistas).findIndex(v=>v.id===codigo)
 if(i<0){registro.abrir(w.data.p);return}
 origenFicha=menu;sheet.hidden=true;menu='vista';tecladoJuego.vaciar();held=false;sceneDirty=false
 visita.abrir(i,foto)
}
function fichaUrbana(p){
 registro??=inventario({ver:verFachada})
 registro.abrir(w.data.p,p)
}
function abrirVisita(fotos=false){
 close();menu='vista';tecladoJuego.vaciar();held=false;sceneDirty=false
 visita.abrir(undefined,fotos===true)
}
let vuelo=null
function volar(){
 if(menu&&menu!=='map'||w.data.s.escena!=='calle'||delivering||!$('load').hidden)return
 if(document.pointerLockElement)document.exitPointerLock()
 if(menu==='map')close()
 vuelo??=crearVisitaLibre(stage,()=>{
  tecladoJuego.vaciar();menu='';sceneDirty=true;uiTime=0
  stage.resize();prev=accum=0
  if(!vivo)draw(0,true)
 })
 held=false;tecladoJuego.vaciar();menu='aire';sceneDirty=false
 vuelo.abrir(w.data.p,w.data.yaw)
}
function mapMenu(){
 const d=w.data
 drawPanel('map','Sepúlveda   /   ETRS89 · UTM 30N · Norte arriba','Mapa',()=>{
   let h='<div class="layout"><div><canvas width="920" height="920" id="map" aria-label="Mapa del pueblo con los recorridos de marcha"></canvas><div id="jOrientar">'+['cerca','vista','mas','menos'].map((k,i)=>'<button id="j'+['Norte','Villa','Mas','Menos'][i]+'" title="'+['Mi posición','Villa completa','Acercar','Alejar'][i]+'" aria-label="'+['Mi posición','Villa completa','Acercar','Alejar'][i]+'">'+icono(k)+'</button>').join('')+'</div><div id="jEscala"></div><footer id="point">'+coordinates(d.p)+' · Pulsa una huella para marcarla</footer></div><div>'
   h+='<button id="abrirVuelo"><i>'+key('aire')+'</i><span>Visita libre desde el aire y a pie</span></button>'
   h+='<small>La flecha turquesa muestra tu posición. Arrastra para recorrer y usa la rueda para acercar. Los encuentros son ficticios.</small><h2>Marcha asistida</h2>'
   let count=0
   for(const [line,fwd,back] of [[main,'Hacia Azogue y museo','Volver al Trigo'],[access,'Conde y pie de la subida','Bajar a Los Fueros'],[hill,'Subir a El Salvador','Bajar a la calle del Conde']]){
    let n=line.near(d.p)
    if(n.d<4.5){if(n.m<line.length-.25)h+=button(fwd,()=>march(line,1));if(n.m>.25)h+=button(back,()=>march(line,-1));count++}
   }
   if(!count)h+='<p>Acércate a la ruta del Trigo, al acceso por el Conde o al eje de la subida.</p>'
   h+='<h2>Capas y pruebas</h2>'+button(opt.mapPhoto?'Ver plano':'Ver ortofoto de julio de 2023',()=>{opt.mapPhoto=!opt.mapPhoto;mapMenu()})
   h+=button(d.lab?'Restituir la maqueta original':'Probar el paso del Azogue y los frentes en estudio',lab)
   h+=button(opt.traces?'Ocultar guías en la calle':'Mostrar guías en la calle',()=>{opt.traces=!opt.traces;settings();mapMenu()})
   h+=button('Comparar fachadas a pie de calle',abrirVisita)+button('Fotos reales y modelo 3D',()=>abrirVisita(true))
   h+=button('Ensayos separados de movimiento',trials)
   h+=button('Buscar una fachada',()=>fichaUrbana(),'⌖')
   if(!checkpoint)h+=button(usarNube?'Recargar con el MDT05 original':'Recargar con el relieve LiDAR 2025',()=>{
    if(!save())return
    const u=new URL(location.href)
    if(usarNube)u.searchParams.set('mdt05','1');else u.searchParams.delete('mdt05')
    location.href=u.href
   })
   if(!checkpoint&&usarNube){
    h+=button(usarTabicas?'Subida · Comparar con el perfil continuo':'Subida · Ensayar cinco cantos de piedra',()=>{
     if(!save())return
     const u=new URL(location.href)
     if(usarTabicas)u.searchParams.set('perfilContinuo','1');else u.searchParams.delete('perfilContinuo')
     location.href=u.href
    })
    h+='<small>La vista se recarga. La posición de los cinco cantos es aproximada. Falta contar y medir los peldaños en la calle.</small>'
   }
   if(d.lab)h+=button((opt.trees?'Ocultar':'Ver')+' vegetación de los vuelos de 2023 y 2025',()=>{opt.trees=!opt.trees;settings();mapMenu()})
   if(d.lab)h+=button((opt.cars?'Ocultar':'Ver')+' aparcados de 2023',()=>{opt.cars=!opt.cars;settings();mapMenu()})
   h+='<footer>La Subida El Salvador parte de la calle del Conde. Desde el Trigo, sigue Los Fueros hacia el oeste y gira al norte por las escaleras. La línea rosa corta bajo el Azogue indica el paso de ensayo, ajustado a las jambas visibles en 2025. El eje de la calle permanece dibujado.</footer>'
   return h+'</div></div><footer>Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es · MDT05 y PNOA MA 2023 · IGN / SCNE · CC BY 4.0 · Dirección General del Catastro, 40227 · © OpenStreetMap contributors, ODbL 1.0</footer>'
 },true)
 $('abrirVuelo').onclick=volar
 const can=$('map')
 planoActivo=chart(can,w,true,opt.mapPhoto)
 can.addEventListener('lugar',ev=>{
  const p=ev.detail
  const abrir=document.createElement('button'),marca=document.createElement('button')
  abrir.textContent='Ver el tramo más cercano  →';abrir.onclick=()=>fichaUrbana(p)
  marca.textContent=w.marcaMapa?'Mover la marca':'Marcar aquí'
  marca.onclick=()=>{
   w.marcaMapa={p:p.slice()};planoActivo.pintar();sceneDirty=true
   marca.textContent='Quitar marca'
   marca.onclick=()=>{w.marcaMapa=null;planoActivo.pintar();sceneDirty=true;marca.remove()}
  }
  $('point').replaceChildren(lookup(p)+' · '+localizacion(p),marca,abrir)
 })
 if(w.marcaMapa){
  const quitar=document.createElement('button')
  quitar.textContent='Quitar marca · '+Math.round(dist(w.marcaMapa.p,w.data.p))+' m'
  quitar.onclick=()=>{w.marcaMapa=null;planoActivo.pintar();sceneDirty=true;quitar.remove()}
  $('point').append(quitar)
 }
}
function trial(line,dir){
 if(!checkpoint){save();checkpoint=structuredClone(w.data)}
 const a=spawn();a.lab=true;a.entry=-1;a.p=(line===hill&&dir===1)?arranqueSubida.slice():line.at(dir===1?.4:line.length-.3);a.a=a.yaw=line===hill&&dir===1?-1.145:bearing(a.p,line.at(dir===1?2:line.length-2))
 if(line===main){a.p=main.at(2.16);a.s.ramal=true}
 w=new World(a);applyLayers();close();march(line,dir);opt.traces=true
}
function exitTrial(){if(checkpoint){resume(checkpoint);checkpoint=null;opt.traces=false;close();message('Has regresado a tu partida.');toolbar()}}
function trials(){
 drawPanel('trials','Movimiento · Sin guardar','Ensayos de recorrido',()=>'<p>Tu partida queda en pausa. Prueba los ejes cartográficos a velocidad de marcha y toma el control en cualquier momento.</p>'+button('Trigo → Azogue con el ramal',()=>trial(main,1))+button('Subida El Salvador · Ascenso',()=>trial(hill,1))+button('Subida El Salvador · Descenso',()=>trial(hill,-1))+(checkpoint?button('Regresar a la partida',exitTrial):button('Volver al mapa',mapMenu)))
}
function exportSave(){
 const url=URL.createObjectURL(new Blob([JSON.stringify(w.data)],{type:'application/json'})),a=document.createElement('a')
 a.href=url;a.download='Elvira-dia-'+w.data.s.dia+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)
}
function importSave(){
 let input=document.createElement('input');input.type='file';input.accept='.json'
 input.onchange=async()=>{try{
  const file=input.files[0];if(!file||file.size>1500000)throw Error()
  const data=JSON.parse(await file.text());restore(data)
  if(/<|>|&/.test(JSON.stringify(data)))throw Error()
  resume(data);blockSave=false;close();save();if(!w.ajustePlano)message('Partida restaurada.')
 }catch{message('No se pudo leer esa partida.')}}
 input.click()
}
function controlMenu(){
 drawPanel('keys','Teclado y ratón','Controles',()=>{
   return '<p><small>Arrastra el ratón o usa las flechas horizontales para mirar. Rueda para acercar la cámara. Pulsa una acción para reasignarla.</small></p><div class="grid">'+Object.keys(defaults).map(k=>button(keyName[k]+'<span class="separador"> · </span><kbd>'+opt.keys[k].replace(/^Key/,'').replace('ShiftLeft','Mayús').replace('Space','Espacio')+'</kbd>',()=>{manualKey=k;$('sheet').querySelector('h1').textContent='Pulsa una tecla o Esc para cancelar'},'›')).join('')+'</div><p><small>Mando estándar · Stick izquierdo para moverte, derecho para mirar, A para hablar, B para volver, X para el ramal, Y para el mapa y gatillo derecho para correr. Cruceta para elegir.</small></p>'+button('Restablecer teclas',()=>{opt.keys={...defaults};settings();controlMenu()})+button('Volver a ajustes',options)
 })
}
function options(){
 drawPanel('settings','El peso del agua · Pausa','Ajustes y partida',()=>{
  let h='<small>WASD para moverte, Mayús para correr y ratón pulsado para mirar. El juego guarda al actuar y cada cinco segundos.</small>'
  h+=button('Controles y reasignación',controlMenu)
  if(checkpoint)h+=button('Regresar a mi partida',exitTrial)
  else{
   h+=button('Guardar copia manual',()=>{
    const ok=save('manual')
    if(ok)options()
    message(ok?'Copia guardada.':'No se pudo guardar.')
   })
   if(read('manual'))h+=button('Recuperar copia manual',()=>{resume(read('manual'));blockSave=false;close();save()})
   h+='<div class="grid">'+button('Exportar JSON',exportSave)+button('Importar JSON',importSave)+'</div>'
   h+=button('Nueva partida…',()=>drawPanel('reset','Conserva tu copia manual','¿Volver al primer día?',()=>'<p>Se reemplazará el autoguardado.</p>'+button('Empezar de nuevo',()=>{w=new World(comienzo());w.data.lab=usarNube;applyLayers();blockSave=false;close();first=true;arranque=Infinity;save()})+button('Cancelar',options)))
  }
  h+=button('Ensayos de movimiento',trials)
  h+=button('Comparar fachadas a pie de calle',abrirVisita)+button('Fotos reales y modelo 3D',()=>abrirVisita(true))
  h+='<h2>Presentación</h2>'
  for(const [k,label] of Object.entries({names:'Rótulos de proximidad',porte:'Animar la carga y descarga',sound:'Sonido',gentle:'Cámara suave',eye:'Vista a 1,65 m',debug:'Colisión y ejes',ortho:'PNOA en el terreno central',light:'Sombras solares',limit:'Límite de 30 fps'}))h+='<label>'+label+'<input type="checkbox" data-id="'+k+'" '+(opt[k]?'checked':'')+'></label>'
  for(const [k,label,min,max] of [['size','Texto',.85,1.5],['scale','Resolución',.45,1.25]])h+='<label>'+label+'<input type="range" min="'+min+'" max="'+max+'" step=".05" data-id="'+k+'" value="'+opt[k]+'"></label>'
  h+='<label>Ahorro gráfico<input type="checkbox" data-id="eco" '+(opt.eco?'checked':'')+'></label><small>Usa luz sencilla y hasta el 60 % de resolución, sin sombras solares. Al volver a abrir el juego con el ahorro activado se cargan también texturas más ligeras.</small>'
  h+='<footer>Sepúlveda de hoy. Una historia de 1300 · Formas provisionales. Consulta las fuentes, licencias y alcance en el proyecto.</footer>'
  return h
 })
 for(const b of sheet.querySelectorAll('input'))b.onchange=()=>{
   opt[b.dataset.id]=b.type==='checkbox'?b.checked:+b.value
   audio.set(opt.sound);settings()
 }
}
const actions={hide:()=>{hidden=!hidden;$('veil').hidden=hidden;sceneDirty=true},map:mapMenu,book:notebook,rest:()=>talk('descanso'),settings:options,use:interact,lead:rope,eye:()=>{opt.eye=!opt.eye;settings()}}
function toolbar(){
 $('tools').innerHTML=Object.entries({map:'Mapa',aire:'Volar',book:'Diario',rest:'Descanso',settings:'Ajustes'}).map(([k,label])=>'<button data-k="'+k+'" title="'+label+' ('+key(k)+')" aria-label="'+label+'">'+icono(({map:'mapa',aire:'aire',book:'libro',rest:'dormir',settings:'ajustes'})[k])+'<span>'+label+'</span><kbd>'+key(k)+'</kbd></button>').join('')
 for(const b of $('tools').children)b.onclick=()=>press(b.dataset.k)
}
function select(delta){
 const bx=[...sheet.querySelectorAll('button[data-n],input:not([type=hidden])')];if(!bx.length)return
 const i=bx.indexOf(document.activeElement)
 bx[(i<0?0:(i+delta+bx.length)%bx.length)].focus()
}
function press(k){
 if(menu==='aire')return
 if(registro?.activa){registro.mando(k);return}
 if(fuero.activo){fuero.mando(k);return}
 if(menu==='vista'){visita.cambio(k==='eye'?'KeyL':k);return}
 if(manualKey&&padMode){
  if(k==='esc'){manualKey='';controlMenu()}
  return
 }
 if(k==='aire'){volar();return}
 audio.init()
 if(delivering){if(k==='esc'||k==='use')finishTransfer(k==='esc');return}
 if(k==='esc'){if(menu)close();else if(checkpoint)exitTrial();else if(w.follow)w.stop();else options();return}
 if(menu){
  if(menu==='book'&&lectura?.mando(k))return
  const el=sheet.querySelector('button[data-n]:focus,input:focus')
  if(k==='left'||k==='right'){
   if(el?.type==='range'){
    if(k==='left')el.stepDown();else el.stepUp()
    el.dispatchEvent(new Event('change'))
   }
   return
  }
  if(k==='use'){
   if(el?.type!=='range')(el||sheet.querySelector('button[data-n]'))?.click()
   return
  }
  if(k==='up'||k==='down'){select(k==='up'?-1:1);return}
  if(w.data.s.escena!=='calle')return
  if(k==='book'||k==='map'||k==='settings'||k==='rest'){
   if(menu===k||k==='rest'&&menu==='talk'){close();return}
  }else return
 }
 if(actions[k])actions[k]()
}
$('mini').onclick=()=>press('map');$('prompt').onclick=()=>press('use')
addEventListener('keydown',e=>{
 if(menu==='aire')return
 if(e.ctrlKey||e.metaKey||e.altKey)return
 if(registro?.activa)return
 let code=e.code
 if(fuero.activo){if(code==='Escape'){e.preventDefault();fuero.salir()}return}
 if(menu==='vista'){
  if(e.target===$('estacion')&&['ArrowUp','ArrowDown','Enter','Space'].includes(code))return
  if(e.target===$('separar')&&['ArrowLeft','ArrowRight'].includes(code))return
  if(visita.cambio(code))e.preventDefault()
  return
 }
 if(manualKey){
  e.preventDefault()
  if(code!=='Escape'&&!/^(Digit|Arrow|F\d|Tab|Enter)/.test(code)){
    let other=Object.keys(opt.keys).find(k=>opt.keys[k]===code)
    if(other)opt.keys[other]=opt.keys[manualKey]
    opt.keys[manualKey]=code;settings()
  }
  manualKey='';controlMenu();return
 }
 if(padMode){padMode=false;toolbar()}
 if(menu==='book'&&lectura?.tecla(code)){e.preventDefault();return}
 const k=Object.keys(opt.keys).find(k=>opt.keys[k]===code)
 if(k||code==='Escape'||code.startsWith('Arrow'))e.preventDefault()
 if(e.repeat)return
 if(menu&&/^Digit[1-9]$/.test(code)){buttons[+code.slice(-1)-1]?.();return}
 if(code==='Escape'){press('esc');return}
 if(menu&&['ArrowLeft','ArrowRight'].includes(code)&&document.activeElement?.type==='range'){press(code==='ArrowLeft'?'left':'right');return}
 if(menu&&['ArrowUp','ArrowDown'].includes(code)){select(code==='ArrowUp'?-1:1);return}
 if(menu&&code==='Enter'&&document.activeElement===document.body){press('use');return}
 if(!menu)tecladoJuego.registrar(code,true,e.timeStamp)
 if(k)press(k)
})
addEventListener('keyup',e=>{if(menu==='aire')return;tecladoJuego.registrar(e.code,false,e.timeStamp)})
addEventListener('blur',()=>{tecladoJuego.vaciar();held=false;save()})
addEventListener('pagehide',()=>save())
addEventListener('resize',()=>{if(menu==='aire')return;stage.resize();sceneDirty=true})
document.addEventListener('visibilitychange',()=>{if(document.hidden){save();tecladoJuego.vaciar();held=false}})
addEventListener('pointerdown',()=>{if(padMode){padMode=false;toolbar()}},true)
canvas.oncontextmenu=e=>e.preventDefault()
canvas.onpointerdown=e=>{
 if(menu==='aire'||delivering)return
 if(menu){if(w.data.s.escena==='calle')close();return}
 audio.init();held=true;canvas.setPointerCapture(e.pointerId)
 tecladoJuego.puntero(e.timeStamp,'inicio')
}
canvas.onpointermove=e=>{
 if(!held||menu)return
 const gestos=e.getCoalescedEvents?.()
 if(gestos?.length>1&&gestos.reduce((x,g)=>x+g.movementX,0)===e.movementX&&gestos.reduce((y,g)=>y+g.movementY,0)===e.movementY){
   for(const g of gestos)tecladoJuego.puntero(g.timeStamp,'giro',g.movementX,g.movementY)
 }else tecladoJuego.puntero(e.timeStamp,'giro',e.movementX,e.movementY)
}
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{
 if(held)tecladoJuego.puntero(e.timeStamp,'fin')
 held=false
}
canvas.onwheel=e=>{if(!menu&&!delivering)tecladoJuego.puntero(e.timeStamp,'rueda',0,e.deltaY)}
function input(dt,keys=tecladoJuego.ahora,instante=Infinity){
 const mira=tecladoJuego.mirar(instante,w.data)
 let gp
 try{gp=Array.from(navigator.getGamepads?.()||[]).find(p=>p&&p.connected!==false&&p.mapping==='standard')}catch{}
 const axis=i=>gp&&Math.abs(gp.axes[i])>.15?gp.axes[i]:0
 if(gp){
  const next=gp.buttons.map(b=>b.pressed)
  if(!padMode&&(next.some(Boolean)||[0,1,2,3].some(i=>axis(i)!==0))){padMode=true;toolbar();audio.init()}
  for(const [i,k] of [[0,'use'],[1,'esc'],[2,'lead'],[3,'map'],[8,'book'],[9,'settings'],[12,'up'],[13,'down'],[14,'left'],[15,'right'],[4,'rest'],[5,'eye']])if(next[i]&&!padLast[i]){padMode=true;press(k)}
  padLast=next
 }else{
  if(padMode){padMode=false;toolbar()}
  padLast=[]
 }
 const val=k=>keys[opt.keys[k]]?1:0
 const turn=2*((+!!keys.ArrowRight)-(+!!keys.ArrowLeft))+axis(2)*2.5
 if(!menu&&!delivering)w.data.pitch=clamp(w.data.pitch+(axis(3)+(+!!keys.ArrowDown)-(+!!keys.ArrowUp))*dt,-.42,1.05)
 return {x:val('right')-val('left')+axis(0),y:val('up')-val('down')-axis(1),run:val('run')||keys.ShiftRight||padLast[7],look:mira||!!turn,turn}
}
function hud(force=false){
 const d=w.data,s=d.s
 $('hud').hidden=s.escena!=='calle'||hidden&&!menu
 document.body.classList.toggle('transfer',!!delivering)
 if(delivering){
  $('hint').textContent=key('use')+'  Completar   ·   '+(padMode?'B':'Esc')+'  Cancelar'
  $('inventory').textContent=stage.pasoPorte<0?'Haciendo sitio junto a la mula':delivering.name+' · '+Math.floor(100*stage.pasoPorte/stage.porte.duracion)+' %'
  $('prompt').hidden=$('intro').hidden=$('message').hidden=true
  return
 }
 if(!force&&uiTime>clock){
   if(first&&arranque<Infinity){
     const u=clamp((arranque+.185-d.t)/.185,0,1)
     $('intro').style.opacity=u
     if(!u)$('intro').hidden=true
   }
   return
 }
 uiTime=clock+.12
 $('period').textContent='Sepúlveda   ·   Día '+s.dia+'   /   '+stamp(s)
 $('where').textContent=area(d.p)
 chart($('compass'),w)
 $('inventory').textContent=checkpoint?'Ensayo  /  Esc para volver':s.ramal?'Ramal  ·  '+w.state.carga+' de 2 sacos':s.resolucion!=='abierta'?'Día '+s.dia+'  /  '+w.state.pan+' hogazas':s.pacto?'Porte de Sol · '+w.state.entregados+' de 2 entregados':'I   /   Los dos sacos'
 $('hint').textContent=w.follow?'En marcha · Desvíate con '+key('left')+' o '+key('right'):s.ramal?key('lead')+'  Soltar la mula':padMode?'Stick izq.  Andar   ·   Stick der.  Mirar   ·   RT  Correr':d.t<24?['up','left','down','right'].map(key).join('')+'  Andar   ·   Arrastra para mirar':key('use')+'  Interactuar    ·    '+key('lead')+'  Ramal'
 const enSubida=onStairs(d.p)&&hill.near(d.p).d<1.25
 $('tech').textContent=(d.lab?'Ensayo · geometría provisional':'Maqueta catastral')+'  ·  '+(opt.debug?coordinates(d.p):enSubida&&usarTabicas?'Subida · 5 cantos de ensayo · Recuento pendiente':onStairs(d.p)?((usarNube?'Perfil LiDAR':'Perfil MDT05')+' · Peldaños por medir'):((usarNube?'LiDAR 2025 + ':'')+'MDT05 IGN  /  Catastro  /  © OpenStreetMap'))
 const n=w.nearby().filter(k=>!(k==='mula'&&s.ramal))
 const cola=!n.length&&w.enLaFila().length>0
 $('prompt').hidden=!!menu||!n.length&&!cola&&!(gateNear()&&!d.lab)
 $('prompt').innerHTML='<kbd>'+key('use')+'</kbd>'+(gateNear()&&!d.lab?'Probar el paso':cola?'Hablar con la gente de la fila':n.length>1?'Elegir · '+n.map(k=>names[k]).join(' / '):n[0]==='mula'?'Mula · '+key('lead')+' Tomar el ramal':names[n[0]]||'')
 const finTitulo=Math.min(3.9,arranque+.185)
 $('intro').hidden=!!menu||!first||d.t>finTitulo||!$('prompt').hidden
 $('intro').style.opacity=clamp(Math.min((3.9-d.t)*1.25,(finTitulo-d.t)/.185),0,1)
 if(clock>toastTime)$('message').hidden=true
 if(w.info&&w.info!==tip)message(w.info)
 tip=w.info
}
function tick(dt,u){
 clock+=dt
 if(enEscena()){
   const estado=situacion()
   estado.reloj+=dt
   if(estado.dialogo)estado.segundos+=dt
 }
 if(delivering){
   const t=stage.pasoPorte,marks=stage.porte.inspeccion.marcas
   stage.pasoPorte+=dt
   if(marks.cascos?.some(v=>v>=t&&v<stage.pasoPorte))audio.casco(0,.68,0)
   if(t<marks.toma&&stage.pasoPorte>=marks.toma)audio.cloth(.19)
   if(t<marks.deja&&stage.pasoPorte>=marks.deja)audio.drop()
   if(marks.pisadas?.some(v=>v>=t&&v<stage.pasoPorte))audio.foot(false,.72)
   if(stage.pasoPorte>=stage.porte.duracion)finishTransfer()
   return
 }
 if(!menu){
   // Si se vuelve con el control en reposo, la inercia guardada no debe
   // arrastrar a Elvira. Si se sostiene la marcha se conserva la zancada.
   if(recienCargada){
    if(!u?.x&&!u?.y&&!w.follow)w.stop()
    recienCargada=false
   }
   if(qa)applyLayers()
   if(first&&(u?.x||u?.y))arranque=Math.min(arranque,w.data.t)
   w.step(dt,u)
   const apoyos=stage.pisadas.avanzar(w)
   const {p,m,yaw,t}=w.data
   audio.tick(dt,t,height(p),w.speed,w.ms,dist(m,p),Math.sin(bearing(p,m)-yaw),!!wall(p,1.9,w.data.lab),onStairs(p)||w.data.lab&&sobreAdoquin(p),Math.min(...[1,2,3].filter(i=>!w.data.s.ovejas.includes('oveja'+i)).map(i=>dist(p,places['oveja'+i]))),apoyos)
   oirAnimales(audio,w,dt)
   if(clock-lastSave>5&&!qa)save()
 }
}
function draw(dt=1/60,cameraReady=false){
 if(menu==='aire')return
 if(menu==='vista'){visita.pintar();sceneDirty=false;return}
 situacion()
 stage.draw(w,dt,menu,cameraReady||!!menu);hud(qa||sceneDirty);sceneDirty=false
}
function frame(time){
 requestAnimationFrame(frame)
 if(document.hidden||menu==='aire'){prev=0;accum=0;return}
 if(opt.limit&&time-prev<32)return
 const delta=prev?Math.min(.24,(time-prev)/1000):1/60;prev=time
 if(menu&&!sceneDirty&&!enEscena())input(0)
 if(menu&&!sceneDirty&&!enEscena()){if(clock>toastTime)$('message').hidden=true;clock+=delta;return}
 accum+=delta
 // La cámara sigue la misma secuencia de pasos que los pies y el ramal.
 // Evita saltos sobre los hombros al dibujar varios pasos en un solo cuadro.
 while(accum>=1/60-1e-10){
  const instante=time-(accum-1/60)*1000
  const u=input(1/60,tecladoJuego.muestra(instante),instante)
  tick(1/60,u)
  if(!menu&&w.data.s.escena==='calle')w.camera(1/60,opt.eye,opt.gentle)
  accum-=1/60
 }
 // Un menú de conversación no necesita dibujarse al ritmo del monitor.
 if(menu&&!sceneDirty&&time-ultimoGesto<(opt.eco?65:32))return
 ultimoGesto=time
 draw(delta,true)
}
let prev=0,accum=0
settings()
if(w.data.s.escena!=='calle')talk('escena')
if(qa){
 window.game={visita,fuero,get registro(){return registro},totalModelos,get w(){return w},get menu(){return menu},stage,main,hill,arranqueSubida,access,opt,audio,applyLayers,resume,spawn,draw,tick,hud,press,close,trial,save,read,frame,input,run(n,u={}){for(let i=0;i<n;i++)tick(1/60,u);draw(Math.max(1,n)/60)}}
}
const vivo=!qa||query.has('live')
if(!vivo)draw()
let preparados=0
const aviso=$('load').querySelector('small')
Promise.all(edificiosListos.map(promesa=>promesa.then(omitida=>{
 preparados++
 if(aviso)aviso.textContent=preparados===totalModelos?'Abriendo la partida…':'Situando edificios · '+preparados+' de '+totalModelos
 return omitida
}))).then(ids=>{
 const faltan=ids.filter(id=>id!==null)
 if(faltan.length)message('Han quedado sin cargar '+faltan.length+' lotes de arquitectura. Se conserva la maqueta de referencia.',9)
 // Un solo fotograma de preparación, sin avanzar el tiempo de la partida.
 if(vivo)draw()
 $('load').hidden=true
 if(vivo)requestAnimationFrame(frame)
}).catch(err=>{
 $('load').textContent='No se ha podido preparar la partida. '+err.message
 console.error(err)
})
