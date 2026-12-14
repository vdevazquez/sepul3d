// Partidas de otras revisiones que podrían quedar dentro de la tapia de El Salvador.
// Se muestrea incluso la mula, aunque la misión no pide conducirla hasta allí.
import {spawn,World,C}from'../PrototipoWeb/motor.js'
import {wall,closest,parts,dist,onStairs,height,enCierre,tapia,move,clear,invadido,hill}from'../PrototipoWeb/geo.js'
import antiguo from '../PrototipoWeb/contornos.json'with{type:'json'}
import {PLANO}from'../PrototipoWeb/continuidad.js'
import {readFileSync,writeFileSync}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const archivos=['geo.js','rescate.js','continuidad.js','contornos.json','../Arte/Subida/Frentes/Bordes/Recinto.json']
const informe={plano:PLANO,firmas:Object.fromEntries(archivos.map(k=>[k,createHash('sha256').update(readFileSync(new URL('../PrototipoWeb/'+k,import.meta.url))).digest('hex')])),
 metodo:'Preparar puntos compatibles con la revisión anterior y el ascenso. Una rejilla de 25 cm y partidas con y sin los dos sacos. La mula se ensaya aparte en posiciones sintéticas, nunca sobre las escaleras. Para la salida se exige poder mover 35 cm al cargar la partida. Se conserva el relato y se prueba una segunda carga.',serie:{},errores:[]}
const reservas=new Set()
const candidato=(p,r)=>!wall(p,r,false)&&!onInterior(p,r)
const pol=parts.filter((a,i)=>[506,507].includes(i)).map(v=>v[1][0]).concat(antiguo.filter(z=>z.id!=='Cierre'&&z.puntos.some(q=>q[0]>-45&&q[0]<-12&&q[1]>14&&q[1]<35)).map(v=>v.puntos))
function onInterior([x,y],r){
 for(const a of pol){
  let interior=false
  for(let i=0,k=a.length-1;i<a.length;k=i++){
   const [u,v]=a[k],[m,n]=a[i]
   if((v>y)!==(n>y)&&x<u+(y-v)*(m-u)/(n-v))interior=!interior
   if(dist(closest([x,y],a[i],a[k]),[x,y])<r)return true
  }
  if(interior)return true
 }
 return false
}
const paso=(p,r,k,o,otro)=>{
 for(let i=0;i<16;i++){
  const u=Math.cos(i*Math.PI/8),v=Math.sin(i*Math.PI/8)
  const q=move(p,[p[0]+u*.39,p[1]+v*.39],r,true,[[o,otro,1.8]],k==='m')
  if(dist(p,q)>.35&&!enCierre(q,r-.0005))return true
 }
 return false
}
const constantes={p:C.radioElvira,m:C.radioMula},lab=true
const original=JSON.parse(readFileSync(new URL('Mision/Partidas/05_Camino_del_Trigo.json',import.meta.url)))
const muestras={p:[],m:[],ramal:[],pendiente:[]}
function caso(v,clave){
 const r=informe.serie[clave]??={intentos:0,cambios:0,correctos:0,traslacion_max_m:0,desnivel_max_m:0,idempotentes:0,salidas:0,ramal_libre:0}
 r.intentos++
 try{
  const w=new World(structuredClone(v)),ahora=w.data
  assert.deepEqual(ahora.s,v.s)
  assert.equal(ahora.plano,PLANO)
  const esperado=v.lab&&(enCierre(v.p,C.radioElvira-.0005)||enCierre(v.m,C.radioMula-.0005))
  assert.equal(w.ajustePlano,esperado)
  assert(!new World(structuredClone(ahora)).ajustePlano)
  r.idempotentes++
  if(w.ajustePlano){
   r.cambios++
   for(const k of ['m','p']){
    const q=ahora[k],rad=constantes[k],otra=k==='p'?'m':'p'
    const l=dist(v[k],q)
    if(!l)continue
    assert(!wall(q,rad-.0005,true)&&!invadido(q,rad-.0005),'fin solapado')
    assert(clear(v[k],q,.045,false),'cruza edificio')
    if(k==='m'||v.s.ramal)assert(!onStairs(q),'escalón')
    assert(paso(q,rad,k,ahora[otra],constantes[otra]),'salida')
    r.salidas++
    r.traslacion_max_m=Math.max(r.traslacion_max_m,l)
    r.desnivel_max_m=Math.max(r.desnivel_max_m,Math.abs(height(q)-height(v[k])))
    if(muestras[clave]&&r.intentos%9===1)muestras[clave].push({quien:k,desde:v[k],hasta:q})
   }
   if(!v.s.ramal){
    if(clave==='p')assert.deepEqual(ahora.m,v.m)
    if(clave==='m')assert.deepEqual(ahora.p,v.p)
   }else{
    assert(dist(ahora.m,ahora.p)>=C.radioElvira+C.radioMula&&dist(ahora.m,ahora.p)<=3.15&&clear(ahora.m,ahora.p,.08,true))
    r.ramal_libre++
   }
  }else{
   assert.deepEqual(ahora.m,v.m);assert.deepEqual(ahora.p,v.p)
  }
  r.correctos++
 }catch(e){informe.errores.push({clave,p:v.p,m:v.m,error:e.message.slice(0,120),linea:e.stack.split('\n')[1]})}
}
for(const k of ['p','m']){
 let r=constantes[k]
 for(let x=-38.375;x<-15;x+=.25)for(let y=20.125;y<28.5;y+=.25){
  const pt=[x,y]
  if(!candidato(pt,r)||k==='m'&&onStairs(pt))continue
  if(!enCierre(pt,r-.0005))continue
  const v=spawn()
  v.plano=4;v.lab=true;v.entry=-1;v[k]=pt
  caso(v,k)
  if(k==='p'){
   caso({...v,lab:false},'referencia')
   if(reservas.size%3===0)for(const d of [[1.7,0],[-1.45,.65],[.2,1.9],[1.35,-1.05]]){
    const q=[x+d[0],y+d[1]]
    if(!candidato(q,C.radioMula)||onStairs(pt)||onStairs(q)||!clear(q,pt,.08,false))continue
    caso({...structuredClone(original),lab:true,plano:4,p:pt,m:q},'ramal')
   }
   reservas.add(x+'_'+y)
  }
 }
}
for(let s=0;s<hill.length;s+=.20){
 const a=spawn();a.lab=true;a.p=hill.at(s);a.plano=4
 if(!wall(a.p,C.radioElvira,true)&&!invadido(a.p,C.radioElvira))caso(a,'pendiente')
}
console.log(informe.serie,informe.errores.length,informe.errores.slice(0,3))
if(informe.errores.length)process.exitCode=1
if(process.argv.includes('--guardar')){
 assert.equal(informe.errores.length,0)
 informe.muestras=muestras
 writeFileSync(new URL('Web/recinto.json',import.meta.url),JSON.stringify(informe,null,2)+'\n')
}
