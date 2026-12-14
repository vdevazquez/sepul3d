// El cliente se mueve solo durante el traslado, al igual que la arriera.
// No cambia los centros de colisión del mundo en pausa ni el estado guardado.
import {dist,lerp,wall,nearObstacle} from './geo.js'
import {rumboFila} from './figuras.js'
import {situar} from './pisadas.js'
import {apoyar} from './sombraContacto.js'
import {offset} from './motor.js'
const s=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
const interpolar=(x,a,b)=>s((x-a)/(b-a))

// Dos pasos laterales cortos. Se abre primero el pie de la derecha y se
// recoge el de la izquierda. La vuelta invierte el orden de los cuatro apoyos.
export function pasos(u,largo,atras){
 const valores=[0,0],alturas=[0,0]
 for(let i=0;i<4;i++){
  const a=4*u-i,k=(i+1)%2
  valores[k]+=.5*s(a)
  if(a>0&&a<1)alturas[k]=.064*Math.sin(Math.PI*a)**2
 }
 return [0,1].map(i=>[(valores[i]-u)*largo,(valores[i]-u)*atras,alturas[i]])
}

export function cederPaso(stage,w,marcha,salida,duracion){
 const o=stage.nodes.fila0
 if(!o?.visible||!w.state.cola)return
 const a=w.pos.fila0,r=rumboFila(0,a,w.pos.ines),d=w.data
 const n=Math.ceil(marcha.duracion*24)
 const lista=[],cerca=[]
 for(let i=0;i<=n;i++){
  const t=i*marcha.duracion/n,q=marcha.muestreo(t)
  const m=offset(q.p,q.a,.392)
  const z={t:t+salida,elvira:q.p,saco:m}
  lista.push(z)
  if(dist(q.p,a)<.835||dist(m,a)<.76)cerca.push(z)
 }
 if(!cerca.length)return
 const paso=1.28
 const inicio=Math.max(.07,cerca[0].t-paso-.28),fin=Math.min(duracion-.08,cerca.at(-1).t+paso+.25)
 if(fin-inicio<2*paso+.12)return
 const avance=t=>interpolar(t,inicio,inicio+paso)*interpolar(t,fin,fin-paso)
 const candidatos=[[.51,.07],[.57,.115],[.46,.13],[.45,0],[.37,.14]]
 for(const [largo,atras] of candidatos){
  const b=offset(offset(a,r+Math.PI/2,largo),r,-atras)
  // Medir sobre la posición efectiva de cada persona, también cuando el
  // jugador ha hecho que la cola se separe de su posición habitual.
  let libre=true
  for(let i=0;i<=10;i++){
   const p=lerp(a,b,i/10)
   if(wall(p,.345,d.lab)||dist(p,d.m)<1.62||
      w.solid.some(g=>g[0]!==a&&nearObstacle(p,g,.35))){libre=false;break}
  }
  if(!libre)continue
  let separacion=100
  for(const {t,elvira,saco} of lista){
   const p=lerp(a,b,avance(t))
   separacion=Math.min(separacion,dist(p,elvira)-.81,dist(p,saco)-.686)
  }
  if(separacion<0)continue
  const sombra=stage.shadows?.fila0
  function mostrar(t){
   const u=avance(t),p=lerp(a,b,u)
   const suelo=situar(o,p,r)
   o.userData.animate(d.t,0,0,false,suelo)
   if(u>0&&u<1)o.userData.pasoLateral(pasos(u,largo,atras))
   o.updateMatrixWorld(true)
   if(sombra)apoyar(sombra,o,suelo)
  }
  return {inicio,fin,paso,origen:a,destino:b,largo,atras,separacion,mostrar,avance}
 }
}
