import {area,clamp,height,dist} from './geo.js'
import {aUTM,sitios,terreno} from './territorio.js'
import {icono} from './instrumentos.js'
import {camaraPlano,dibujarPlano,lugares} from './carta.js'
import {norm} from './tramos.js'
import html from './plano.html'
const n=(x,d=0)=>x.toLocaleString('es-ES',{maximumFractionDigits:d,useGrouping:'always'})
const metros=x=>n(x)+' m'
export function crearPlano(root,op){
 const {actual,salir,buscar,calles,viaje}=op
 root.insertAdjacentHTML('beforeend',html)
 const id=k=>document.getElementById('pl'+k),base=id('Plano'),can=id('Mapa')
 for(const i of base.querySelectorAll('[data-icon]'))i.outerHTML=icono(i.dataset.icon)
 const manos=new Map(),lados=['Mas','Menos','Centro','Servicios','Nombres','Volver','Volar','Pie','Fijar','Borrar','Cancelar','Villa','Lugares','Salir']
 let previo=null,trazo=null,datos=null,marca=null,consulta=null,centro=[0,0],escala=1,activo=false,servicio=true,etiquetas=true,raf=0
 const med=()=>Math.min(innerWidth,innerHeight)
 function cuadro(){
  return camaraPlano(centro,innerWidth,innerHeight,escala)
 }
 function limpiar(){
  manos.clear()
  id('Mapa').classList.remove('arrastre')
 }
 function encuadrar(p,r=null){
  centro=p.map(a=>clamp(a,-745,745))
  if(r)escala=clamp(med()/r,med()/1850,med()/25)
 }
 function abrir(){
  if(activo)return
  previo=document.activeElement;activo=true
  datos=actual();consulta=null
  encuadrar(datos.p,datos.pie?145:clamp(datos.escala,150,1670))
  id('Aviso').hidden=true;base.hidden=false;root.classList.add('plano')
  for(const e of root.children)if(e!==base)e.inert=true
  id('Busqueda').hidden=true
  id('Texto').value=''
  can.focus({preventScroll:true});pintar()
 }
 function cerrar(accion){
  if(!activo)return
  activo=false;limpiar();base.hidden=true;root.classList.remove('plano')
  for(const e of root.children)e.inert=false
  cancelAnimationFrame(raf);raf=0
  salir()
  if(previo?.isConnected&&!previo.closest('[hidden]'))previo.focus({preventScroll:true})
  accion?.()
 }
 function preparar(p,o){
  const b=buscar(p)
  return {...o,p:p.slice(),nombre:o?.nombre||area(p),id:b?.id,parte:b?.parte||null}
 }
 function seleccionar(p,elemento){
  if(!terreno(p)){consulta=null;id('Aviso').hidden=false;pintar();return}
  id('Aviso').hidden=true
  consulta=preparar(p,elemento)
  if(!id('Busqueda').hidden)abrirBusqueda(false)
  const [x,y]=cuadro().xy(p)
  if(x<350&&y>innerHeight-280||innerWidth<740&&y>innerHeight-226)encuadrar(p)
  pintar()
 }
 function volar(pie){
  const u=consulta||marca||preparar(centro)
  cerrar(()=>viaje(u,pie))
 }
 function titulo(){
  id('Consulta').hidden=!consulta
  id('Destino').hidden=!marca||!!consulta
  id('Posicion').hidden=!!consulta||!!marca
  if(marca&&!consulta){
   id('Marcado').textContent=marca.nombre
   id('Distancia').textContent=metros(dist(datos.p,marca.p))+' en línea recta'
  }
  id('Estado').textContent=escala<=med()/1500?'Villa completa':area(centro)
  id('Nivel').textContent=metros(900+height(centro))+' de altitud'
  if(consulta){
   const a=consulta
   id('Lugar').textContent=a.nombre
   id('Tipo').textContent=a.sub||a.parte?.replace('_',' ')||'Ubicación'
   id('Datos').textContent=metros(dist(datos.p,a.p))+' en línea recta · '+metros(900+height(a.p))+' de altitud'
   const [E,N]=aUTM(a.p)
   id('Datos').title='ETRS89 / UTM 30N · '+n(E,1)+' E · '+n(N,1)+' N'
   const igual=marca&&dist(marca.p,a.p)<.02
   id('Fijar').innerHTML=icono(igual?'cerrar':'destino')+(igual?'Quitar marca':'Marcar')
  }
  id('Servicios').setAttribute('aria-pressed',String(servicio))
  id('Nombres').setAttribute('aria-pressed',String(etiquetas))
  id('Villa').setAttribute('aria-pressed',String(escala<=med()/1500))
 }
 function pintar(){
  if(!activo)return
  cancelAnimationFrame(raf);raf=0
  const c=cuadro()
  trazo=dibujarPlano(can,c,{...datos,seleccion:consulta,destino:marca,servicio,etiquetas})
  const escalaBarra=[500,250,100,50,25,10,5,2,1].find(x=>x*escala<Math.min(126,innerWidth*.22))||1
  id('Escala').style.width=escalaBarra*escala+'px'
  id('Escala').dataset.texto=metros(escalaBarra)
  titulo()
 }
 function pedir(){if(activo&&!raf)raf=requestAnimationFrame(pintar)}
 function zoom(f,x=innerWidth/2,y=innerHeight/2){
  const a=cuadro().en(x,y)
  escala=clamp(escala*f,med()/1850,med()/25)
  const b=cuadro().en(x,y)
  encuadrar([centro[0]+a[0]-b[0],centro[1]+a[1]-b[1]])
  pedir()
 }
 const opciones=[...lugares,...calles.map(o=>({nombre:o.nombre,p:o.centro,fig:'calle'})).filter(o=>!lugares.some(t=>t.nombre===o.nombre))]
 function filtrar(){
  const q=norm(id('Texto').value),l=id('Lista')
  l.replaceChildren()
  for(const o of opciones){
   if(!norm(o.nombre+' '+(o.sub||'')).includes(q))continue
   const bt=document.createElement('button')
   bt.innerHTML=icono(o.fig)
   const a=document.createElement('span');a.textContent=o.nombre
   const m=document.createElement('small');m.textContent=metros(dist(datos.p,o.p))
   bt.append(a,m)
   bt.onclick=()=>{encuadrar(o.p,160);seleccionar(o.p,o);can.focus({preventScroll:true})}
   l.append(bt)
  }
  if(l.childElementCount===0)l.textContent='Sin resultados'
 }
 function abrirBusqueda(f=id('Busqueda').hidden){
  id('Busqueda').hidden=!f;id('Lugares').setAttribute('aria-expanded',String(f))
  if(f){
   consulta=null;filtrar();pedir()
   if(!matchMedia('(pointer:coarse)').matches)id('Texto').focus({preventScroll:true})
  }else can.focus({preventScroll:true})
  titulo()
 }
 function deshacer(){
  if(!id('Busqueda').hidden)abrirBusqueda(false)
  else if(consulta){consulta=null;pintar();can.focus({preventScroll:true})}
  else cerrar()
 }
 function fijar(){
  const a=consulta||preparar(centro)
  marca=marca&&dist(marca.p,a.p)<.02?null:a
  consulta=null;id('Aviso').hidden=true;can.focus({preventScroll:true});pintar()
 }
 id('Texto').oninput=filtrar
 const acciones={
  Mas:()=>zoom(1.38),Menos:()=>zoom(1/1.38),Villa:()=>{encuadrar([0,0],1670);consulta=null;pintar()},
  Centro:()=>{encuadrar(datos.p,datos.pie?145:298);consulta=null;pintar()},
  Servicios:()=>{servicio=!servicio;etiquetas=true;pintar()},Nombres:()=>{etiquetas=!etiquetas;pintar()},
  Volver:()=>cerrar(),Volar:()=>volar(false),Pie:()=>volar(true),
  Fijar:fijar,Borrar:()=>{marca=null;pintar()},Cancelar:deshacer,
  Lugares:()=>abrirBusqueda(),Salir:()=>abrirBusqueda(false)
 }
 for(const k of lados)id(k).onclick=()=>{id('Aviso').hidden=true;acciones[k]()}
 id('BuscarMarca').onclick=()=>{encuadrar(marca.p,120);seleccionar(marca.p,marca)}
 function teclado(ev){
  if(!activo)return false
  if(ev.altKey||ev.metaKey||ev.ctrlKey)return true
  const c=ev.code
  if(ev.type==='keyup')return true
  if(c==='Tab'){
   const f=[can,...base.querySelectorAll('button,input')].filter(o=>!o.disabled&&o.getClientRects().length)
   if(ev.shiftKey&&document.activeElement===can){ev.preventDefault();f.at(-1).focus()}
   else if(!ev.shiftKey&&document.activeElement===f.at(-1)){ev.preventDefault();can.focus()}
   return true
  }
  if(ev.target===id('Texto')&&c!=='Escape'){
   if(c==='Enter'){ev.preventDefault();id('Lista').querySelector('button')?.click()}
   return true
  }
  const act={KeyM:acciones.Volver,KeyL:acciones.Lugares,KeyU:acciones.Nombres,KeyV:acciones.Pie,KeyF:fijar,Escape:deshacer,
    NumpadAdd:acciones.Mas,NumpadSubtract:acciones.Menos,Digit1:acciones.Villa,Home:acciones.Centro,Digit0:()=>{encuadrar(sitios[0][1],320);pintar()}}
  const tr={KeyW:[0,1],ArrowUp:[0,1],KeyS:[0,-1],ArrowDown:[0,-1],KeyD:[1,0],ArrowRight:[1,0],KeyA:[-1,0],ArrowLeft:[-1,0]}
  if(c in tr){encuadrar(centro.map((a,i)=>a+tr[c][i]*46/escala));pedir()}
  else if(ev.key==='+'||ev.key==='-')zoom(ev.key==='+'?1.31:1/1.31)
  else if(c in act){if(!ev.repeat)act[c]()}
  else if(c==='Enter'&&ev.target===can)seleccionar(centro)
  else return true
  ev.preventDefault();ev.stopImmediatePropagation();return true
 }
 function gesto(){
  const [a,b]=manos.values()
  return [(a.x+b.x)*.5,(a.y+b.y)*.5,Math.hypot(a.x-b.x,a.y-b.y)]
 }
 can.onpointerdown=ev=>{
  can.focus({preventScroll:true})
  if(id('Busqueda').hidden===false){abrirBusqueda(false);return}
  can.setPointerCapture(ev.pointerId)
  manos.set(ev.pointerId,{x:ev.clientX,y:ev.clientY,n:0})
  if(manos.size>1)for(const a of manos.values())a.n=50
  can.classList.add('arrastre')
 }
 can.onpointermove=ev=>{
  const a=manos.get(ev.pointerId)
  if(!a)return
  let dx=ev.clientX-a.x,dy=ev.clientY-a.y
  const b=manos.size===2&&gesto()
  a.x=ev.clientX;a.y=ev.clientY;a.n+=Math.hypot(dx,dy)
  if(a.n<3)return
  if(b){
   const [x,y,d]=gesto();dx=x-b[0];dy=y-b[1]
   if(b[2]>5&&d>5)zoom(d/b[2],x,y)
  }
  encuadrar([centro[0]-dx/escala,centro[1]+dy/escala])
  id('Aviso').hidden=true;pedir()
 }
 can.onlostpointercapture=can.onpointercancel=ev=>{
  manos.delete(ev.pointerId)
  if(!manos.size)can.classList.remove('arrastre')
 }
 can.onpointerup=ev=>{
  const a=manos.get(ev.pointerId)
  manos.delete(ev.pointerId)
  if(!manos.size)can.classList.remove('arrastre')
  if(!a||a.n>=4)return
  if(raf)pintar()
  const lugar=trazo.hit(a.x,a.y),p=lugar?.p||cuadro().en(a.x,a.y)
  seleccionar(p,lugar)
  if(ev.button===2&&consulta)fijar()
 }
 can.oncontextmenu=ev=>ev.preventDefault()
 can.onwheel=ev=>{ev.preventDefault();zoom(Math.exp(clamp(-ev.deltaY*(ev.deltaMode?.035:.00165),-.5,.5)),ev.clientX,ev.clientY)}
 addEventListener('resize',()=>{if(activo){zoom(1);pedir()}})
 addEventListener('blur',limpiar)
 return {abrir,cerrar,teclado,limpiar,get marca(){return marca},get activo(){return activo},
  quitar:()=>{marca=null},estado:()=>({activo,centro:[...centro],escala,marca,consulta,servicio,etiquetas})}
}
