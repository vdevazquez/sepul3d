// Recorridos a través de la malla real y hasta la interacción de Inés.
// El mapa de relieve de T02 no participa en height ni en los controles de contacto.
import {spawn,bearing,World} from '../../../PrototipoWeb/motor.js'
import {dist,height,wall,places} from '../../../PrototipoWeb/geo.js'
import {patronCarcel} from './carcel.js'
import mod from './Modulo.json' with {type:'json'}
import {createHash} from 'node:crypto'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const punto=([u,v])=>mod.A.map((a,i)=>a+u*mod.T[i]+v*mod.N[i])
const n=x=>+x.toFixed(7)
function marcha(inicio,fin,hz,primera,carrera,ines=false){
 const d=spawn()
 d.p=inicio.slice();d.yaw=d.a=bearing(inicio,fin);d.lab=true;d.entry=-1
 const w=new World(d),dt=1/hz
 let lecturas=0,viaje=0,pico=0,roces=0,menor=Infinity,alcanzado=false
 let traza=createHash('sha256'),paños=[],h0=height(inicio),ultimo=dist(inicio,fin)
 for(let i=0;i<hz*15;i++){
  const p=d.p.slice()
  w.step(dt,{y:1,run:carrera})
  const z=height(d.p),cam=w.camera(dt,primera,false)
  const tipo=patronCarcel(...d.p).tipo
  if(paños.at(-1)!==tipo)paños.push(tipo)
  menor=Math.min(menor,cam.z-height(cam.position))
  if(wall(cam.position,.125,true,cam.z)||cam.z<height(cam.position)+.126)roces++
  viaje+=dist(d.p,p);pico=Math.max(pico,Math.abs(z-h0));h0=z
  lecturas++
  traza.update(JSON.stringify([...d.p,z,...cam.position,cam.z].map(n)))
  ultimo=Math.min(ultimo,dist(d.p,fin))
  if(ines?w.nearby().includes('ines'):ultimo<.13){alcanzado=true;break}
 }
 return {hz,primera,carrera,alcanzado,lecturas,distancia_m:n(viaje),restante_m:n(ultimo),salto_vertical_m:n(pico),menor_cota_ojo_m:n(menor),roces,paños,sha256:traza.digest('hex')}
}
const tramos=[
 ['Cárcel',punto([3.15,2.13]),punto([15.46,2.17])],
 ['Fajas',punto([7.98,6.6]),punto([7.98,1.3])],
 ['Puesto',punto([6.52,4.35]),places.ines,true]]
let pasos=[]
for(const [nombre,a,b,ines]of tramos)for(const vuelta of (ines?[false]:[false,true])){
 const [inicio,fin]=vuelta?[b,a]:[a,b]
 for(const hz of [30,60,120])for(const primera of [false,true])for(const carrera of [false,true]){
  const r=marcha(inicio,fin,hz,primera,carrera,ines)
  pasos.push({nombre,vuelta,...r})
 }
}
const errores=pasos.filter(o=>!o.alcanzado||o.roces)
const datos={
 nota:'Trazas de World con la cámara del juego. En Puesto se busca el radio y la visibilidad que habilitan la interacción con Inés. Las frecuencias prueban integración temporal sin medir GPU.',
 recorridos:tramos,pasadas:pasos.length,con_error:errores.length,
 lecturas:pasos.reduce((s,o)=>s+o.lecturas,0),mayor_incremento_vertical_m:Math.max(...pasos.map(o=>o.salto_vertical_m)),
 menor_cota_ojo_m:Math.min(...pasos.map(o=>o.menor_cota_ojo_m)),pasos}
console.log({...datos,pasos:undefined},errores.slice(0,2))
assert.equal(errores.length,0)
if(process.argv[2])writeFileSync(process.argv[2],JSON.stringify(datos,null,1)+'\n')
