/** Prueba de maniobra y colisión en coordenadas reales a ritmo de simulación fijo. */
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {World,spawn,restore,C,offset,angle,bearing} from '../PrototipoWeb/motor.js'
import {main,hill,arranqueSubida,parts,height,wall,dist,onStairs,fixedObstacles,nearObstacle,move,places} from '../PrototipoWeb/geo.js'
import {bordeVertices,bordeCells,bordeZ,bordeFaces} from '../PrototipoWeb/borde.js'
const dt=1/C.simulacionHz,report={metodo:'World.step a 60 Hz en metros locales. Sin medir velocidad de dibujo.',condiciones:C}
const fresh=(p=[68,-21],yaw=0)=>{
 const d=spawn();d.lab=true;d.p=p;d.entry=-1;d.a=d.yaw=yaw
 return new World(d)
}
function maniobra(run){
 const w=fresh([68,-25]),accel=[],brake=[]
 let i=0,v=0,target=run?C.correr:C.andar
 while(w.speed<target-1e-5&&i++<80){
   w.step(dt,{y:1,run});accel.push((w.speed-v)/dt);v=w.speed
 }
 assert(Math.abs(v-target)<1e-5)
 const after=w.data.p
 while(w.speed>1e-5&&i++<130){
   w.step(dt);brake.push((v-w.speed)/dt);v=w.speed
 }
 assert(w.speed<1e-5)
 let center=[],radios=[]
 // Un círculo estable con palanca horizontal a 1 rad/s. C.giro limita la orientación del cuerpo.
 const u=fresh([66,-23]);let maxGiro=0
 for(let j=0;j<600;j++){
   const prev=u.data.a
   u.step(dt,{y:1,run,turn:1})
   maxGiro=Math.max(maxGiro,Math.abs(angle(u.data.a-prev))/dt)
   if(j===120)center=offset(u.data.p,u.data.yaw+Math.PI/2+dt*.5,target*dt/(2*Math.sin(dt*.5)))
   if(j>=120)radios.push(dist(u.data.p,center))
 }
 assert(Math.max(...radios)-Math.min(...radios)<.001,'El giro tocó un obstáculo')
 assert(maxGiro<C.giro+.001)
 return {velocidad_Objetivo_m_s:target,segundos_acelerando:accel.length*dt,metros_acelerando:dist(after,[68,-25]),aceleracionMax_m_s2:Math.max(...accel),segundos_frenada:brake.length*dt,metros_frenada:dist(after,w.data.p),frenadaMax_m_s2:Math.max(...brake),radioMedioGiro_1_rad_s:radios.reduce((a,b)=>a+b)/radios.length,maxGiroActor_rad_s:maxGiro}
}
report.andar=maniobra(false);report.correr=maniobra(true)
const reset=fresh();reset.data.a=Math.PI
reset.step(dt,{y:1});report.giroRealMax_rad_s=Math.abs(angle(Math.PI-reset.data.a))/dt
assert(Math.abs(report.giroRealMax_rad_s-C.giro)<1e-5)
function recua(){
 const w=new World(),d=w.data
 let first=null,maxMove=0
 for(let i=0;i<60*48;i++){
  const m=d.m;w.step(dt);maxMove=Math.max(maxMove,dist(m,d.m))
  if(first===null&&w.nearby().includes('mula'))first=d.t
  assert(!wall(d.m,.56,d.lab))
 }
 assert.deepEqual(d.m,[31,-36.8]);assert(maxMove<1.33/60)
 const parked=d.m
 let a=fresh();a.data.m=[66,-21];a.data.ma=Math.PI/2;a.updateNPCs()
 for(const act of ['tomar','soltar','tomar'])assert(a.act('mula',act).ok)
 const old=JSON.stringify(a.data)
 a=new World(restore(JSON.parse(old)))
 assert(a.data.s.ramal)
 const n=fresh(arranqueSubida.slice());n.data.m=[21.2,.27];n.updateNPCs()
 const status=n.act('mula','tomar')
 let on=0
 if(status.ok){
  n.startWalk(hill)
  for(let i=0;i<600;i++){
   n.step(dt);if(onStairs(n.data.m))on++
  }
  assert(!on)
  assert(n.act('mula','soltar').ok)
 }
 return {alcance_s:first,paso_max_m:maxMove,patio:parked,soltar_retomar_recargar:true,subida:{antes:status.texto,muestras_mula_en_eje_escalera:on,metros:hill.near(n.data.p).m}}
}
report.mula=recua()
const fixed=fixedObstacles(true,true)
for(const obj of fixed){
 let [center,rad,h,box]=obj
 let a=box?Math.atan2(box.a,box.b)+Math.PI/2:Math.PI/3
 let start=offset(center,a,rad+.32)
 let dest=move(start,center,.275,true,[obj])
 assert(!nearObstacle(dest,obj,.2745))
 assert(dist(dest,center)>=rad+.2744)
}
let w=fresh(fixed[0][0]);assert(!w.configure(true,true))
w.data.p=[68,-21];assert(w.configure(true,true))
report.obstaculos={comprobados:fixed.length,impideSuperponerVehiculo:true}
let maxErr=0,total=0
for(const [a,b,c,type] of bordeFaces){
 const [p,q,r]=[a,b,c].map(i=>bordeVertices[i])
 for(let i=1;i<=5;i++)for(let j=1;j<=6-i;j++){
   let point=p.map((v,k)=>(i*v+j*q[k]+(7-i-j)*r[k])/7)
   let z=bordeZ(point[0],point[1]);assert(Number.isFinite(z))
   maxErr=Math.max(maxErr,Math.abs(z-point[2]));total++
 }
}
assert(maxErr<1e-6)
report.barbacana={caras:bordeFaces.length,celdas:bordeCells.size,puntosMuestreados:total,maxErrorZ_m:maxErr}
const base=fresh(main.at(110));base.data.yaw=bearing(base.data.p,main.at(111));base.data.a=base.data.yaw
const positions=[]
for(let r of [1.15,3.65,5.9]){
 base.data.zoom=r;const view=base.camera(.25);positions.push({rueda:r,distancia:view.arm,obstaculo:!!wall(view.position,.12,true)})
}
report.camara={posiciones:positions,alturaVista:base.camera(.25,true).z-height(base.data.p)}
assert(Math.abs(report.camara.alturaVista-1.65)<1e-6)
if(process.argv.includes('--guardar'))writeFileSync(new URL('Web/maniobra.json',import.meta.url),JSON.stringify(report,null,2))
console.log(JSON.stringify(report))
