import {T,V,Q,tau,tope} from './taller.mjs'
import {Ensayo,DT,ESTADOS,ESCENAS} from './control.mjs'
import {Calles,Arquitectura,area,mapa,pasoLab,galiboPuerta,distancia} from './calles.mjs'
import {costado} from './arriera.mjs'
import {absoluto,relativo,suelo} from './apoyo.mjs'
import {Mirada} from './camara.mjs'
import {landscape} from '../../PrototipoWeb/paisaje.js'
import {flight} from '../../PrototipoWeb/vuelo.js'
import {totalModelos} from '../../PrototipoWeb/modelos.js'
import {visibilidad} from '../../PrototipoWeb/visibilidad.js'
import {huellaSombra,apoyar} from '../../PrototipoWeb/sombraContacto.js'
import {materialesLigeros,paseUnico} from '../../PrototipoWeb/ahorro.js'
const id=s=>document.getElementById(s)
const opciones=new URLSearchParams(location.search),qa=opciones.has('qa')
const escena=new T.Scene(),camara=new T.PerspectiveCamera(42.56,innerWidth/innerHeight,.052,740)
const lienzo=id('vista')
const motor=new T.WebGLRenderer({canvas:lienzo,antialias:!opciones.has('simple'),alpha:false,powerPreference:'high-performance',preserveDrawingBuffer:qa})
const filtro=visibilidad(motor,escena,camara)
let listo=false,pause=false,rapido=opciones.has('ligero')
let simulacion,mirada,numero=0,t0=performance.now(),cuenta=0,medio=0,acumulado=0
let soporteAnimal,soportePersona
const pulsadas=new Set()
const toques={w:['KeyW','ArrowUp'],s:['KeyS','ArrowDown'],a:['KeyA','ArrowLeft'],d:['KeyD','ArrowRight'],
 trote:['ShiftLeft','ShiftRight'],freno:['Space']}
