// Separar los instantes de pulsación de la frecuencia de dibujo. En un
// monitor lento hay varias simulaciones de 1/60 s entre dos imágenes.
// Si la tecla se pulsa y se suelta en menos de un paso, la muestra tiene
// como mínimo un paso de duración. Los menús y la pérdida de foco vacían
// también esa muestra. performance.now() y event.timeStamp están en ms.
export function teclado(){
 let cola=[],estado={},directo={},ultimo=0
 let eventos=[],mirando=false
 function tiempo(fecha){
   return !Number.isFinite(fecha)||fecha<0||fecha>1e11?performance.now():fecha
 }
 function registrar(codigo,baja,fecha){
   if(!codigo||!!directo[codigo]===baja)return
   if(baja)directo[codigo]=true
   else delete directo[codigo]
   ultimo=Math.max(ultimo,tiempo(fecha))
   cola.push({codigo,baja,fecha:ultimo})
   if(cola.length>512){estado={...directo};cola=[]}
 }
 function muestra(fecha){
   if(!cola.length||cola[0].fecha>fecha+.00001)return estado
   const pasos=new Set()
   const pulsos=[]
   while(cola.length&&cola[0].fecha<=fecha+.00001){
     const {codigo,baja}=cola.shift()
     if(baja){
       estado[codigo]=true
       pasos.add(codigo)
     }else{
       delete estado[codigo]
       if(pasos.has(codigo))pulsos.push(codigo)
     }
   }
   if(!pulsos.length)return estado
   const resultado={...estado}
   for(const k of pulsos)resultado[k]=true
   return resultado
 }
 // Guardar también los arrastres y la rueda. Girar antes de los pasos
 // atrasados alteraría el camino cuando se dibuja a 30 o a 15 Hz. Al
 // leer varios eventos en el mismo paso se respeta el orden de los topes.
 function puntero(fecha,tipo,x=0,y=0){
   if(!Number.isFinite(x)||!Number.isFinite(y))return
   const t=Math.max(tiempo(fecha),eventos.at(-1)?.t??0)
   eventos.push({t,tipo,x,y})
   // A 8 kHz, la cola abarca más de la pausa máxima que simula el juego.
   if(eventos.length>4096)eventos.splice(0,1024)
 }
 function mirar(fecha,d){
   let i=0,movio=false
   for(;i<eventos.length&&eventos[i].t<=fecha+.00001;i++){
     const {tipo,x,y}=eventos[i]
     if(tipo==='giro'){
       d.yaw+=x*.004
       d.pitch=Math.min(1.05,Math.max(-.42,d.pitch+y*.003))
       if(x||y)movio=true
     }else if(tipo==='rueda')d.zoom=Math.min(5.9,Math.max(1.15,d.zoom+y*.004))
     else mirando=tipo==='inicio'
   }
   if(i)eventos.splice(0,i)
   return mirando||movio
 }
 function vaciar(){cola=[];estado={};directo={};ultimo=0;eventos=[];mirando=false}
 return {registrar,muestra,puntero,mirar,vaciar,get ahora(){return directo}}
}
