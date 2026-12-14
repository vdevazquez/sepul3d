// Adaptación del reloj de Web Audio al reloj de reproducir.js, solo en el navegador de prueba.
// La síntesis, las ganancias, la dinámica, el paneo, la reverberación y los avisos los crea Sound.
({segundos,hz})=>{
  if(!window.game||game.audio.c||!game.audio.enabled||window.mezclarToma)throw Error('La toma necesita una página recién abierta y con sonido.')
  const base=window.AudioContext
  const offline=new OfflineAudioContext(2,Math.ceil(segundos*hz),hz)
  window.tiempoAudio=0
  const reloj=new Proxy(offline,{
    get(target,key){
      if(key==='currentTime')return window.tiempoAudio
      if(key==='state')return 'running'
      const value=Reflect.get(target,key,target)
      return typeof value==='function'?value.bind(target):value
    }
  })
  // Los métodos y los nodos conservan su propio contexto nativo.
  window.AudioContext=new Proxy(base,{construct(){return reloj}})
  try {game.audio.init()} finally {window.AudioContext=base}
  if(game.audio.c!==reloj||!game.audio.out||game.audio.out.context!==offline)throw Error('El juego no abrió su salida de audio en el contexto de la toma.')
  let canales,limite
  window.mezclarToma=async muestras=>{
    if(canales||muestras>offline.length||muestras<=0)throw Error('Longitud de mezcla fuera de rango.')
    const mezcla=await offline.startRendering()
    if(mezcla.sampleRate!==hz||mezcla.numberOfChannels!==2)throw Error('Formato de mezcla inesperado.')
    limite=muestras
    canales=[mezcla.getChannelData(0),mezcla.getChannelData(1)]
    return {frecuencia:mezcla.sampleRate,canales:mezcla.numberOfChannels,muestras,
      tiempoAudio:window.tiempoAudio,pasos:game.audio.seq,cascos:game.audio.cascos??null,ultimaCampana:game.audio.lastBell,ultimoTema:game.audio.theme}
  }
  window.trozoToma=([inicio,n])=>{
    if(!canales||inicio<0||inicio+n>limite||n<1||n>4096)throw Error('Trozo PCM fuera de rango.')
    const bytes=new Uint8Array(8*n),datos=new DataView(bytes.buffer)
    for(let i=0;i<n;i++){
      datos.setFloat32(i*8,canales[0][inicio+i],true)
      datos.setFloat32(i*8+4,canales[1][inicio+i],true)
    }
    return btoa(String.fromCharCode(...bytes))
  }
}