const botones=()=>Object.fromEntries(Object.entries(toques).map(([k,alternativas])=>[k,alternativas.some(b=>pulsadas.has(b))]))
const barra=id('barra')
barra.max=totalModelos
addEventListener('modeloPreparado',()=>{
 barra.value=++numero
 id('lectura').textContent='Edificios y mobiliario · '+numero+' / '+totalModelos
 if(numero===totalModelos){
  id('lectura').textContent='Comprobando los gálibos de la calle…'
  requestAnimationFrame(preparar)
 }
})
const luz=landscape(escena,motor),vuelo=flight(escena)
const ahorro=materialesLigeros(motor,escena,camara),dibujar=paseUnico(motor)
function dimensiones(){
 const k=Math.min(rapido?.68:1,(rapido?1066:1866)/innerWidth)
 motor.setPixelRatio(1)
 motor.setSize(Math.round(innerWidth*k),Math.round(innerHeight*k),false)
 camara.aspect=innerWidth/innerHeight;camara.updateProjectionMatrix()
}
function contacto(n,ancho,fondo){
 const r=new T.Group()
 r.userData.apoyos=Array.from({length:n},()=>new T.Object3D())
 const mancha=huellaSombra(r,ancho,fondo)
 escena.add(mancha)
 return (base,apoyos)=>{
  if(!base){mancha.visible=false;return}
  r.position.copy(base.p);r.rotation.y=-base.a
  const inv=base.q.clone().invert()
  for(let i=0;i<n;i++){
   const destino=r.userData.apoyos[i],nudo=apoyos[i]
   destino.position.copy(relativo(base,absoluto(simulacion.base,nudo.p)))
   destino.quaternion.copy(inv).multiply(simulacion.base.q).multiply(nudo.q)
   destino.rotation.reorder('YXZ')
  }
  apoyar(mancha,r,(x,z)=>{
   const p=absoluto(base,V(x,0,z))
   return suelo(p.x,p.z)-base.p.y
  })
  if(n===2)mancha.material.uniforms.masa.value=simulacion.aPie?.39:.39*tope(1.84-simulacion.contactos.clave)
 }
}
function telemetria(){
 const e=simulacion,r=e.protagonista,p=mapa(r),q=pasoLab.near(p)
 const si=Math.sin(r.a)*.53,co=Math.cos(r.a)*.53
 const pendiente=(suelo(r.p.x+si,r.p.z-co)-suelo(r.p.x-si,r.p.z+co))/1.06
 const info=motor.info.render
 return {escena:e.escena,modo:e.modo,t:e.t,fase:e.clave,rapido,pausa:pause,orientacion:r.a,
  guiada:e.guiada,numero,caras:info.triangles,llamadas:info.calls,carga:e.calles.frentes.originales,
  este:437250+p[0],norte:4572050+p[1],z:900+r.p.y,pk:q.m,pendiente,
  lugar:area(p),aPie:e.aPie,aire:e.marchaActual,apoyos:e.marcha.cascos.filter(c=>!c.vuelo).length,
  distancia:distancia(e.base,e.peon),velocidad:e.aPie&&e.modo!=='retorno'?e.vp:e.v,galibo:galiboPuerta,
  ultima:e.ultima,aviso:e.aviso,brazo:mirada.brazo,camara:mirada.ojo.toArray(),ojo:mirada.alturaOjo}
}
const decimal=(v,d=1)=>Number(v).toFixed(d).replace('.',',')
function estado(){
 const e=simulacion,d=telemetria()
 id('lugar').textContent=d.lugar
 const estado=d.modo==='silla'?d.aire:ESTADOS[d.modo]
 id('situacion').textContent=estado
 id('ritmo').textContent=decimal(Math.abs(d.velocidad))+' m/s   ·   '+(d.pendiente>0?'+':'')+decimal(100*d.pendiente)+' %'+
  (d.guiada?'   ·   Guía':'')+(rapido?'   ·   Ligero':'')
 let mensaje=d.aviso
 if(!mensaje&&d.modo==='pie'&&d.distancia<2.9)mensaje='Monta por el lado izquierdo de Castaña.'
 if(!mensaje&&d.modo==='pie'&&d.distancia>5)mensaje='Puedes llamar a Castaña desde aquí.'
 if(!mensaje&&d.modo==='retorno')mensaje='Castaña está a '+decimal(d.distancia)+' metros.'
 if(!mensaje&&d.modo==='silla'&&d.pk>157&&d.pk<178)mensaje='El Azogue. Desmonta antes de cruzar.'
 id('aviso').textContent=mensaje
 const etiqueta=d.modo==='pie'?'Montar':d.modo==='silla'?'Desmontar':d.modo==='llegada'?'Cancelar':null
 const boton=id('accion')
 if(boton.dataset.etiqueta!==(etiqueta||'')){
  boton.hidden=!etiqueta;boton.dataset.etiqueta=etiqueta||''
  boton.innerHTML=etiqueta?'<kbd>E</kbd> '+etiqueta:''
 }
 const libre=d.modo==='pie'||d.modo==='silla'
 id('avance').hidden=id('giro').hidden=id('guia').hidden=!libre
 id('perfil').hidden=libre||d.modo==='retorno'
 id('detalle').hidden=id('mirar').hidden=libre
 id('otra').hidden=!libre&&d.modo!=='retorno'
 const otra=d.aPie?'R':'Mayús',etq=d.aPie?d.modo==='retorno'?'Detener':'Llamar':'Trote'
 if(id('otra').dataset.etiqueta!==etq){
  id('otra').dataset.etiqueta=etq
  id('otra').innerHTML='<kbd>'+otra+'</kbd> '+etq
 }
 if(!id('dato').hidden){
  id('dato').textContent=[
   'ETRS89 · EPSG 25830',
   'E    '+decimal(d.este,2)+' m',
   'N   '+decimal(d.norte,2)+' m',
   'Z       '+decimal(d.z,2)+' m',
   'Eje    '+decimal(d.pk,2)+' m',
   'Cascos en apoyo   '+d.apoyos+'/4',
   'Brazo    '+decimal(d.brazo,2)+' m',
   'Gálibo ≈ '+decimal(d.galibo,2)+' m*',
   d.caras.toLocaleString('es-ES')+' triángulos',
   d.llamadas+' dibujos'+(medio?'   '+decimal(medio)+' FPS':''),
   '* Gálibo de ensayo'
  ].join('\n')
 }
}
function render(){
 if(!listo)return
 const e=simulacion
 mirada.aplicar(camara)
 luz(mapa(e.protagonista),774,true,false,false,false,!rapido)
 soporteAnimal(e.base,e.c.patas.map(p=>p.huesos[4]))
 const a=e.aPie?e.peon:e.contactos.clave<1.84?costado(e.base):null
 soportePersona(a,e.a.piernas.map(p=>p.pie))
 ahorro(rapido)
 try{dibujar(escena,camara,rapido)}finally{ahorro(false)}
 if(!id('panel').hidden)estado()
}
function avanzar(n=1,entrada=botones()){
 if(pause)return
 for(let k=0;k<n;k++){
  simulacion.paso(entrada)
  // Se conservan todos los contactos de 60 Hz aunque se dibujen menos cuadros.
  if(k%2===1||k===n-1)mirada.actualizar(simulacion,(k%2?2:1)*DT)
 }
}
let ultimo=0
function bucle(ahora){
 if(!pause&&listo){
  if(ultimo)acumulado+=Math.min(.1667,(ahora-ultimo)/1000)
  const n=Math.floor(acumulado/DT)
  if(n>0){avanzar(n);acumulado-=n*DT}
  render();cuenta++
  if(ahora-t0>1270){medio=cuenta*1000/(ahora-t0);cuenta=0;t0=ahora}
 }
 ultimo=ahora
 requestAnimationFrame(bucle)
}
function nuevo(i){
 simulacion.colocar(i);mirada.reiniciar(simulacion)
 mirada.actualizar(simulacion,0,true)
 pulsadas.clear();acumulado=0
 simulacion.decir(ESCENAS[i].titulo+' · Pulsa E para montar.',2.68)
}
function pausa(){
 pause=!pause
 pulsadas.clear();ultimo=0;acumulado=0
 id('ayuda').hidden=!pause
 if(pause)id('volver').focus()
 else{t0=performance.now();cuenta=0;medio=0}
}
function preparar(){
 const frentes=new Arquitectura().escena(escena)
 if(frentes.modelos.size!==totalModelos)throw Error('La escena cargada no tiene todos sus modelos')
 const calles=new Calles(frentes)
 vuelo(true,true)
 simulacion=new Ensayo(calles);mirada=new Mirada(simulacion)
 escena.add(simulacion.objeto)
 soporteAnimal=contacto(4,1.9,3.126);soportePersona=contacto(2,1.132,1.421)
 nuevo(0);dimensiones()
 id('panel').hidden=false
 listo=true
 if(qa){
  window.montura={simulacion,mirada,escena,camara,motor,filtro,telemetria,
   nuevo,accion:k=>simulacion.accion(k),render,avanzar}
 }else{t0=performance.now();requestAnimationFrame(bucle)}
 render()
 id('carga').hidden=true
}
addEventListener('resize',()=>{dimensiones();if(listo&&qa)render()})
id('volver').addEventListener('click',pausa)
addEventListener('blur',()=>pulsadas.clear())
addEventListener('keydown',e=>{
 if(!listo||e.metaKey||e.ctrlKey||e.altKey)return
 if(e.code==='Escape'){
  if(!e.repeat)pausa()
  e.preventDefault();return
 }
 if(pause)return
 if(e.repeat){e.preventDefault();return}
 pulsadas.add(e.code)
 if(/^Digit[1-5]$/.test(e.code))nuevo(Number(e.code.slice(-1))-1)
 if(e.code==='KeyE'||e.code==='KeyR'||e.code==='KeyG')simulacion.accion(e.code.slice(-1).toLowerCase())
 if(e.code==='KeyC'||e.code==='KeyV')mirada.orientar(simulacion,e.code==='KeyV'?'lado':'detras')
 if(e.code==='KeyH')id('panel').hidden=!id('panel').hidden
 if(e.code==='KeyM'){rapido=!rapido;dimensiones()}
 if(e.code==='Tab')id('dato').hidden=!id('dato').hidden
 if(['Tab','Space','ArrowDown','ArrowUp','ArrowLeft','ArrowRight'].includes(e.code))e.preventDefault()
})
addEventListener('keyup',e=>pulsadas.delete(e.code))
lienzo.addEventListener('pointerdown',e=>{if(!pause&&listo)lienzo.setPointerCapture(e.pointerId)})
lienzo.addEventListener('pointermove',e=>{
 if(listo&&!pause&&lienzo.hasPointerCapture(e.pointerId))mirada.arrastrar(e.movementX,e.movementY)
})
lienzo.addEventListener('wheel',e=>{
 if(listo&&!pause)mirada.acercar(e.deltaY)
 e.preventDefault()
},{passive:false})
