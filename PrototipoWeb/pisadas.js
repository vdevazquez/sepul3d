// Las botas y los cascos se animan con el mismo paso que el controlador.
// Una caída se oye al recuperar el contacto después del vuelo de esa extremidad.
// Puede haber varios apoyos dentro de un cuadro lento, o ninguno durante el giro.
import {sueloVisual} from './figuras.js'
import {dist} from './geo.js'
import {bordeZ} from './borde.js'

export function situar(o,p,yaw){
 const base=bordeZ(...p)??sueloVisual(p),c=Math.cos(yaw),a=Math.sin(yaw)
 o.position.set(p[0],base,-p[1]);o.rotation.y=-yaw
 return (x,z)=>sueloVisual([p[0]+c*x-a*z,p[1]-a*x-c*z])-base
}
export function pisadas(nodes){
 let anterior=null,ultimo=0
 const vuelos=new WeakMap(),pasos={elvira:[],mula:[]},poses={}
 function avanzar(w){
  const {p,m,a,ma,t,s}=w.data
  const continua=anterior===w&&t>ultimo&&t-ultimo<.1
  anterior=w;ultimo=t
  const registrar=(nombre,pt,yaw,v,peso)=>{
   const actor=nodes[nombre],contactos=pasos[nombre]
   contactos.length=0
   if(nombre==='mula'&&dist(p,pt)>44){poses[nombre]=null;return}
   const suelo=situar(actor,pt,yaw)
   actor.userData.lab=!!w.data.lab
   actor.userData.mando=nombre==='elvira'?w.mando:null
   actor.userData.animate(t,v,peso,s.ramal,suelo,nombre==='mula'?s.sacos:undefined)
   poses[nombre]={w,t,x:pt[0],y:pt[1],yaw,v,peso,ramal:s.ramal,s1:s.sacos.S1,s2:s.sacos.S2,suelo}
   for(const [i,pie] of actor.userData.apoyos.entries()){
    const u=pie.userData,vuelo=u.despeje??u.vuelo??0
    const registro=vuelos.get(pie)??{t:-1,cima:0}
    if(!continua||Math.abs(registro.t-t)> .1||u.cambioForzado)registro.cima=0
    registro.t=t
    registro.cima=Math.max(registro.cima,vuelo)
    if(vuelo<=.000001){
      if(registro.cima>=.012&&!u.cambioForzado)contactos.push(i)
      registro.cima=0
    }
    vuelos.set(pie,registro)
   }
  }
  registrar('elvira',p,a,w.speed,0)
  registrar('mula',m,ma,w.ms,w.state.carga)
  return pasos
 }
 function vigente(w,nombre,pt,yaw,v,peso){
  const r=poses[nombre],{s,t}=w.data
  if(r&&r.w===w&&r.t===t&&r.x===pt[0]&&r.y===pt[1]&&r.yaw===yaw&&r.v===v&&r.peso===peso&&
   r.ramal===s.ramal&&r.s1===s.sacos.S1&&r.s2===s.sacos.S2)return r.suelo
 }
 function soltar(){poses.elvira=poses.mula=null;anterior=null}
 return {avanzar,vigente,soltar}
}
