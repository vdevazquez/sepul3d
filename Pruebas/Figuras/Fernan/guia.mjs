/** Recorridos de ensayo con S2. Pasar el objeto de módulo de geo.js o
 * {path,roads}. No se alteran ni el eje de OSM ni la cota de terreno.
 * El resultado se puede pasar directamente a World.startWalk. */
function trazar({path,roads},id,inicio,fin,banda){
 const eje=path(roads.find(q=>String(q[5])===id)[2])
 // En PK creciente la derecha corresponde a (norte,−este) de la tangente.
 function via(m){
  const p=eje.at(m),q=eje.at(m+.36),r=eje.at(m-.36)
  const u=q[0]-r[0],v=q[1]-r[1],l=Math.hypot(u,v)||1
  const b=banda(m)
  return [p[0]+b*v/l,p[1]-b*u/l]
 }
 const linea=path(Array.from({length:(fin-inicio)*5+1},(_,i)=>via(inicio+i*.2)))
 // Solo para crear el estado de partida del ensayo. En la vuelta se
 // conserva la posición real de ambas figuras al terminar la ida.
 const entrada=(sentido=1)=>{
  if(sentido!==1&&sentido!==-1)throw RangeError('El sentido debe ser +1 o −1.')
  const pk=sentido>0?inicio:fin,p=via(pk),prev=via(pk-sentido*2.22)
  const l=Math.hypot(prev[0]-p[0],prev[1]-p[1])
  const m=prev.map((x,k)=>p[k]+(x-p[k])*2.22/l)
  const ma=Math.atan2(p[0]-m[0],p[1]-m[1])
  return {p,m,ma,a:ma,yaw:ma}
 }
 return Object.assign(linea,{entrada,id,inicio,fin})
}
export function guiaAlta(geo){
 return trazar(geo,'292739207',54,74,m=>-1.30*Math.max(0,Math.min(1,(71-m)/5)))
}
export function guiaBaja(geo){
 return trazar(geo,'292739247',23,38,()=>.60)
}
