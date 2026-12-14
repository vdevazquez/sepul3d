// Preparar en un juego recién abierto con ?qa=1&inicio=1. Cada llamada
// equivale a una actualización de pantalla con la secuencia de teclas real.
// Los pasos de simulación, la física, el modelo y la cámara son los del juego.
(cfg)=>{
 const {w,stage}=game
 const {hz,cuadros_s:fps,pasos}=cfg
 const dt=1/hz
 const claves={w:'KeyW',a:'KeyA',s:'KeyS',d:'KeyD','+':'ShiftLeft'}
 if(hz!==60||hz%fps)throw Error('Muestreo incompatible')
 const orden=pasos.flatMap(([n,botones])=>Array(n).fill(botones))
 if(w.data.t!==0||Math.hypot(w.data.p[0]-13.25,w.data.p[1]+45.59)>.01)
    throw Error('Se necesita una partida nueva en el Trigo')
 // Solo se cambia la posición inicial de la rueda y del arrastre vertical,
 // antes de la primera imagen. No se toca el rumbo al caminar.
 Object.assign(w.data,cfg.inicial)
 if(w.separacion!=null)w.separacion=w.data.zoom
 game.audio.enabled=false
 const original=stage.renderizar
 let i=0,held=''
 const phi=v=>+v.toFixed(7)
 const estado=()=>({
   i,t:phi(w.data.t),p:w.data.p.map(phi),a:phi(w.data.a),rumbo:phi(w.data.yaw),
   v:phi(w.speed),m:w.data.m.map(phi),arm:phi(stage.view.arm),pitch:phi(stage.view.pitch),
   camara:stage.cam.position.toArray().map(phi),teclas:held
 })
 function pulsar(c,baja){
   const code=claves[c]
   const e=new KeyboardEvent(baja?'keydown':'keyup',{code,bubbles:true,cancelable:true})
   window.dispatchEvent(e)
 }
 window.avanzarToma=(pintar=true)=>{
    const hasta=i+hz/fps
    if(hasta>orden.length)throw Error('Fin')
    while(i<hasta){
      const nuevo=orden[i]
      for(const c of held)if(!nuevo.includes(c))pulsar(c,false)
      for(const c of nuevo)if(!held.includes(c))pulsar(c,true)
      held=nuevo
      const u=game.input(dt)
      if(u.x!==+held.includes('d')-held.includes('a')||u.y!==+held.includes('w')-held.includes('s')||!!u.run!==held.includes('+'))
         throw Error('Pulsación perdida en el paso '+i)
      game.tick(dt,u)
      w.camera(dt,game.opt.eye,game.opt.gentle)
      i++
    }
    if(!pintar)stage.renderizar=()=>{}
    try{game.draw(1/fps,true)}finally{stage.renderizar=original}
    const r=estado()
    if(pintar)r.jpg=stage.renderer.domElement.toDataURL('image/jpeg',.962).split(',')[1]
    return r
 }
 return {n:orden.length*fps/hz,posicion:w.data.p,zoom:w.data.zoom,pitch:w.data.pitch,
     fov:stage.cam.fov,resolucion:[stage.renderer.domElement.width,stage.renderer.domElement.height]}
}
