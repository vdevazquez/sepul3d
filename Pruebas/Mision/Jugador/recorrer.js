// Adaptador de entradas para la cámara y el controlador reales de la copia en el navegador.
// Ninguna función modifica hechos, reloj, carga, relaciones, decisiones ni controles de proximidad.
()=>{
 const dt=1/60
 const distancia=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
 const redondear=n=>Math.round(n*10000)/10000
 const ahora=()=>{const {dia,minuto}=game.w.data.s;return (dia-1)*1440+minuto}
 const escena=()=>game.menu||game.stage.porte||game.w.data.s.escena!=='calle'
 const recta=(a,b)=>{
   const length=distancia(a,b)
   const at=m=>a.map((v,k)=>v+(b[k]-v)*Math.min(1,Math.max(0,m/length)))
   const near=p=>{
     const m=Math.min(length,Math.max(0,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/length))
     return {m,d:distancia(p,at(m)),q:at(m)}
   }
   return {at,near,length}
 }
 window.andar=({hasta,xy,retorno})=>{
   if(escena())throw Error('Hay un diálogo pendiente antes de caminar.')
   const {w,main}=game
   if(retorno)xy=main.at(retorno)
   const linea=xy?recta(w.data.p,xy):main
   const fin=xy?linea.length:hasta
   const inicio=w.data.p.slice()
   w.startWalk(linea,Math.sign(fin-linea.near(inicio).m),1.65,fin)
   let n=0,s=0,carga=0,salto=0
   while(w.follow&&n<36000){
     const antes=w.data.p
     game.tick(dt,{})
     const d=distancia(antes,w.data.p)
     s+=d
     if(w.state.carga>0)carga+=d
     salto=Math.max(salto,d)
     n++
   }
   game.hud(true)
   return {inicio,fin:w.data.p,objetivo:linea.at(fin),distancia_m:redondear(s),pasos:n,
     con_carga_m:redondear(carga),maximo_paso_m:redondear(salto),error:redondear(distancia(w.data.p,linea.at(fin))),
     mensaje:w.info,alrededor:w.nearby()}
 }
 window.hastaMinuto=minuto=>{
   if(escena())throw Error('Cierra el diálogo antes de esperar.')
   const {w}=game
   w.stop()
   let pasos=0
   while(ahora()<minuto&&pasos<190000){game.tick(dt,{});pasos++}
   if(ahora()<minuto)throw Error('Espera incompleta')
   game.hud(true)
   return {minuto:ahora(),pasos,posicion:w.data.p,activos:w.state.activos,pan:w.state.pan,cola:w.state.cola}
 }
 window.acercar=p=>{
   if(escena())throw Error('Cierra el diálogo antes de aproximarte.')
   // Solo se usa en los casos abreviados. Son posiciones comprobadas en recorridos.json.
   const {w}=game
   w.stop()
   w.data.p=p
   w.updateNPCs()
   game.hud(true)
   return w.nearby()
 }
 window.panel=()=>({
  titulo:document.querySelector('#sheet[hidden]')?'':document.querySelector('#sheet h1')?.textContent,
  opciones:[...document.querySelectorAll('#sheet:not([hidden]) button[data-n]')].map(e=>e.querySelector('span').textContent),
  detalle:document.querySelector('#sheet:not([hidden])')?.innerText||'',
  mensaje:document.querySelector('#message:not([hidden])')?.innerText||'',
  aviso:document.querySelector('#prompt:not([hidden])')?.innerText||''
 })
}
