// Otra pasada de control. Conserva el trazado, las preguntas y el reloj del juego.
// La mirada se guía con el mismo giro máximo que el mando. El lanzamiento
// de cada acción se comprueba en w.act y se registra cuando es admitida.
()=>{
const pulsos=new Map([[55,'tomar'],[3060,'soltar'],[3075,'tomar'],[3180,'soltar']])
const limitar=(v,radio)=>Math.min(radio,Math.max(-radio,v))
const delta=a=>Math.atan2(Math.sin(a),Math.cos(a))
const suave=a=>{a=Math.max(0,Math.min(1,a));return a*a*(3-2*a)}
window.instruccionEnRuta=(w,i)=>{
 const d=w.data,t=i/60,input={},accion=pulsos.get(i)
 if(t>=19.5&&t<27.25){
  const peso=suave((t-19.5)/2.4)*suave((27.25-t)/2.1)
  const castillo=Math.atan2(49.02-d.p[0],-15.96-d.p[1])
  const a=game.main.at(game.main.near(d.p).m+3)
  const calle=Math.atan2(a[0]-d.p[0],a[1]-d.p[1])
  const blanco=calle+delta(castillo-calle)*peso
  input.turn=limitar(delta(blanco-d.yaw)*5,1.26)
  input.look=true
  d.pitch+=limitar(.225-.562*peso-d.pitch,1/60)
 }
 // Tras dejar la mula, una mirada a los dos lados de la Barbacana.
 if(i>=3240&&i<3360){
  input.turn=1.01*Math.sin(Math.PI*(i-3240)/60)
  input.look=true
 }
 return {accion,input}
}
window.controlesCruce={vecinos:[{},{}],antes:true}
window.medirCruce=(w,i)=>{
 const d=w.data,estado=window.controlesCruce
 if(i<2100||i>3300)return
 const distancia=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
 for(let k=0;k<2;k++){
  const v=w.vecinos.gente[k]
  if(!v?.p)continue
  for(const [id,p] of [['elvira',d.p],['mula',d.m]]){
   const u=distancia(p,v.p),obj=estado.vecinos[k]
   if(!obj[id]||u<obj[id].distancia)obj[id]={t:i/60,distancia:u,ramal:d.s.ramal}
  }
  const p=game.main.near(v.p).m
  if(i===3060&&p>Math.min(game.main.near(d.p).m,game.main.near(d.m).m))estado.antes=false
 }
}
}
