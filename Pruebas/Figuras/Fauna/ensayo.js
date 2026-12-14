// Posiciones de ensayo aisladas. Los saltos entre fragmentos son deliberados.
import {Sound} from '../../../PrototipoWeb/sonido.js'
import {World,bearing,offset} from '../../../PrototipoWeb/motor.js'
import {oirAnimales} from '../../../PrototipoWeb/fauna.js'
import {dist,height,places,wall,onStairs} from '../../../PrototipoWeb/geo.js'
import inicio from '../../Mision/Partidas/05_Camino_del_Trigo.json' with {type:'json'}
import final from '../../Mision/Partidas/06_Ultima_entrega.json' with {type:'json'}

const ids=['oveja1','oveja2','oveja3']
const comprobar=(condicion,mensaje)=>{if(!condicion)throw Error(mensaje)}
function transporte(salida,n){
 const datos=structuredClone(salida?inicio:final)
 datos.s.sacos={S1:n>=1?'mula':'corral',S2:n>=2?'mula':'corral'}
 return new World(datos)
}
function acercarse(w,id,azimut=270,d=1.35,giro=0){
 w.data.p=offset(places[id],azimut*Math.PI/180,d)
 w.data.yaw=bearing(w.data.p,places[id])+giro
 w.updateNPCs()
}
function esperarOvejas(ensayo){
 const w=new World(),s=w.data.s
 s.buscaOvejas=true
 s.ovejas=['oveja2','oveja3']
 let azimut=270,d=1.5,giro=0
 if(ensayo==='medio')d=8
 if(ensayo==='lejos')d=16
 if(ensayo==='fuera')d=21
 if(ensayo==='muro'){azimut=180;d=8}
 if(ensayo==='noche')s.minuto=1275
 if(ensayo==='izquierda')giro=Math.PI/2
 if(ensayo==='derecha')giro=-Math.PI/2
 if(ensayo==='reunidas')s.ovejas=ids.slice()
 if(ensayo==='interior')s.escena='molino'
 acercarse(w,'oveja1',azimut,d,giro)
 return w
}
function actuar(w,id,accion){
 const r=w.act(id,accion)
 comprobar(r.ok,'Acción de prueba rechazada · '+id+' '+accion+' · '+r.texto)
}
function pruebaMision(w,i){
 if(i===21)actuar(w,'corral','cargarS1')
 if(i===164)actuar(w,'corral','cargarS2')
 if(i===301)w=transporte(false,2)
 if(i===323)actuar(w,'ines','descargarS1')
 if(i===433)actuar(w,'mula','soltar')
 if(i===451)actuar(w,'mula','tomar')
 if(i===586){w=new World();w.data.s.buscaOvejas=true;acercarse(w,'oveja1',270,1.42,.37)}
 if(i===726){actuar(w,'oveja1','reunir');acercarse(w,'oveja2',90,1.56,-.52)}
 if(i===891){actuar(w,'oveja2','reunir');acercarse(w,'oveja3',180,1.45,.31)}
 if(i===1041)actuar(w,'oveja3','reunir')
 return w
}

