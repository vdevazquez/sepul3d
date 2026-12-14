// Se ejecuta dentro de la versión web ya cargada con ?qa=1. Se invoca el
// bucle original y se omite únicamente el dibujo WebGL durante la medición.
// Las épocas sintéticas incluyen un toque completo entre dos dibujos a 60 Hz.
()=>{
 const raf=window.requestAnimationFrame,dibujar=game.stage.draw
 const data=structuredClone(game.w.data)
 const antes=game.opt.limit,sonido=game.opt.sound,habilitado=game.audio.enabled
 const registros=[],jornada=4000
 const iniciales={...data,p:[71,-28],a:0,yaw:0,entry:-1,lab:true}
 const sucesos=[
  [45,'W',true],[401,'D',true],[632,'D',false],[815,'W',false],[815,'S',true],
  [1326,'S',false],[1560,'A',true],[1565,'A',false],
  [1802,'Mayús',true],[1812,'W',true],[2160,'D',true],[2380,'W',false],
  [2675,'ArrowLeft',true],[2851,'ArrowLeft',false],[2870,'Mayús',false],[3071,'D',false],
  [3350,'S',true],[3500,'blur'],[3652,'S',false]]
 function pulsar(t,k,baja){
   if(k==='blur'){window.dispatchEvent(new Event('blur'));return}
   const code=k==='Mayús'?'ShiftLeft':k.startsWith('Arrow')?k:'Key'+k
   const e=new KeyboardEvent(baja?'keydown':'keyup',{code,bubbles:true,cancelable:true})
   Object.defineProperty(e,'timeStamp',{value:t})
   window.dispatchEvent(e)
 }
 const cifras=x=>+x.toFixed(7)
 const salida=[]
 try{
   game.opt.limit=false
   game.opt.sound=false
   game.audio.enabled=false
   window.requestAnimationFrame=()=>0
   game.stage.draw=()=>{}
   let tiempo=1000
   game.frame(tiempo)
   for(const hz of [60,144,90,45,30,24,15,12,10,8]){
    game.resume(iniciales)
    game.close()
    const base=tiempo,serie=[],pasos=game.w.step.bind(game.w)
    game.w.step=(dt,u)=>{
      pasos(dt,u)
      const w=game.w
      serie.push([u.x,u.y,!!u.run,u.turn,...w.data.p.map(cifras),cifras(w.data.a),cifras(w.speed)])
    }
    let j=0
    for(let i=1;i<=jornada*hz/1000;i++){
      tiempo=base+1000*i/hz
      while(j<sucesos.length&&sucesos[j][0]<=tiempo-base+1e-6){
        const [ms,tecla,baja]=sucesos[j++]
        pulsar(base+ms,tecla,baja)
      }
      game.frame(tiempo)
    }
    const referencia=salida[0]?.serie??serie
    let fallo=-1
    // Se comparan las lecturas hasta antes del desenfoque. Al perder el foco
    // la cola se vacía inmediatamente para no continuar pulsando en segundo plano.
    for(let i=0;i<201;i++)if(JSON.stringify(referencia[i])!==JSON.stringify(serie[i])){fallo=i;break}
    salida.push({hz,n:serie.length,toque:serie.filter(s=>s[0]===-1).length,
       primeraDiferencia:fallo,muestras:serie.slice(93,95),ultimo:serie.at(-1),serie})
   }
 }finally{
   window.requestAnimationFrame=raf
   game.stage.draw=dibujar
   game.opt.limit=antes
   game.opt.sound=sonido
   game.audio.enabled=habilitado
   game.resume(data)
   game.close()
 }
 return {duracionMs:jornada,ordenes:sucesos,datos:salida.map(({serie,...resto})=>resto),
    referencia60:salida[0].serie,iguales:salida.every(q=>q.primeraDiferencia===-1&&q.toque===1&&q.n===240&&q.ultimo[7]===0)}
}
