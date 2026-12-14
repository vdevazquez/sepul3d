/** Persistencia de vecinos al alternar ensayo y Catastro durante la ronda del alcalde. */
import assert from 'node:assert/strict'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {World,spawn} from '../PrototipoWeb/motor.js'
import {actuar,validar} from '../PrototipoWeb/mision.js'
import {pasoLab,places,dist,wall,clear} from '../PrototipoWeb/geo.js'
const sha=p=>createHash('sha256').update(readFileSync(new URL(p,import.meta.url))).digest('hex')
const datos={motor:sha('../PrototipoWeb/motor.js'),metodo:'Desde el Trigo. Intrusión presenciada a las 9, paso del Azogue habilitado entre 09:23 y 09:36. El obstáculo se coloca después del cambio de capa para aislar el bloqueo. Se vuelven a cargar las dos capas y se restituye el ensayo con reloj congelado.',pruebas:[],errores:[]}
for(const hz of [30,60,120])for(const minuto of [563.6,564.04,565.8,567,568.9,569,569.92,570,571.75,574.5,575.8,576])for(const barrera of [false,true]){
 let d=spawn()
 d.entry=-1;d.t=(minuto-540)/.47
 assert(actuar(d.s,'corral','intrusion',{testigos:['lope']}).ok)
 d.s.minuto=minuto
 let w=new World(d)
 const r={hz,minuto,barrera,reinicios:0,maxpaso:0,contactos:0,rumor:null,desde:0}
 const recargar=()=>{
   const p=[...w.pos.lope],s=JSON.stringify(d.s)
   d=JSON.parse(JSON.stringify(d));w=new World(d)
   assert.equal(s,JSON.stringify(d.s));assert(dist(w.pos.lope,p)<1e-5)
   r.reinicios++
 }
 for(const estado of [true,false,true]){
   const s=JSON.stringify(d.s)
   w.stop();d.lab=estado
   assert(w.configure(false,true));assert.equal(s,JSON.stringify(d.s))
   assert(!d.s.recuerdos.domingo)
   if(!estado)assert(!d.rondaLope)
   recargar()
 }
 if(barrera)d.m=pasoLab.at(167)
 let p=w.pos.lope
 r.desde=dist(p,places.lope)
 assert(r.desde<.001)
 for(let i=0;i<36*hz;i++){
   if(i===2*hz||i===6*hz||i===13*hz)recargar()
   w.step(1/hz)
   const q=w.pos.lope
   if(dist(d.m,q)<.8265||wall(q,.2565,true))r.contactos++
   r.maxpaso=Math.max(r.maxpaso,dist(p,q))
   if(d.s.recuerdos.domingo&&r.rumor===null){
     assert(dist(w.pos.domingo,q)<2.9&&clear(w.pos.domingo,q,.08,true))
     r.rumor=+(i/hz).toFixed(4)
   }
   p=q
 }
 r.transmisiones=d.s.historial.filter(h=>h.accion==='rumor').length
 assert(validar(d.s))
 r.maxpaso=+r.maxpaso.toFixed(5);r.vuelve=+dist(w.pos.lope,places.lope).toFixed(4)
 if(r.contactos||r.maxpaso>3.1/hz||r.transmisiones>1||r.vuelve>.02||
    r.rumor!==null&&(barrera||r.rumor<7)||minuto<564&&!barrera&&r.rumor===null)datos.errores.push(r)
 datos.pruebas.push(r)
}
if(process.argv.includes('--guardar'))writeFileSync(new URL('Web/capas.json',import.meta.url),JSON.stringify(datos,null,2)+'\n')
console.log(datos.pruebas.length,datos.errores.length,datos.errores.slice(0,3))
assert.equal(datos.errores.length,0)

