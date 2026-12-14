// Respuesta del cuerpo al teclado y a la palanca. Plano Este/Norte, en metros.
// La mirada de la cámara sigue siendo independiente de la orientación de Elvira.
import C from './control.json' with {type:'json'}
const tope=(x,l)=>Math.min(l,Math.max(-l,x))
const suave=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
const ang=x=>Math.atan2(Math.sin(x),Math.cos(x))
const rumbo=(x,y)=>Math.atan2(x,y)
// Solo en la zona de empate (±2,7° de la dirección opuesta) se elige
// una pierna preferida. De pie gira sobre la izquierda y en marcha abre
// la derecha. Si el giro ya empezó, se conserva su signo hasta salir.
const mano=(giro,v)=>Math.abs(giro)>.1?Math.sign(giro):v>.48?1:-1
export function mando(vel=[0,0]){
 return {vx:vel[0],vy:vel[1],ax:0,ay:0,rumbo:null,giro:0}
}
// Al girar desde la carrera hay que absorber la componente longitudinal.
// Al pedir una media vuelta de pie se pivota antes de alargar la zancada.
export function avanzarTeclas(vel,a,giro,dir,objetivo,dt,rozamiento=0){
 const [x,y]=vel,v=Math.hypot(x,y)
 const diferencia=ang(dir-a-giro*.009)
 const error=Math.abs(diferencia)
 const apoyo=suave((1.604-error)/.926)
 // Al cambiar de frente, un paso por el lado del giro traslada el peso
 // al nuevo apoyo antes de atacar la dirección elegida. Es un arco corto
 // y de baja velocidad que admite corrección en cada muestra del teclado.
 const flexion=(1-suave(rozamiento/.09))*suave((error-.53)/.98)*suave((1.49-v)/.945)
 const lateral=error>3.095?mano(giro,v):Math.sign(diferencia)
 const pasoCorto=flexion*(.22+.24*suave(Math.abs(giro)/3.3))
 const meta=Math.min(objetivo,Math.max(.011*suave(rozamiento/.09),pasoCorto,objetivo*apoyo))
 const previa=(error-Math.min(error,1.24,.32*error+.27))*flexion
 const eje=dir-lateral*previa
 const dx=Math.sin(eje)*meta-x,dy=Math.cos(eje)*meta-y
 const falta=Math.hypot(dx,dy)
 if(falta<1e-8)return objetivo?vel:[0,0]
 const frena=objetivo?suave(-(x*dx+y*dy)/(falta*.97)):1
 const carga=C.aceleracion+(C.frenada-C.aceleracion)*frena
 // El peso se adelanta al primer paso. La cota es más baja al despegar el pie.
 const salida=objetivo ? .62+.38*suave(v/.24):1
 // En una curva uniforme hace falta aceleración centrípeta incluso cuando
 // el módulo de la velocidad ya coincide con el de la marcha pedida.
 const centripeta=suave(v/1.1)*Math.min(1,(v*Math.abs(giro)+.19)/carga)
 const llegada=objetivo ? Math.max(centripeta,.64+.36*suave(falta/.26)):.58+.42*suave(falta/.37)
 const u=Math.min(1,carga*dt*Math.min(salida,llegada)/falta)
 return [x+u*dx,y+u*dy]
}
function virar(m,a,v,dir,dt){
 const solicitado=m.rumbo
 let objetivo=a
 if(solicitado!==null){
   // La pelvis anticipa la dirección pedida. Al correr todavía hay que
   // sostener el peso sobre la pierna de apoyo mientras se frena.
   let restante=ang(solicitado-dir)
   if(Math.abs(restante)>3.095)restante=mano(m.giro,v)*Math.abs(restante)
   const margen=.21+2.94*(1-suave((v-.18)/2.05))**2
   objetivo=v>.06?dir+tope(restante,margen):solicitado
 }else if(v>.08&&Math.abs(ang(dir-a))<.39)objetivo=dir
 let error=ang(objetivo-a)
 if(Math.abs(error)>3.095)error=mano(m.giro,v)*Math.abs(error)
 const impulso=C.aceleracionGiro
 const inicio=Math.abs(error)+m.giro*m.giro/(2*impulso)
 const admisible=C.giroManual*(.726+.274*suave((inicio-.44)/1.11))
 const maximo=Math.min(admisible,Math.sqrt(Math.abs(error)*1.62*impulso))
 const pedido=tope(error*13.8,maximo)
 const giro=m.giro+tope(pedido-m.giro,impulso*dt)
 return Math.abs(giro)<.00001?a:a+dt*giro
}
// Se usa el desplazamiento aceptado por la colisión, también en el deslizamiento
// junto a una pared. Las piernas no reciben la velocidad ficticia contra un muro.
export function completarPaso(w,desde,hasta,dt,rumboPedido,guiado){
 const m=w.mando,a=w.data.a
 const vx=(hasta[0]-desde[0])/dt,vy=(hasta[1]-desde[1])/dt
 const beta=1-Math.exp(-dt/.07)
 const acel=(v,actual,anterior)=>actual+(tope((v-anterior)/dt,16)-actual)*beta
 m.ax=acel(vx,m.ax,m.vx);m.ay=acel(vy,m.ay,m.vy)
 m.vx=vx;m.vy=vy;m.rumbo=rumboPedido
 const dir=rumbo(vx,vy)
 if(guiado){
  if(w.speed>.025)w.data.a+=tope(ang(dir-a),C.giro*dt)
 }else{
  const rozando=Math.hypot(vx-w.vel[0],vy-w.vel[1])>.012
  // La pared limita el paso lateral. Mientras roza, amortiguar el arco
  // de salida para no empujar de nuevo al cuerpo hacia el mismo rincón.
  m.rozamiento=rozando?.196:Math.max(0,(m.rozamiento||0)-dt)
  if(rozando&&w.speed>.025&&rumboPedido!==null){
   // La normal del muro absorbe la componente que empuja contra él.
   // Dejar que los apoyos sigan la tangente que sí permite el contacto.
   const diferencia=ang(rumboPedido-dir)
   if(Math.abs(diferencia)<1.852)m.rumbo=dir+tope(diferencia,.112)
  }
  w.data.a=virar(m,a,w.speed,dir,dt)
  if(rozando){
    const k=Math.min(1,C.correr/(w.speed||1))
    w.vel=w.speed<.009?[0,0]:[vx*k,vy*k]
  }
 }
 m.giro=(w.data.a-a)/dt
}