window.ensayo=async({nombre,hz=24000,segundos=3,mezcla=false,base=false})=>{
 const audio=new Sound(),dt=1/60,pasos=Math.round(segundos*60),n=segundos*hz
 if(mezcla){
   delete window.mezclarToma
   window.game={audio}
   window.instalarReloj({segundos,hz})
 }else{
   const c=audio.c=new OfflineAudioContext(2,n,hz)
   const g=audio.out=c.createGain();g.gain.value=audio.level;g.connect(c.destination)
 }
 if(nombre==='apagado')audio.enabled=false
 const marcha=nombre==='cargada'||nombre==='vacia'
 let w=nombre==='mision'||marcha||nombre==='reposo'?transporte(true,nombre==='cargada'?2:0):esperarOvejas(nombre)
 const eventos=[]
 let maximo=0,coste=0,emitir=0
 for(let i=0;i<pasos;i++){
   window.tiempoAudio=i*dt
   if(nombre==='mision')w=pruebaMision(w,i)
   if(nombre==='interrumpir'&&i===69)actuar(w,'oveja1','reunir')
   if(nombre==='entrar'&&i===69)w.data.s.escena='horno'
   if(nombre==='girar'){
     const a=Math.max(0,Math.min(1,(i-44)/42))
     w.data.yaw=bearing(w.data.p,places.oveja1)+(1-2*a)*Math.PI/2
   }
   if(marcha)w.ms=1.48
   const {p,m,s,yaw,lab}=w.data
   if(mezcla){
     const d=Math.min(...ids.filter(k=>!s.ovejas.includes(k)).map(k=>dist(p,places[k])))
     // Los actores permanecen quietos entre cortes y no producen nuevas pisadas.
   audio.tick(dt,w.data.t,height(p),w.speed,w.ms,dist(m,p),Math.sin(bearing(p,m)-yaw),
       !!wall(p,1.9,lab),onStairs(p),d,{elvira:[],mula:[]})
   }
   if(!base){
     const guardado=JSON.stringify(w.data)
     const semilla=audio.seed
     const antes=performance.now(),evento=oirAnimales(audio,w,dt),tiempo=performance.now()-antes
     coste+=tiempo
     if(evento){eventos.push(evento);emitir+=tiempo}
     maximo=Math.max(maximo,tiempo)
     comprobar(JSON.stringify(w.data)===guardado&&semilla===audio.seed,'Mutación de partida o de la semilla de Sound')
   }
   w.data.t+=dt
 }
 const mezclaFinal=await audio.c.startRendering()
 const canales=[mezclaFinal.getChannelData(0),mezclaFinal.getChannelData(1)]
 const pcm=new Uint8Array(n*4),v=new DataView(pcm.buffer)
 let pico=0,energia=0
 for(let i=0;i<n;i++)for(let j=0;j<2;j++){
   let x=canales[j][i];comprobar(Number.isFinite(x),'Muestra inválida')
   energia+=x*x;pico=Math.max(pico,Math.abs(x))
   v.setInt16(i*4+j*2,Math.round(32767*Math.max(-1,Math.min(1,x))),true)
 }
 let datos=''
 for(let i=0;i<pcm.length;i+=16384)datos+=String.fromCharCode(...pcm.subarray(i,i+16384))
 return {pcm:btoa(datos),nombre,hz,pasos,segundos,mezcla,base,eventos,pico,rms:Math.sqrt(energia/(2*n)),
    tiempoCPU_ms:{pasos:coste,pico:maximo,emisiones:emitir}}
}


// Activación por gesto con el contexto de audio en tiempo real de Chromium.
// Se silencia el destino y se observa el nodo antes de esa salida.
window.directo=async()=>{
 const audio=new Sound(),w=esperarOvejas('cerca')
 oirAnimales(audio,w,1/60)
 comprobar(!audio.c,'No debe abrirse el audio al visitar la página')
 audio.init()
 const c=audio.c
 await c.resume()
 comprobar(c.state==='running','No arrancó el contexto tras pulsar')
 audio.air.g.gain.value=0;audio.leaves.g.gain.value=0
 const analizador=c.createAnalyser(),silencio=c.createGain()
 analizador.fftSize=2048;silencio.gain.value=0
 audio.out.disconnect();audio.out.connect(analizador).connect(silencio).connect(c.destination)
 let voz
 for(let i=0;i<60;i++){
    w.data.t+=1/60
    const nueva=oirAnimales(audio,w,1/60)
    if(nueva)voz=nueva
 }
 comprobar(voz?.id==='oveja1','Falta la voz de proximidad')
 const a=new Float32Array(analizador.fftSize)
 let nivel=0
 for(let i=0;i<12&&nivel===0;i++){
   await new Promise(f=>setTimeout(f,45))
   analizador.getFloatTimeDomainData(a)
   for(const x of a)nivel=Math.max(nivel,Math.abs(x))
 }
 comprobar(nivel>0,'Falta señal en tiempo real')
 audio.set(false);oirAnimales(audio,w,1/60)
 await new Promise(f=>setTimeout(f,333))
 analizador.getFloatTimeDomainData(a)
 const resto=Math.max(...a.map(Math.abs))
 comprobar(resto<.0005,'Queda señal tras silenciar')
 const hz=c.sampleRate
 await c.close()
 return {activacionPorGesto:true,hz,fuente:voz.id,picoDetectado:nivel,residuoMute:resto}
}
