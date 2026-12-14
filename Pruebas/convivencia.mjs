/** Prueba a 60 Hz en coordenadas reales del modelo. Las dos rondas duran 220,54 s.
 * Descarta los saltos adrede al arrancar una partida nueva o fuera del campo de 47 m. */
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {World,spawn,angle} from '../PrototipoWeb/motor.js'
import {main,pasoLab,wall,dist,height,places,nearObstacle} from '../PrototipoWeb/geo.js'
const informe={modo:'Física a 60 Hz sin WebGL. Cuerpos de radio 0,257 m y contacto horizontal en planta.',muestras:0,defectos:{},casos:[]}
const dt=1/60
function fallo(nombre,valor,datos) {
 const obj=informe.defectos[nombre]??={n:0,max:-Infinity}
 obj.n++;if(valor>obj.max){obj.max=valor;obj.datos=datos}
}
const prueba=(tipo,pk=0,cars=false)=>{
 const data=spawn(),primero=tipo==='ruta'
 data.lab=true
 if(primero){
  data.entry=8.24;data.m=main.at(data.entry);data.ma=1.28
 }else{
  data.entry=-1;data.p=pasoLab.at(pk);data.s.minuto=563.6
 }
 const w=new World(data),d=w.data,caso={tipo,pk,cars,ticks:0,colaMinima:99,caminantes:{},incidencias:0}
 informe.casos.push(caso)
 assert(w.configure(cars,true))
 if(primero)w.startWalk(main)
 const observacion=(id,n,vec,otros,sigma)=>{
  const actual=n?.p
  if(!actual){delete vec[id];return}
  const k=caso.caminantes[id]??={n:0,elvira:99,mula:99,vel:0,giro:0,maxPendiente:0,parado:0}
  const ant=vec[id],p=actual
  const dep=dist(p,d.p),dem=dist(p,d.m)
  const datos=[tipo,pk,cars,d.t,id,p,d.p,d.m]
  if(dep<k.elvira){k.elvira=dep;k.tElvira=d.t}
  if(dem<k.mula){k.mula=dem;k.tMula=d.t}
  k.n++
  if(dep<.5315)fallo('elvira',.532-dep,datos)
  if(dem<.8265)fallo('mula',.827-dem,datos)
  const h=wall(p,.2565,true)
  if(h)fallo('pared',.257-h.d,[...datos,h])
  for(const obs of otros){
   if(obs[0]===p)continue
   const c=nearObstacle(p,obs,.2565)
   if(c)fallo('otro',c.reach-c.d,[...datos,obs])
  }
  if(ant){
   const v=dist(ant.p,p)/dt,omega=Math.abs(angle(n.a-ant.a))/dt
   const pend=Math.abs(height(ant.p)-height(p))/Math.max(.0005,dist(ant.p,p))
   k.maxPendiente=Math.max(k.maxPendiente,pend)
   if(v>k.vel) {k.vel=v;k.tVel=d.t}
   if(v<.04&&!sigma)k.parado++
   if(v>3)fallo('salto',v,[...datos,ant.p])
   k.giro=Math.max(k.giro,omega)
  }
  vec[id]=n
  informe.muestras++
 }
 const prev={}
 for(let i=0;i<(primero?6700:60*225);i++){
  if(primero&&[55,2820].includes(i))assert(w.act('mula',i===55?'tomar':'soltar').ok)
  const input=primero&&i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{}
  w.step(dt,input)
  caso.ticks++
  const otros=[...w.solid,...w.vecinos.gente.filter(Boolean).map(n=>[n.p,.257])]
  if(w.ronda)otros.push([w.pos.lope,.257])
  for(let j=0;j<2;j++)observacion('peaton'+j,w.vecinos.gente[j],prev,otros,false)
  observacion('lope',w.vecinos.lope,prev,otros,w.ronda?.visita)
  for(let j=0;j<w.state.cola;j++)caso.colaMinima=Math.min(caso.colaMinima,dist(d.p,w.pos['fila'+j])-.532,dist(d.m,w.pos['fila'+j])-.827)
  if(primero&&!w.follow) {assert.equal(w.info,'Fin del recorrido.');break}
 }
 if(primero){
  assert(caso.caminantes.peaton0.elvira<2.1&&caso.caminantes.peaton1.elvira<2.1)
  assert(caso.caminantes.peaton1.tElvira<caso.caminantes.peaton0.tElvira)
 }
}
prueba('ruta')
for(const pk of [24,51,78,94,105,129,144,167,174,183])prueba('quieta',pk)
prueba('ruta',0,true)
if(process.argv.includes('--guardar'))writeFileSync(new URL('Web/convivencia.json',import.meta.url),JSON.stringify(informe,null,2)+'\n')
console.log(JSON.stringify({muestras:informe.muestras,defectos:informe.defectos,ruta:informe.casos[0]}))
console.table(informe.casos.map(({pk,caminantes:c})=>({pk,...Object.fromEntries(Object.entries(c).flatMap(([k,r])=>[[k+'Vel',r.vel.toFixed(2)],[k+'Parado',Math.round(r.parado/60)],[k+'Pend',r.maxPendiente.toFixed(2)]]))})))
assert.deepEqual(informe.defectos,{})
