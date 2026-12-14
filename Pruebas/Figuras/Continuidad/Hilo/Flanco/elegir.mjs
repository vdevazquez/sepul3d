/** Busca, en las calles reales, posiciones legales de partida junto al muro.
 * Los puntos de partida de prueba se construyen en la copia de 05 de la misión. */
import {estado,World,C,bearing,offset,L,wall,dist,roads,path,move,onStairs,height,clear,nearObstacle,sueloVisual}from '../../../Apoyo/Ramal/banco.mjs'
import {cuello,hueco}from '../../../../../PrototipoWeb/contactoMula.js'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const d=structuredClone(estado),w=new World(d)
w.configure(false,true);w.updateNPCs()
const libre=(p,r)=>!onStairs(p)&&!wall(p,r,true)&&!w.solid.some(o=>nearObstacle(p,o,r))
const r={radio:C.radioMula,elvira:C.radioElvira,propuestas:0,claras:0,lugares:[]}
function salida(p,ma,r){
 return [0,.35,.75,1.25,1.6].every(t=>libre(offset(p,ma,t),r))
}
const muestras=[]
function preparar(e,pk,nombre,id,azogue){
 const c=e.at(pk),q=wall(c,3.4,true)
 if(!q||q.d<.67||onStairs(c))return
 const normal=bearing(q.c,c)
 for(const lado of [1,-1]){
  const ma=normal+lado*Math.PI/2
  const m=offset(q.c,normal,.603),p=offset(m,ma,1.996)
  const borde=wall(m,.95,true)
  if(!borde||borde.id!==q.id||borde.d<C.radioMula+.018)continue
  r.propuestas++
  const h=t=>sueloVisual(offset(m,ma,t)),paso=t=>height(offset(m,ma,t))
  const grade=(h(.35)-h(-.35))/.70,via=(h(1.1)-h(-.55))/1.65
  if(!azogue&&(Math.abs(grade)<.10||grade*via<.005||Math.abs(grade)>.32||Math.abs(grade-via)>.14))continue
  if(Math.max(Math.abs(grade),Math.abs(via))>.33)continue
  if(!libre(p,C.radioElvira+.013)||!salida(m,ma,C.radioMula)||!libre(offset(m,ma,-.61),C.radioMula))continue
  if(dist(m,move(c,m,C.radioMula,true,w.solid,true))>.014)continue
  if(!clear(p,m,.12,true)||wall(offset(p,normal,.87),C.radioElvira,true))continue
  const cap=cuello(m,ma)
  if(hueco(p,cap)<.08||!clear(cap[0],cap[3].extremo,cap[1],true))continue
  const distNormal=[.15,.35,.55,.75,1.15].every(t=>libre(offset(m,normal,t),C.radioElvira))
  if(!distNormal)continue
  const diferencia=(paso(.35)-paso(-.35))/.7-grade
  const transversal=sueloVisual(offset(m,normal,.29))-sueloVisual(offset(m,normal,-.29))
  if(Math.abs(transversal)>.152)continue
  r.claras++
  muestras.push({id,nombre,pk,azogue,m,ma,p,lado,normal,grade,via,diferencia,transversal,obstaculo:borde.id,distancia:borde.d})
 }
}
for(const [name,tipo,puntos,puente,tunel,id]of roads){
 if(!name||tipo==='steps'||puente||tunel||puntos.length<2||!puntos.some(a=>Math.hypot(...a)<110))continue
 const e=path(puntos)
 for(let pk=1.2;pk<=e.length-1.2;pk+=.55)if(Math.hypot(...e.at(pk))<109)preparar(e,pk,name,id,false)
}
for(let pk=153;pk<=184;pk+=.23)preparar(L,pk,'Puerta del Azogue','pasoLab',true)
for(const sg of [-1,1])for(const lado of [-1,1])for(const azogue of [true,false]){
 const select=muestras.filter(x=>x.grade*sg>0&&x.lado===lado&&x.azogue===azogue)
 select.sort((a,b)=>Math.abs(b.via)-Math.abs(a.via))
 const elegidas=[]
 for(const x of select){
  if(elegidas.some(o=>o.id===x.id||dist(o.m,x.m)<5))continue
  r.lugares.push(x);elegidas.push(x)
  if(elegidas.length>=(azogue?1:3))break
 }
}
console.log({propuestas:r.propuestas,claras:r.claras})
console.table(r.lugares.map(q=>[q.nombre,q.obstaculo,q.lado,+q.pk.toFixed(2),+q.grade.toFixed(3),+q.via.toFixed(3)]))
fs.writeFileSync(new URL('Lugares.json',import.meta.url),JSON.stringify(r,null,2)+'\n')
