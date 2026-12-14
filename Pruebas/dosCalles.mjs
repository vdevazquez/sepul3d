/** Guardados del plano 7 y anteriores. Elvira y su mula, sin ramal, en dos
 * zonas de ensayo que necesitan correcciones simultáneas e independientes.
 * Posiciones sintéticas sobre los contornos reales. No se simula una travesía.
 */
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {spawn,World,C} from '../PrototipoWeb/motor.js'
import {dist,wall} from '../PrototipoWeb/geo.js'
import {afectaFernan} from '../PrototipoWeb/recuperarFernan.js'
import {estorbaLevante} from '../PrototipoWeb/recuperarLevante.js'
import contornos from '../PrototipoWeb/contornos.json' with {type:'json'}
import {PLANO} from '../PrototipoWeb/continuidad.js'
const centro=({puntos:p})=>[0,1].map(i=>p.reduce((s,q)=>s+q[i],0)/p.length)
const fg=contornos.filter(p=>p.id==='Fernan12').map(centro)
const es=contornos.filter(p=>p.id==='Levante').map(centro)
assert(fg.length===9&&es.length===6)
const salida={criterio:'Centros de nueve polígonos de Fernán González 12 y de seis frentes de Levante del Salvador. Se comparan ambos papeles y cuatro orientaciones. Cuando los dos cuerpos están en zonas distintas se comprueban las dos recolocaciones y una segunda lectura.',plano:PLANO,casos:0,sinConflicto:0,fueraDeLaBase:0,conError:0,reaperturas:0,muestras:[],maximos_m:[0,0]}
for(const [i,a] of fg.entries())for(const [j,b] of es.entries())for(const elvira of [true,false]){
 for(const ma of [0,Math.PI/2,Math.PI,-Math.PI/2]){
  const d=spawn();d.plano=7;d.lab=true;d.entry=-1;d.s.ramal=false;d.p=elvira?a:b;d.m=elvira?b:a;d.ma=ma
  if(!afectaFernan(d.p,d.m,d.ma,false)||!estorbaLevante(d)){salida.sinConflicto++;continue}
  if(wall(d.p,C.radioElvira-.0005,false)||wall(d.m,C.radioMula-.0005,false)){salida.fueraDeLaBase++;continue}
  salida.casos++
  const q=structuredClone(d)
  try{
   const w=new World(q),r=w.data
   assert(w.ajustePlano)
   assert.equal(r.plano,PLANO)
   assert(!afectaFernan(r.p,r.m,r.ma,false)&&!estorbaLevante(r))
   assert(!wall(r.p,C.radioElvira-.0005,true)&&!wall(r.m,C.radioMula-.0005,true))
   assert.deepEqual(r.s,d.s)
   assert(!r.s.ramal)
   const cambios=[dist(r.p,d.p),dist(r.m,d.m)]
   assert(cambios.every(x=>x>0&&x<6))
   for(let k=0;k<2;k++)salida.maximos_m[k]=Math.max(salida.maximos_m[k],cambios[k])
   const nota={i,j,elvira,ma,inicial:[d.p,d.m],final:[r.p,r.m,r.ma]}
   if(i===1&&j===1)salida.muestras.push(nota)
   const leido=new World(JSON.parse(JSON.stringify(r)))
   assert(!leido.ajustePlano)
   assert.deepEqual(leido.data,r)
   salida.reaperturas++
  }catch(e){
   if(salida.conError++<3)console.error({i,j,elvira,ma},e.message,e.stack.split('\n').slice(1,3))
  }
 }
}
console.log(salida.casos,salida.sinConflicto,salida.fueraDeLaBase,salida.conError,salida.reaperturas,salida.maximos_m)
assert.equal(salida.conError,0)
assert(salida.casos>=36&&salida.casos===salida.reaperturas)
if(process.argv.includes('--guardar'))writeFileSync(new URL('Web/dosCalles.json',import.meta.url),JSON.stringify(salida,null,2)+'\n')
