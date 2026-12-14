// Desde el Trigo con ?qa=1&inicio=1. Fijar la hora de cada evento,
// variar exclusivamente la hora a la que el navegador llama a frame.
// Los datos de entrada son los mismos que usa Mision/Decision/entrada.js.
guiones=>{
 const original=structuredClone(game.w.data)
 if(original.t!==0||Math.hypot(original.p[0]-13.25,original.p[1]+45.59)>.01)
   throw Error('Se requiere partida nueva al comienzo del Trigo')
 const raf=window.requestAnimationFrame,draw=game.stage.draw
 const canvas=document.querySelector('#view')
 const capturar=canvas.setPointerCapture
 const limite=game.opt.limit,sonido=game.audio.enabled,init=game.audio.init
 const resultados=[]
 const tecla=k=>k==='+'?'ShiftLeft':'Key'+k.toUpperCase()
 let ahora=1000
 function guion(perfil){
    const eventos=[]
    let cuadros=0,held='',mirando=false
    const incluir=(tipo,datos={})=>eventos.push({ms:(cuadros+.5)*1000/60,tipo,datos})
    for(const [n,b='',x=0,y=0,rueda=0]of perfil){
       for(const k of held)if(!b.includes(k))incluir('keyup',{code:tecla(k)})
       for(const k of b)if(!held.includes(k))incluir('keydown',{code:tecla(k)})
       held=b
       if(rueda)incluir('wheel',{deltaY:rueda})
       if(mirando!==!!(x||y))incluir(mirando?'pointerup':'pointerdown')
       mirando=!!(x||y)
       for(let i=1;i<=n;i++){
          const delta=u=>Math.round(i*u/n)-Math.round((i-1)*u/n)
          if(mirando)incluir('pointermove',{movementX:delta(x),movementY:delta(y)})
          cuadros++
       }
    }
    for(const k of held)incluir('keyup',{code:tecla(k)})
    if(mirando)incluir('pointerup')
    return {eventos,segundos:Math.ceil((cuadros+2)/60)}
 }
 function evento(t,{ms,tipo,datos}){
    const e=tipo.startsWith('key')?new KeyboardEvent(tipo,datos):
       tipo==='wheel'?new WheelEvent(tipo,datos):new PointerEvent(tipo,{pointerId:1,...datos})
    Object.defineProperty(e,'timeStamp',{value:t+ms})
    ;(tipo.startsWith('key')?window:canvas).dispatchEvent(e)
 }
 const cifras=x=>+x.toFixed(7)
 try{
   game.opt.limit=false
   game.audio.enabled=false
   game.audio.init=()=>{}
   window.requestAnimationFrame=()=>0
   game.stage.draw=()=>{}
   canvas.setPointerCapture=()=>{}
   game.frame(ahora)
   for(const [nombre,perfil]of Object.entries(guiones)){
     const {eventos,segundos}=guion(perfil)
     let referencia
     for(const hz of [60,144,30,24,15,8]){
       const t0=ahora,s=[]
       game.resume(original)
       game.close()
       const w=game.w,d=w.data
       w.camera(1/60,false,false)
       const paso=w.step.bind(w),vista=w.camera.bind(w)
       w.step=(dt,u)=>{
          paso(dt,u)
          s.push([...d.p,d.a,d.yaw,d.pitch,d.zoom,w.speed,+u.look,+u.run||0,u.x,u.y].map(cifras))
       }
       w.camera=(dt,...args)=>{
          const v=vista(dt,...args)
          if(dt>0)s.at(-1).push(...[...v.position,v.z,v.yaw,v.pitch,v.arm,v.presencia??1].map(cifras))
          return v
       }
       let j=0
       for(let i=1;i<=segundos*hz;i++){
          ahora=t0+1000*i/hz
          while(j<eventos.length&&eventos[j].ms<=ahora-t0+.000001)evento(t0,eventos[j++])
          game.frame(ahora)
       }
       if(j!==eventos.length||s.length!==segundos*60)throw Error('Faltan eventos o pasos')
       referencia??=s
       let maxima=0,primer=-1,camara=0,cuantos=0
       for(let i=0;i<s.length;i++){
          const a=s[i],b=referencia[i]
          if(a.some((u,k)=>u!==b[k])){
            if(primer<0)primer=i+1
            cuantos++
          }
          maxima=Math.max(maxima,Math.hypot(a[0]-b[0],a[1]-b[1]))
          camara=Math.max(camara,Math.hypot(a[11]-b[11],a[12]-b[12],a[13]-b[13]))
       }
       resultados.push({nombre,hz,eventos:j,pasos:s.length,diferentes:cuantos,primer,
          maxPosicion_m:maxima,maxCamara_m:camara,fin:s.at(-1)})
     }
   }
 }finally{
   window.requestAnimationFrame=raf
   canvas.setPointerCapture=capturar
   game.stage.draw=draw
   game.opt.limit=limite
   game.audio.enabled=sonido
   game.audio.init=init
   game.resume(original)
   game.close()
 }
 return {iguales:resultados.every(v=>v.diferentes===0),resultados}
}
