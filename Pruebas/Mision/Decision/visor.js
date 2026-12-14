// Misma cámara, paneles y sonido durante la captura y el cálculo de un prefijo.
// La única operación omitida al reconstruir la marcha es escribir la imagen en la GPU.
() => {
  let panel,menu
  window.pintarToma=({cada,mostrar=true})=>{
    const nuevo=document.getElementById('sheet').firstElementChild
    const dibujar=!game.menu||menu!==game.menu||nuevo!==panel
    if(dibujar)toma.dibujar({cada,ocultar:!mostrar&&!game.menu})
    else game.hud(true)
    panel=nuevo
    menu=game.menu
    return !!menu
  }
  window.repetirToma=x=>toma.avanzar({...x,antes:()=>pintarToma({cada:x.cada,mostrar:false})})

  // Registrar los eventos a la entrada del sintetizador. El nodo y los argumentos
  // siguen siendo los del juego. Los pasos y los clics comparten el mismo reloj.
  window.sucesosAudio=[]
  for(const nombre of ['chime','foot','cloth','drop']){
    const fn=game.audio[nombre]
    game.audio[nombre]=function(...args){
      if(this.enabled){
        const paso=toma.adios().n
        if(Math.abs(paso/60-this.c.currentTime)>.000001)throw Error('Relojes de la mezcla desajustados')
        sucesosAudio.push({paso,nombre,argumentos:args,traslado:game.stage.porte?game.stage.pasoPorte:null})
      }
      return fn.apply(this,args)
    }
  }
}
