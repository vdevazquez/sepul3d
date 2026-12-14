// Extender el giro hacia el balcón en la toma continua.
// Se conserva la maniobra original para poder repetir la comparación a dos bandas.
()=>{
 const primera=window.instruccionEnRuta
 if(!primera)throw Error('El giro requiere maniobra.js')
 const limitar=(v,radio)=>Math.min(radio,Math.max(-radio,v))
 const delta=a=>Math.atan2(Math.sin(a),Math.cos(a))
 const suave=a=>{a=Math.max(0,Math.min(1,a));return a*a*(3-2*a)}
 window.instruccionEnRuta=(w,i)=>{
  const t=i/60
  if(t<19.5||t>=30.7)return primera(w,i)
  const d=w.data
  const peso=suave((t-19.5)/4.8)*suave((29.65-t)/2.95)
  const castillo=-.21-1.18*suave((t-21.75)/4.55)
  const a=game.main.at(game.main.near(d.p).m+3)
  const calle=Math.atan2(a[0]-d.p[0],a[1]-d.p[1])
  const blanco=calle+delta(castillo-calle)*peso
  d.pitch+=limitar(.225-.611*peso-d.pitch,1/60)
  return {input:{turn:limitar(delta(blanco-d.yaw)*5,1.26),look:true}}
 }
}
