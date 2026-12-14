import {dist,closest,wall,invadido,ejePaso,feet,clear,onStairs,height,enCierre} from './geo.js'
import {salvarGiro} from './rescate.js'
import {salvarPretil} from './recuperarPretil.js'
import {salvarLevante} from './recuperarLevante.js'
import {salvarFernan} from './recuperarFernan.js'
import {salvarSoportal} from './recuperarSoportal.js'
import {salvarMuretes} from '../Arte/Subida/Ladera/salvar.js'
import C from './control.json' with {type:'json'}
// La versión del relato y la del plano son independientes.
// El plano 9 separa el acceso inferior de la calle alta en Fernán González 12.
// El plano 10 incorpora el murete de la Subida, la curva y la peana junto al corral.
export const PLANO=10
function dentro(p,v){
 let dentro=false
 for(let j=v.length-1,i=0;i<v.length;j=i++){
  const a=v[i],b=v[j]
  if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])dentro=!dentro
 }
 return dentro
}
export function rozandoJamba(p,r){
 return Math.abs(p[0])<5&&Math.abs(p[1]-75)<4&&feet.some(v=>dentro(p,v)||v.some((a,i)=>dist(p,closest(p,a,v[(i+1)%v.length]))<r))
}
function ajustar(p,r,mula){
 // Las partidas del primer umbral pueden quedar en el pie norte del nuevo arco.
 // En ese caso se proyecta hacia el eje de paso de ensayo, sin cruzar las bocas.
 const bajo=rozandoJamba(p,r)
 if(!bajo&&!invadido(p,r))return p
 const valido=q=>!wall(q,r,true)&&!rozandoJamba(q,r)&&!invadido(q,r)&&(!mula||!onStairs(q))
 if(bajo){
  const q=ejePaso.near(p)
  if(q.d<2.1&&valido(q.q))return q.q
 }
 // Un banco, una papelera o un pilar nuevo pueden coincidir con una posición
 // guardada. Solo se acepta un punto de la misma calle, sin atravesar el Catastro.
 for(let k=1;k<=30;k++){
  const d=.05*k
  for(let i=0;i<32;i++){
   const a=Math.PI*i/16,q=[p[0]+d*Math.cos(a),p[1]+d*Math.sin(a)]
   if(valido(q)&&Math.abs(height(q)-height(p))<.75&&clear(p,q,.045,false))return q
  }
 }
 throw Error('La posición guardada necesita comprobarse con este plano.')
}
export function adaptarPlano(d){
 if(d.plano===PLANO)return !!d.lab&&salvarGiro(d,ajustar)
 if(d.plano!==undefined&&![1,2,3,4,5,6,7,8,9].includes(d.plano))throw Error('Esta partida necesita otra versión del plano.')
 if(!d.lab){d.plano=PLANO;return false}
 // Comprobar los tres lotes añadidos. Los guardados del plano 9 ya resolvieron las obras previas.
 const muretes=salvarMuretes(d)
 if(d.plano===9){d.plano=PLANO;return muretes}
 // Con la mula suelta pueden coincidir dos incidencias en calles distintas.
 // Aplazar el ajuste de la raíz distante hasta que se haya probado su propio
 // acceso conserva el lado del pretil, la orientación y el rastro de grano.
 const separados=!d.s.ramal&&dist(d.p,d.m)>8
 const rastro=d.trail
 const fernan=salvarFernan(d,separados?p=>p:ajustar)
 if(fernan&&!separados){d.plano=PLANO;return true}
 if(salvarLevante(d,ajustar)||salvarGiro(d,ajustar)||salvarPretil(d,ajustar)||salvarSoportal(d,ajustar)){
  if(d.hilo)d.trail=rastro
  delete d.impulso
  d.plano=PLANO
  return true
 }
 const p=ajustar(d.p,C.radioElvira-.0005,false),m=ajustar(d.m,C.radioMula-.0005,true)
 const cambio=muretes||fernan||p!==d.p||m!==d.m
 if(cambio||d.trail.some(q=>enCierre(q,.1))){d.p=p;d.m=m;if(!d.hilo)d.trail=[];delete d.impulso}
 d.plano=PLANO
 return cambio
}
