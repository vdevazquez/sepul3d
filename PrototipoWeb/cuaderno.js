import {Vector2} from 'three'
import vistas from './vistas.json' with {type:'json'}
import {fotos,orientar,nombreFoto} from './fototeca.js'
import {height,usarNube,clamp} from './geo.js'
import {coordinates} from './mapa.js'
import {C} from './motor.js'
import {totalModelos} from './modelos.js'
const $=n=>document.getElementById(n)
const fmt=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0')
const suelo=usarNube?'LiDAR 2025 + MDT05':'MDT05'
const horas=[540,720,906]
export function cuaderno(stage,salir){
 const {scene,cam,renderer}=stage
 const piezas=()=>scene.children.filter(m=>m.name.startsWith('Estudio')).length
 const cont=$('inspeccion'),sel=$('estacion'),base=$('antes'),nueva=$('despues'),sl=$('separar')
 const placas=[base,nueva],caja=$('pareja'),modo=$('modoCampo'),ultima=[0,0]
 let lista=vistas,indice=0,luz=0,carga=0,pendiente=false,previo=null,oculto=false
 function elegir(foto,pos){
   ultima[Number(lista===fotos)]=indice
   lista=foto?fotos:vistas;indice=pos??ultima[Number(foto)]
   sel.replaceChildren()
   for(const v of lista)sel.add(new Option(v.id+' · '+v.nombre,v.id))
   cont.classList.toggle('fotos',foto);$('fuenteCampo').hidden=!foto
   modo.textContent=foto?'Calles':'Fotos'
   sl.setAttribute('aria-label','Porcentaje de '+(foto?'fotografía':'maqueta catastral')+' a la izquierda')
   previo=null;actualizar()
 }
 function abrir(pos,foto=false){
   oculto=false
   $('hud').hidden=true;$('veil').hidden=true
   cont.classList.remove('limpia')
   cont.hidden=false;elegir(foto,pos)
 }
 function dividir(value){
   const f=clamp(value,0,100)
   sl.value=f;cont.style.setProperty('--limite',f+'%')
   $('rotuloA').hidden=f<20;$('rotuloB').hidden=f>80
 }
 function mover(i){
   indice=(i+lista.length)%lista.length
   actualizar()
 }
 function sol(){
   luz=(luz+1)%horas.length
   actualizar()
 }
 function encajar(v){
   if(!v.fuente){caja.style.cssText='';return}
   const margen=oculto?0:Math.min(innerHeight*.30,$('navegarCampo').getBoundingClientRect().bottom+9)
   const inferior=oculto?0:Math.min(innerHeight*.36,innerHeight-$('pieCampo').getBoundingClientRect().top+9)
   const k=Math.min(innerWidth/v.W,(innerHeight-margen-inferior)/v.H)
   caja.style.width=v.W*k+'px';caja.style.height=v.H*k+'px'
   caja.style.top=margen+'px';caja.style.bottom=inferior+'px'
 }
 function actualizar(){
   if(cont.hidden)return
   sel.selectedIndex=indice;$('luzCampo').textContent=fmt(horas[luz])
   const v=lista[indice]
   $('rotuloA').textContent=v.fuente?'Fotografía · '+v.fecha.slice(0,4):'Volúmenes del Catastro'
   $('datoCampo').textContent=coordinates(v.p)+' suelo'+(v.fuente?'   /   Cámara estimada':'   /   '+v.focal+' mm   /   Ojo a 1,65 m')
   if(v.fuente){
    $('creditoFoto').textContent='Wikimedia Commons · '+v.autor+' · '+v.fecha.split('-').reverse().join('/')
    $('creditoFoto').href=v.origen;$('licenciaFoto').href=v.condiciones
    $('licenciaFoto').textContent=v.licencia
    $('estadoCampo').textContent='Foto completa · La hora solar solo modifica el modelo'
   }else $('estadoCampo').textContent='Mismo suelo · '+suelo+'   /   '+piezas()+' de '+totalModelos+' modelos'
   if(v.fuente&&!v.imagen){
    const im=v.imagen=new Image()
    im.onload=actualizar
    im.onerror=()=>{$('cargaCampo').textContent='No se ha podido leer la fotografía.'}
    im.src=v.fuente
   }
   encajar(v)
   $('cargaCampo').textContent='Cargando las fachadas…'
   $('cargaCampo').hidden=piezas()===totalModelos&&(!v.fuente||v.imagen?.naturalWidth>0)
   if(!pendiente){pendiente=true;requestAnimationFrame(pintar)}
 }
 function pintar(){
   pendiente=false
   if(cont.hidden)return
   const v=lista[indice],{p,objetivo:q,focal}=v
   if(v.fuente&&!v.imagen?.naturalWidth)return
   const {width:w,height:h}=renderer.domElement
   const t=horas[luz],firma=[v.id,w,h,cam.aspect,t,piezas(),stage.opt.light].join('|')
   if(firma===previo)return
   const objetos=[...Object.values(stage.nodes),...Object.values(stage.shadows),...stage.cord,stage.marker]
   const visibles=objetos.map(m=>m.visible)
   const tam=renderer.getSize(new Vector2()),pix=renderer.getPixelRatio()
   const antes={aspect:cam.aspect,orden:cam.rotation.order,fov:cam.fov,p:cam.position.clone(),q:cam.quaternion.clone()}
   try{
    for(const o of objetos)o.visible=false
    const alt=v.z??height(p)+C.ojo
    if(v.fuente){
     renderer.setDrawingBufferSize(v.W,v.H,1)
     orientar(cam,v)
    }else{
     cam.fov=360/Math.PI*Math.atan(36/(2*focal*cam.aspect))
     cam.position.set(p[0],alt,-p[1]);cam.lookAt(q[0],q[2],-q[1]);cam.updateProjectionMatrix();cam.updateMatrixWorld()
    }
    for(const [i,canvas] of placas.entries()){
     canvas.width=v.W??w;canvas.height=v.H??h
     const ctx=canvas.getContext('2d',{alpha:false})
     if(!i&&v.fuente){
      ctx.drawImage(v.imagen,0,0,v.W,v.H)
      continue
     }
     stage.flight(!!i&&stage.opt.cars,!!i&&stage.opt.trees)
     stage.light(p,t,!!i,false,false,false,stage.opt.light)
     renderer.render(scene,cam)
     ctx.drawImage(renderer.domElement,0,0)
    }
    previo=firma;carga=piezas()
    $('cargaCampo').hidden=carga===totalModelos
    cont.dataset.toma=v.id;cont.dataset.luz=t;cont.dataset.h=alt
   }finally{
    objetos.forEach((m,i)=>{m.visible=visibles[i]})
    if(v.fuente)renderer.setDrawingBufferSize(tam.width,tam.height,pix)
    cam.fov=antes.fov;cam.aspect=antes.aspect;cam.rotation.order=antes.orden
    cam.position.copy(antes.p);cam.quaternion.copy(antes.q)
    cam.updateProjectionMatrix();cam.updateMatrixWorld()
   }
 }
 function volver(){
   cont.hidden=true;previo=null
   salir()
 }
 function guardar(){
   pintar()
   const {width:w,height:h}=base,c=document.createElement('canvas'),v=lista[indice]
   if(previo===null||cont.dataset.toma!==v.id)return
   const escala=Math.max(1,1050/w),ancho=Math.round(w*escala),alto=Math.round(h*escala)
   const k=Math.max(1,ancho/1450),m=Math.round(24*k),mitad=Math.round(ancho*Number(sl.value)/100)
   c.width=ancho;c.height=alto+Math.round((v.fuente?178:115)*k)
   const ctx=c.getContext('2d')
   ctx.drawImage(nueva,0,0,ancho,alto)
   ctx.save();ctx.beginPath();ctx.rect(0,0,mitad,alto);ctx.clip();ctx.drawImage(base,0,0,ancho,alto);ctx.restore()
   ctx.fillStyle='#ffda8d';if(mitad>0&&mitad<ancho)ctx.fillRect(mitad-1,0,2,alto)
   ctx.fillStyle='#112626';ctx.fillRect(0,alto,ancho,c.height-alto)
   ctx.fillStyle='#ffda8d';ctx.font='normal '+(23*k)+'px Georgia'
   ctx.fillText('Sepúlveda     /     '+v.id+' · '+v.nombre,m,alto+32*k)
   ctx.fillStyle='#f6f1dc';ctx.font=(14*k)+'px system-ui'
   const lado=v.fuente?'Fotografía':'Volúmenes catastrales'
   const cap=mitad===0?'Arquitectura de ensayo':mitad===ancho?lado:'Izquierda · '+lado+'     /     Derecha · Arquitectura de ensayo'
   ctx.fillText(cap+'     /     '+suelo+'     /     '+fmt(horas[luz])+' solar',m,alto+56*k)
   ctx.fillText('EPSG:25830     '+coordinates(v.p)+' suelo'+(v.fuente?'     /     Cámara a '+(v.z+900).toFixed(2)+' m, estimada. Hora del modelo.':'     /     Ojo +1,65 m     /     '+v.focal+' mm sobre 36 mm'),m,alto+77*k)
   ctx.fillStyle='#becac0';ctx.font=(11*k)+'px system-ui'
   ctx.fillText('Dirección General del Catastro · Obra derivada de LiDAR-PNOA-cob3 2022-2025 y MDT05 CC BY 4.0 scne.es · IGN · © Junta de Castilla y León / ITACyL · www.jcyl.es',m,alto+98*k)
   if(v.fuente){
    const max=ancho-2*m
    ctx.fillStyle='#ffda8d';ctx.font=(13*k)+'px system-ui'
    ctx.fillText(v.titulo+' · '+nombreFoto(v),m,alto+118*k,max)
    ctx.fillStyle='#becac0';ctx.font=(11*k)+'px system-ui'
    ctx.fillText('Fotografía de Wikimedia Commons · Vista parcial según el divisor · '+v.condiciones,m,alto+138*k,max)
    ctx.fillText(v.origen,m,alto+155*k,max)
   }
   c.toBlob(blob=>{
    if(!blob)return
    const a=document.createElement('a'),url=URL.createObjectURL(blob)
    a.href=url;a.download='Sepulveda_'+v.id+'_'+fmt(horas[luz]).replace(':','')+'.png'
    a.click();setTimeout(()=>URL.revokeObjectURL(url),4000)
   })
 }
 function cambio(key){
   if(['esc','map','settings','KeyM','Escape'].includes(key))volver()
   else if(['left','up','ArrowLeft','PageUp'].includes(key))mover(indice-1)
   else if(['right','down','ArrowRight','PageDown'].includes(key))mover(indice+1)
   else if(['KeyC','use','lead'].includes(key))dividir(+sl.value<50?50:+sl.value<100?100:0)
   else if(key==='KeyF')elegir(lista!==fotos)
   else if(key==='KeyL')sol()
   else if(key==='KeyU'){oculto=!oculto;cont.classList.toggle('limpia',oculto);encajar(lista[indice])}
   else return false
   return true
 }
 $('cerrarCampo').onclick=volver;$('prevCampo').onclick=()=>mover(indice-1)
 $('sigCampo').onclick=()=>mover(indice+1)
 $('luzCampo').onclick=sol;sel.onchange=()=>mover(sel.selectedIndex)
 $('descargarCampo').onclick=guardar;sl.oninput=()=>dividir(+sl.value)
 modo.onclick=()=>elegir(lista!==fotos)
 const ajustar=e=>{
   const r=caja.getBoundingClientRect();dividir((e.clientX-r.left)/r.width*100)
 }
 cont.onpointerdown=e=>{
  if(e.target.closest('button,input,select,option,.barraCampo'))return
  cont.setPointerCapture(e.pointerId);ajustar(e)
 }
 cont.onpointermove=e=>{if(cont.hasPointerCapture(e.pointerId))ajustar(e)}
 cont.onpointerup=e=>{if(cont.hasPointerCapture(e.pointerId))cont.releasePointerCapture(e.pointerId)}
 addEventListener('modeloPreparado',()=>{if(!cont.hidden&&piezas()===totalModelos&&carga!==totalModelos)actualizar()})
 addEventListener('resize',()=>{if(!cont.hidden)actualizar()})
 dividir(46)
 return {abrir,cambio,actualizar,cerrar:volver,pintar,vistas,mover,dividir,fotos}
}
