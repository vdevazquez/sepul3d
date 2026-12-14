/**
 * Muestreo de las mismas articulaciones que se usan en la prueba de calle.
 * La raíz del GLB queda en su sitio. El desplazamiento real y el rumbo se
 * guardan como curvas separadas para que los gobierne el motor de destino.
 */
import {T,V,Q,tau,tope} from './taller.mjs'
import {marco,llano,avanzar} from './apoyo.mjs'
import {Marcha,frecuenciaEstable} from './marcha.mjs'
import {montar,andar,DURACION,costado} from './arriera.mjs'
export const coleccion=[
 {id:'Subir',modo:'subida',duracion:DURACION},
 {id:'En_alto',modo:'alto',duracion:2.86,ciclico:true},
 {id:'Paso',modo:'marcha',v:1.482,w:0,vueltas:3,ciclico:true},
 {id:'Trote',modo:'marcha',v:3.12,w:0,vueltas:4,ciclico:true},
 {id:'Giro_I',modo:'marcha',v:.877,w:-.874,vueltas:3,ciclico:true},
 {id:'Giro_D',modo:'marcha',v:.877,w:.874,vueltas:3,ciclico:true},
 {id:'Retroceso',modo:'marcha',v:-.621,w:0,vueltas:2,ciclico:true},
 {id:'Detener',modo:'parada',v:1.482,w:0,duracion:2.63},
 {id:'Bajar',modo:'descenso',duracion:DURACION},
 {id:'Bajar_cuesta',modo:'descenso',duracion:DURACION,pendiente:.12},
 {id:'Acudir',modo:'retorno',duracion:5.28}
]
function capturar(a,c,m,r,t,contactos){
 const pose=[[0,0,0,0,0,0,1]]
 for(const modelo of [c,a]){
  for(const n of modelo.rig.nudos)pose.push([...n.b.position,...n.b.quaternion])
 }
 const anclas={
  cascos:c.patas.map(p=>p.huesos[4].p.toArray()),contactos:m.cascos.map(p=>!p.vuelo),
  estribos:c.estribos.map(p=>p.estribo.p.toArray()),palmas:a.palmas().map(v=>v.toArray()),
  agarre:contactos?.manos.map(p=>p.recoge)??[false,false],
  botas:contactos?.botas.map(p=>p.enHierro)??[false,false],
  pelvis:a.cadera.p.toArray(),clave:contactos?.clave??null
 }
 return {t,pose,raiz:[...r.p,r.a],anclas}
}
export function diferencias(a,b){
 let posicion=0,angulo=0
 for(let i=0;i<a.pose.length;i++){
  const u=a.pose[i],v=b.pose[i]
  posicion=Math.max(posicion,V().fromArray(u).distanceTo(V().fromArray(v)))
  angulo=Math.max(angulo,Q().fromArray(u,3).angleTo(Q().fromArray(v,3)))
 }
 return {posicion,angulo}
}
export function generar(a,c,config){
 const {id,modo,ciclico=false,v=0,w=0,pendiente=0}=config
 const piso=pendiente?(x,z)=>-z*pendiente:llano
 const hz=frecuenciaEstable(v,w)
 const duracion=config.duracion??config.vueltas/hz
 const n=config.vueltas?Math.ceil(30/hz)*config.vueltas:Math.ceil(30*duracion)
 const dt=duracion/(2*n)
 const previo=modo==='marcha'?n*6:modo==='parada'?Math.ceil(3.35/dt):0
 let r=avanzar(marco(0,0,0,piso),v,w,-previo*dt,piso)
 const m=new Marcha(c,r,piso),claves=[]
 m.fase=.317215
 a.neutral=null
 for(let j=-previo;j<=n*2;j++){
  const t=j*dt
  // Mantener la respiración y el movimiento de orejas periódicos al cortar
  // un bucle. El tiempo de los cascos y el de las ruedas de control es real.
  if(ciclico)m.horas=.414*Math.sin(tau*t/duracion)-(j===-previo?0:dt)
  let marcha=v
  if(modo==='parada'&&j>0)marcha=Math.max(0,v-3.34*t)
  if(modo==='retorno')marcha=Math.max(0,Math.min(1.476,t*2.15,(3.94-t)*3.34))
  if(j!==-previo)r=avanzar(r,marcha,w,dt,piso)
  m.actualizar(r,j===-previo?0:dt,marcha,w)
  if(j<0)continue
  let fase=DURACION
  if(modo==='subida')fase=t
  if(modo==='descenso')fase=DURACION-t
  let contactos
  if(modo==='retorno')andar(a,r,marco(0,-7.067,Math.PI,llano),llano,t,0)
  else contactos=montar(a,c,m,r,piso,fase)
  if(j%2===0)claves.push(capturar(a,c,m,r,t,contactos))
 }
 // Los signos q y -q dan la misma rotación. Elegir siempre el más cercano.
 for(let i=1;i<claves.length;i++)for(let j=0;j<claves[i].pose.length;j++){
  const a=claves[i-1].pose[j],b=claves[i].pose[j]
  if(a[3]*b[3]+a[4]*b[4]+a[5]*b[5]+a[6]*b[6]<0)for(let k=3;k<=6;k++)b[k]*=-1
 }
 const cierre=ciclico?diferencias(claves[0],claves.at(-1)):null
 return {id,duracion,n,ciclico,cierre,pendiente,claves}
}
