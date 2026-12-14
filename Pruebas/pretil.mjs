// Compatibilidad con las partidas de los planos 1–5 de Los Fueros y el Trigo.
import {spawn,comienzo,World,C} from '../PrototipoWeb/motor.js'
import {PLANO} from '../PrototipoWeb/continuidad.js'
import {enPretil,cruzaPretil} from '../PrototipoWeb/recuperarPretil.js'
import {wall,dist,move,height,invadido,onStairs,clear,parts,closest,nearObstacle,fixedObstacles} from '../PrototipoWeb/geo.js'
import perfil from '../Arte/Precision/Fueros/Perfil.json' with {type:'json'}
import lotes from '../PrototipoWeb/contornos.json' with {type:'json'}
import original from './Mision/Partidas/05_Camino_del_Trigo.json' with {type:'json'}
import assert from 'node:assert/strict'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const nombres=['PrototipoWeb/recuperarPretil.js','PrototipoWeb/continuidad.js','PrototipoWeb/contornos.json','Arte/Precision/Fueros/PieFueros.json','Arte/Precision/Fueros/Perfil.json','Pruebas/pretil.mjs']
const r={plano:PLANO,metodo:'150 cortes de planta. Dos lados del pretil. Se descartan posiciones anteriores que ya atravesaban la huella o el mobiliario. Con ramal se conserva S2 en la mula. Repetición sobre cada partida ajustada. Recorridos de salida independientes. No es un recuento de personas.',sha256:Object.fromEntries(nombres.map(k=>[k,createHash('sha256').update(readFileSync(new URL('../'+k,import.meta.url))).digest('hex')])),casos:{},muestras:[],errores:[]}
const rad={p:C.radioElvira,m:C.radioMula}
const borde=parts.flatMap(p=>p[1]).filter(v=>v.some(([x,y])=>x>=-30&&x<=30&&y>=-65&&y<=-30)).concat(lotes.filter(v=>v.id!=='Fueros'&&v.puntos.some(([x,y])=>x>=-30&&x<=30&&y>=-65&&y<=-30)).map(v=>v.puntos))
const previos=fixedObstacles(true,true)
function posible(p,k){
 if(wall(p,rad[k],false)||onStairs(p)||previos.some(o=>nearObstacle(p,o,rad[k])))return false
 for(const anillo of borde){
  let dentro=false
  for(let i=0,j=anillo.length-1;i<anillo.length;j=i++){
   const a=anillo[i],b=anillo[j]
   if(dist(p,closest(p,a,b))<rad[k])return false
   if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<a[0]+(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1]))dentro=!dentro
  }
  if(dentro)return false
 }
 return true
}
function salida(a,b,k){
 const radio=rad[k],otro=rad[k==='p'?'m':'p']
 for(let j=0;j<24;j++){
  const t=j*Math.PI/12,fin=[a[0]+.40*Math.cos(t),a[1]+.40*Math.sin(t)]
  const x=move(a,fin,radio,true,[[b,otro,1.76]],k==='m')
  if(dist(x,a)>.36&&!wall(x,radio-.0005,true))return true
 }
 return false
}
function comprobar(clave,d,i){
 const s=r.casos[clave]??={total:0,ajustes:0,recargas:0,salidas:0,ramales:0,maximo_m:0,vertical_max_m:0}
 s.total++
 try{
  const esperado=!!(d.lab&&(enPretil(d.p,rad.p-.0005)||enPretil(d.m,rad.m-.0005)||(d.s.ramal&&cruzaPretil(d.p,d.m))))
  const w=new World(structuredClone(d)),v=w.data
  assert.equal(w.ajustePlano,esperado)
  assert.equal(v.plano,PLANO)
  assert.deepStrictEqual(v.s,d.s)
  assert.deepStrictEqual(v.hilo,d.hilo)
  if(v.hilo)assert.deepStrictEqual(v.trail,d.trail)
  const copia=new World(structuredClone(v))
  assert(!copia.ajustePlano)
  assert.deepStrictEqual(copia.data,v)
  s.recargas++
  if(w.ajustePlano){
   s.ajustes++
   if(v.s.ramal){
    assert(v.s.sacos.S2==='mula')
    assert(dist(v.p,v.m)<=3.1&&clear(v.m,v.p,.1,true)&&!cruzaPretil(v.m,v.p))
    s.ramales++
   }
  }
  let n=0
  for(const k of ['p','m']){
   const a=d[k],b=v[k],l=dist(a,b)
   if(!l)continue
   n++
   assert(esperado,'se movió sin necesidad')
   assert(clear(a,b,.045,false),'cruza plano catastral')
   assert(!wall(b,rad[k]-.0005,true)&&!invadido(b,rad[k]-.0005),'destino ocupado')
   assert(salida(b,k==='p'?v.m:v.p,k),'sin salida')
   s.salidas++
   s.maximo_m=Math.max(s.maximo_m,l)
   s.vertical_max_m=Math.max(s.vertical_max_m,Math.abs(height(b)-height(a)))
  }
  if(esperado&&(i%15===0||i===149)&&r.muestras.length<450)r.muestras.push({clave,i,p:d.p,m:d.m,P:v.p,M:v.m,n})
 }catch(e){r.errores.push({clave,i,p:d.p,m:d.m,mensaje:e.message.slice(0,195),pila:e.stack.split('\n')[1]})}
}
function lateral(i,t){
 const a=perfil.calle[i],b=perfil.exterior[i]
 const u=t/dist(a,b),p=perfil.eje[i]
 return [p[0]+u*(a[0]-b[0]),p[1]+u*(a[1]-b[1])]
}
const libre=comienzo()
libre.lab=true
const prueba=new World(libre)
for(let j=0;j<257;j++)prueba.step(1/60)
for(let i=0;i<perfil.eje.length;i++){
 for(const k of ['p','m'])for(const t of [-1.13,-.81,-.52,-.28,0,.28,.52,.81,1.13]){
  const p=lateral(i,t)
  if(!posible(p,k))continue
  const d=spawn()
  d.plano=5;d.lab=true;d.entry=-1;d[k]=p
  comprobar(k,d,i)
  if(k==='p'&&t===0){
   comprobar('catastro',{...d,lab:false},i)
   comprobar('llegada',{...prueba.data,p,plano:5},i)
  }
 }
 for(const [a,b] of [[0,1.96],[1.95,0],[-1.14,.96],[1.17,-1.14],[-.4,1.45],[.42,-1.29]]){
  const p=lateral(i,a),m=lateral(i,b)
  if(!posible(p,'p')||!posible(m,'m')||!clear(p,m,.045,false))continue
  comprobar('ramal',{...original,plano:1+i%5,lab:true,p,m},i)
 }
}
console.log(r.casos,r.errores.length,r.errores.slice(0,3))
if(process.argv.includes('--guardar'))writeFileSync(new URL('Web/Pretil_Fueros.json',import.meta.url),JSON.stringify(r,null,2)+'\n')
assert(!r.errores.length)
assert(r.casos.p.ajustes>600&&r.casos.ramal.ramales>450&&r.casos.llegada.ajustes>130)

