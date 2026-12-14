/** Interposición a pie en 5 puntos de la calle y 9 de la ronda de Lope, también con la mula.
 * Empieza 3,54 s antes del cruce. Las posiciones de partida son casos de control, no partidas. */
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {World,spawn,bearing,offset} from '../PrototipoWeb/motor.js'
import {actuar,validar} from '../PrototipoWeb/mision.js'
import {main,pasoLab,centros,wall,dist,places,nearObstacle,clear} from '../PrototipoWeb/geo.js'
const informe={modo:'Interposición · 60 Hz en el motor sin WebGL',casos:[],errores:[]}
const dt=1/60
function cabida(p){
 const m=pasoLab.near(p).m
 if(m<pasoLab.near(centros[0]).m+.1||m>pasoLab.near(centros[1]).m-.1)return true
 const rumbo=bearing(...centros)
 // En un corte interior del tramo paralelo, cruzarse exige un diámetro
 // completo de peatón entre el borde de la mula y al menos una jamba.
 return [-1,1].some(v=>!wall(offset(p,rumbo+Math.PI/2,.827*v),.257,true))
}
for(const tipo of ['peaton','lope'])for(const mula of [false,true])for(const pk of tipo==='lope'?[0,161,163,165,167,169,171,174,177,181,183,184]:[44,53,70,83,98,118,131]){
 let d=spawn(),a=bearing(main.at(pk+.9),main.at(pk-.9)),s=tipo==='lope'?(pk===0?places.lope:pasoLab.at(pk)):offset(main.at(pk),a-Math.PI/2,.83)
 const r={tipo,pk,mula,observado:0,distancia:99,longitud:0,maxpaso:0,detenido:0,contactos:0,retorno:null}
 informe.casos.push(r)
 if(wall(s,mula?.57:.275,true)){r.omitido='la posición intersecta muro o mobiliario';continue}
 d.lab=true;d.entry=-1;d.t=tipo==='lope'?1:(144-pk)/1.13-3.54
 if(mula){
  d.m=s
  d.p=tipo==='lope'?pasoLab.at(153):main.at(pk+5)
 }else d.p=s
 assert(actuar(d.s,'corral','intrusion',{testigos:['lope']}).ok)
 d.s.minuto=563.6
 let w=new World(d)
 if(w.solid.some(o=>nearObstacle(s,o,mula?.57:.275))){
   r.omitido='hay un objeto fijo';continue
 }
 let q=tipo==='lope'?w.pos.lope:w.vecinos.gente[0]?.p
 let llego=false
 for(let i=0;i<60*(tipo==='lope'?38:13);i++){
  if(i===550||i===710||i===840||i===1270){
   const antes=w.pos.lope
   d=JSON.parse(JSON.stringify(d))
   w=new World(d)
   if(tipo==='lope')assert(dist(w.pos.lope,antes)<1e-8,'Cambio al recargar la ronda de Lope')
   r.recargas=(r.recargas||0)+1
  }
  w.step(dt)
  const p=tipo==='lope'?w.pos.lope:w.vecinos.gente[0]?.p
  if(p&&q){
   const dep=dist(p,d.p),dem=dist(p,d.m),paso=dist(p,q)
   if(paso>r.maxpaso){r.maxpaso=paso;r.max_s=d.t;r.saliente=[q,p]}
   if(dep<.5315||dem<.8265||wall(p,.2565,true))r.contactos++
   if(paso<.0005&&w.ronda&&!w.ronda.visita)r.detenido+=dt
   r.observado++;r.distancia=Math.min(r.distancia,mula?dem:dep)
   r.longitud+=paso
   if(tipo==='lope'&&dist(p,places.domingo)<2.9&&clear(p,places.domingo,.08,true))llego=true
   if(tipo==='peaton'&&main.near(p).m<pk-2)llego=true
  }
  q=p
 }
 r.alcanza=llego
 if(tipo==='lope')r.retorno=dist(q,places.lope)
 r.transmitido=!!d.s.recuerdos.domingo
 r.hayPaso=tipo!=='lope'||!mula||cabida(s)
 if(r.hayPaso!==llego||r.contactos||r.maxpaso>.052||r.retorno>1.3||tipo==='lope'&&(r.transmitido!==llego||!r.hayPaso&&r.detenido<2))informe.errores.push(r)
 assert(validar(d.s))
}
informe.espera=[]
for(const pk of [167,169])for(const zona of [false,true])for(const intervalo of [[0,6],[0,26],[14,39]]){
 // La mula estacionaria se coloca y se retira como obstáculo de ensayo
 // para aislar la espera. Lope avanza a pie en todo momento.
 let d=spawn()
 d.lab=true;d.entry=-1
 assert(actuar(d.s,'corral','intrusion',{testigos:['lope']}).ok)
 d.s.minuto=563.6
 if(!zona)d.p=pasoLab.at(150)
 let w=new World(d)
 const r={pk,elviraEnTrigo:zona,intervalo,contactos:0,maxpaso:0,recargas:0}
 informe.espera.push(r)
 for(let i=0;i<60*48;i++){
  if(i===60*intervalo[0])d.m=pasoLab.at(pk)
  if(i===60*intervalo[1]){d.m=places.mula;r.retirada=[w.pos.lope,pasoLab.near(w.pos.lope).m]}
  const p=w.pos.lope
  if(i%179===33){
   d=structuredClone(d)
   w=new World(d)
   r.recargas++
  }
  w.step(dt)
  const q=w.pos.lope
  if(dist(q,d.m)<.8265||wall(q,.2565,true))r.contactos++
  r.maxpaso=Math.max(r.maxpaso,dist(p,q))
  if(d.s.recuerdos.domingo&&!r.hablado)r.hablado=i/60
  if(i===60*36)r.aLos36_s=pasoLab.near(q).m
 }
 r.retorno=dist(w.pos.lope,places.lope)
 r.transmisiones=d.s.historial.filter(h=>h.accion==='rumor').length
 if(r.retorno>.01||r.maxpaso>.052||r.contactos||r.transmisiones!==Number(intervalo[1]!==26)||intervalo[1]===39&&r.aLos36_s<pk+.80)informe.errores.push(r)
 assert(validar(d.s))
}
if(process.argv.includes('--guardar'))writeFileSync(new URL('Web/paso.json',import.meta.url),JSON.stringify(informe,null,2)+'\n')
console.log('Casos',informe.casos.length, 'omitidos',informe.casos.filter(r=>r.omitido).length,'errores',informe.errores.length)
console.table(informe.errores.map(r=>[r.tipo,r.pk,r.mula,r.contactos,r.maxpaso,r.detenido,r.alcanza,r.distancia]))
assert.equal(informe.errores.length,0)
