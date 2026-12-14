// Solo las pruebas de navegador. No altera posiciones, el calendario ni las pruebas del caso.
() => {
  const dt=1/60
  const distancia=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1])
  // Los desvíos locales son guías de aproximación a los personajes y los sacos.
  // World aplica límites de giro, colisiones, ritmo, ramal y apoyo en cada paso.
  const guia=(puntos)=>{
    const s=[0]
    for(let i=1;i<puntos.length;i++){
      const d=distancia(puntos[i-1],puntos[i])
      if(d<1e-6)throw Error('Dos puntos seguidos coinciden')
      s.push(s.at(-1)+d)
    }
    const interp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
    const at=m=>{
      if(m<=0)return [...puntos[0]]
      if(m>=s.at(-1))return [...puntos.at(-1)]
      const i=s.findIndex(v=>v>=m)
      return interp(puntos[i-1],puntos[i],(m-s[i-1])/(s[i]-s[i-1]))
    }
    const near=p=>{
      let best={d:Infinity}
      for(let i=1;i<s.length;i++){
        const a=puntos[i-1],b=puntos[i]
        const t=Math.max(0,Math.min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/distancia(a,b)**2))
        const q=interp(a,b,t),d=distancia(p,q)
        if(d<best.d)best={d,q,m:s[i-1]+distancia(a,q)}
      }
      return best
    }
    return {length:s.at(-1),at,near}
  }
  const objetivo=(destino)=>{
    const {w,main,menu,stage}=game
    if(menu||stage.porte||w.follow||w.data.s.escena!=='calle')throw Error('No se puede iniciar la marcha')
    const p=w.data.p
    const via=typeof destino==='number'?main:guia([p,...destino.map(a=>Array.isArray(a)?a:main.at(a))])
    const m=via===main?destino:via.length
    const inicio=via.near(p)
    if(inicio.d>4.5||Math.abs(m-inicio.m)<.11)throw Error('Inicio de marcha fuera del eje o demasiado corto')
    w.startWalk(via,Math.sign(m-inicio.m),1.65,m)
    return {inicio:p,m,inicioEje:inicio.m,objetivo:via.at(m)}
  }
  let pasos=0,metros=0,animal=0,conCarga=0,salto=0,maxMula=0,fases={},pases=[]
  const restaurar=({n=0,m=0,a=0,c=0,s=0,b=0,tiempos={},cambios=[]}={})=>{
    pasos=n;metros=m;animal=a;conCarga=c;salto=s;maxMula=b;fases=tiempos;pases=cambios
    window.tiempoAudio=pasos*dt
  }
  restaurar()
  const foto=()=>{
    const {w,menu,stage}=game,{s,p,m,t,yaw,pitch}=w.data,{pan,cola,horario,oferta,carga,abierto}=w.state
    const panel=document.getElementById('sheet')
    const mensaje=document.getElementById('message')
    return {pasos,menu,lugar:document.getElementById('where').textContent,dia:s.dia,minuto:s.minuto,revision:s.revision,estado:s.resolucion,
      diaDesenlace:s.diaDesenlace,pacto:s.pacto,sacos:s.sacos,deuda:s.deuda,trabajo:s.trabajo,
      adelanto:s.adelanto,ramal:s.ramal,pan,cola,horario,oferta,carga,abierto,p,m,t,yaw,pitch,
      metros,animal,conCarga,salto,maxMula,cerca:w.nearby(),marcha:!!w.follow,aviso:w.info,
      panel:panel.hidden?'':panel.innerText,mensaje:mensaje.hidden?'':mensaje.textContent,
      actual:panel.hidden?'':panel.querySelector('[aria-current]')?.textContent||'',
      porte:stage.porte?.duracion??null,fraccion:stage.porte?stage.pasoPorte/stage.porte.duracion:null,
      marcas:stage.porte?.inspeccion?.marcas??null}
  }
  const tick=()=>{
    const {w,stage}=game
    const {p,m,s}=w.data
    const revision=s.revision
    const fase=stage.porte?'porte':game.menu?'lectura':w.follow?'marcha':'calle'
    fases[fase]=(fases[fase]||0)+1
    window.tiempoAudio=pasos*dt
    game.tick(dt,game.input(dt))
    if(!game.menu&&w.data.s.escena==='calle')w.camera(dt,game.opt.eye,game.opt.gentle)
    const paso=distancia(p,w.data.p),mula=distancia(m,w.data.m)
    if(paso>.09||mula>.12)throw Error('Salto de posición en '+pasos+': '+[paso,mula])
    salto=Math.max(paso,salto);maxMula=Math.max(mula,maxMula)
    metros+=paso;animal+=mula
    if(w.state.carga)conCarga+=paso
    pasos++
    if(revision!==w.data.s.revision)pases.push({paso:pasos,revision:w.data.s.revision,sacos:{...w.data.s.sacos},accion:w.data.s.historial.at(-1)})
    window.tiempoAudio=pasos*dt
  }
  const sigue=fin=>fin==='andar'?!!game.w.follow:fin==='porte'?!!game.stage.porte:true
  const avanzar=({fotogramas,cada,fin,antes})=>{
    let n=0
    while(n<fotogramas&&sigue(fin)){
      if(antes)antes()
      for(let i=0;i<cada;i++)tick()
      n++
    }
    return [n,sigue(fin)]
  }
  const draw=game.stage.renderizar
  function dibujar({cada,ocultar}){
    game.stage.renderizar=ocultar?()=>{}:draw
    try{game.draw(cada*dt,true)}finally{game.stage.renderizar=draw}
  }
  function adios(){
    return {n:pasos,m:metros,a:animal,c:conCarga,s:salto,b:maxMula,tiempos:fases,cambios:pases}
  }
  window.toma={objetivo,restaurar,foto,avanzar,dibujar,adios,sigue}
}
