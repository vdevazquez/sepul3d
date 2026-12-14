/** Pulsaciones con teclado digital en espacio despejado.
 * Contrasta toques y arranques desde reposo antes de afectar al guardado. */
import {pathToFileURL,fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
import {strict as assert} from 'node:assert'
const base=process.argv[2]??fileURLToPath(new URL('../..',import.meta.url))
const {World,spawn,angle}=await import(pathToFileURL(resolve(base,'PrototipoWeb/motor.js')))
const lugar=[71,-28],dt=1/60
function secuencia(direccion,n,velocidad){
 const w=new World(Object.assign(spawn(),{p:lugar.slice(),a:0,yaw:0,entry:-1,lab:true}))
 const [x,y]=direccion
 const registros=[]
 for(let i=0;i<n+60;i++){
  const p=w.data.p.slice()
  w.step(dt,i<n?{x,y,run:velocidad}:{})
  let {a,p:[e,r]}=w.data
  const proj=(x*(e-lugar[0])+y*(r-lugar[1]))/Math.hypot(x,y)
  const lateral=((e-lugar[0])*y-(r-lugar[1])*x)/Math.hypot(x,y)
  registros.push({a:angle(a)*180/Math.PI,m:proj,cruce:lateral,v:w.speed,s:Math.hypot(e-p[0],r-p[1])})
 }
 assert.equal(registros.at(-1).v,0)
 return registros
}
for(const [nombre,v] of Object.entries({W:[0,1],WD:[1,1],A:[-1,0],SA:[-1,-1],S:[0,-1]})){
 const etapas=[]
 for(const n of [1,3,6,9,12,15,18,24,30,36]){
  const p=secuencia(v,n,false).at(-1)
  etapas.push(`${n}=${Math.round(p.m*1000)}mm/${Math.round(p.a)}°`)
 }
 console.log(nombre,etapas.join(' '))
}
