// Cruce corto a través del paso de laboratorio. No se altera ni el rectángulo libre ni la guía.
import {spawn,bearing,angle,offset,World,C} from '../PrototipoWeb/motor.js'
import {pasoLab as L,wall,dist,height,bajoArco,techoPaso} from '../PrototipoWeb/geo.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const web=new URL('Web/',import.meta.url),file=new URL('encuadre.json',web)
const red=x=>+x.toFixed(5)
const hash=file=>createHash('sha256').update(readFileSync(file)).digest('hex')
function cruzar(Motor,hz,modo,sentido,ramal){
 const d=spawn(),origen=sentido>0?154:182,fin=sentido>0?182:154
 d.lab=true;d.entry=-1;d.t=0;d.s.ramal=ramal
 d.p=L.at(origen);d.a=d.yaw=bearing(d.p,L.at(origen+sentido*2))
 if(ramal){d.m=L.at(origen-sentido*1.954);d.ma=d.yaw}
 const w=new Motor(d)
 let prev,prevDs,minBrazo=1e6,maxCambio=0,pkCambio=0,n=0,recortes=0,choques=0,maxGiro=0,variacion=0
 w.startWalk(L,sentido,C.andar,fin)
 for(let i=0;i<30*hz;i++){
  const m=L.near(d.p).m,yaw=d.yaw
  w.step(1/hz)
  const a=w.camera(1/hz,false,modo)
  const ds=prev&&Math.hypot(dist(a.position,prev.position),a.z-prev.z)
  if(m>161&&m<177){
   minBrazo=Math.min(minBrazo,a.arm);n++
   if(wall(a.position,.125,true,a.z)||a.z<height(a.position)+.12||bajoArco(a.position)&&a.z>techoPaso-.12)choques++
   // Test de un punto de suelo detrás del pivote, complementado con pies animados en Figuras/Apoyo.
   const q=offset(d.p,d.a,-.43),alfa=Math.atan2(a.z-height(q),dist(q,a.position))
   if(alfa-a.pitch>C.fovVertical*Math.PI/360)recortes++
   maxGiro=Math.max(maxGiro,Math.abs(angle(d.yaw-yaw))*hz)
   if(ds>maxCambio){pkCambio=m;maxCambio=ds}
   variacion=Math.max(variacion,Math.abs(ds-prevDs))
  }
  prev=a;prevDs=ds
  if(!w.follow)break
 }
 assert(Math.abs(L.near(d.p).m-fin)<.13&&n>8*hz,'Recorrido incompleto')
 return {hz,movimientoReducido:modo,sentido,ramal,n,brazoMin_m:red(minBrazo),recortes,choques,maxCambio_m:red(maxCambio),pkCambio:red(pkCambio),maxGiro_rad_s:red(maxGiro),variacion_m:red(variacion)}
}
const cuatro=(motor,hz,modo)=>[1,-1].flatMap(s=>[false,true].map(r=>cruzar(motor,hz,modo,s,r)))
const test=[30,60,120].flatMap(hz=>[false,true].flatMap(m=>cuatro(World,hz,m)))
const ant=process.env.MOTOR_ANTERIOR
const base=ant?{sha256:hash(ant.replace('.mjs','.js')),casos:cuatro((await import(ant)).World,60,false)}:JSON.parse(readFileSync(file)).anterior
const info={nombre:'Paso asistido por el Azogue, ambos sentidos, con y sin ramal, 28 m de recorrido',medicion:'Entre PK 161 y 177 del paso de laboratorio. Movimiento por muestra a frecuencia de simulación, no mide cuadros por segundo.',anterior:base,actual:hash(new URL('../PrototipoWeb/motor.js',import.meta.url)),test}
console.table(test)
for(const v of test){
 assert.equal(v.choques,0)
 assert.equal(v.recortes,0)
 assert(v.brazoMin_m>2.45)
 assert(v.maxCambio_m<.17*60/v.hz+.03)
}
if(process.argv.includes('--guardar'))writeFileSync(file,JSON.stringify(info,null,2)+'\n')
