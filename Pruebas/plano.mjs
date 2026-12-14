import {World,spawn,C} from '../PrototipoWeb/motor.js'
import {main,wall,ejePaso,santos,dist,path,invadido} from '../PrototipoWeb/geo.js'
import {rozandoJamba,PLANO} from '../PrototipoWeb/continuidad.js'
import {readFileSync,writeFileSync,readdirSync} from 'node:fs'
import assert from 'node:assert/strict'
const informe={plano:PLANO,metodo:'Partidas v2, Elvira o mula en 1001 posiciones del tramo de Santos. Solo se corrigen las que solapan la nueva jamba. Sin ajustar protagonistas en la ruta asistida actual.'}
const anterior=path(santos.slice(1,4))
for(let [n,eje] of [['referencia',anterior],['asistida',ejePaso]]){
 const row=informe[n]={}
 for(const [k,r] of [['p',C.radioElvira],['m',C.radioMula]]){
  const stat=row[k]={n:0,corregidas:0,maximo_m:0,libres:0}
  for(let i=0;i<=1000;i++){
   const inicio=eje.at(eje.length*i/1000)
   const viejo=spawn();viejo.lab=true;delete viejo.plano;viejo[k]=inicio
   const w=new World(structuredClone(viejo)),ahora=w.data,q=ahora[k]
   stat.n++
   if(w.ajustePlano){
    stat.corregidas++
    assert(rozandoJamba(inicio,r-.0005),'Corrección ajena a la jamba')
    stat.maximo_m=Math.max(dist(inicio,q),stat.maximo_m)
   }else assert.deepEqual(q,inicio)
   assert(!wall(q,r-.0005,true)&&!invadido(q,r-.0005)&&!rozandoJamba(q,r-.0005))
   stat.libres++
   assert.deepEqual(ahora.s,viejo.s)
   const dos=new World(structuredClone(ahora))
   assert.deepEqual(ahora,dos.data);assert(!dos.ajustePlano)
  }
  if(n==='asistida')assert.equal(stat.corregidas,0)
 }
}
const dir=new URL('Mision/Partidas/',import.meta.url);informe.ejemplos=[]
for(let f of readdirSync(dir).filter(p=>p.endsWith('.json'))){
 const v=JSON.parse(readFileSync(new URL(f,dir)))
 if(!v.s)continue
 delete v.plano
 const a=new World(structuredClone(v))
 assert(!a.ajustePlano)
 assert.deepEqual(a.data,{...v,plano:PLANO})
 informe.ejemplos.push(f)
}
const movilidad=JSON.parse(readFileSync(new URL('../PrototipoWeb/contornos.json',import.meta.url)))
informe.anteriores=[]
const jardin=JSON.parse(readFileSync(new URL('../Arte/Referencias/mobiliario_museo.json',import.meta.url)))[1]
const estudios=[...movilidad.filter(q=>q.id==='Moviles'),{id:'Museo',elemento:'Maceta al recibir los tres retornos de 2025',puntos:jardin}]
for(const item of estudios){
 const inicio=[0,1].map(i=>item.puntos.reduce((s,p)=>s+p[i],0)/item.puntos.length)
 const stat={nombre:item.elemento,inicio,agentes:[]}
 for(const [k,r] of [['p',C.radioElvira],['m',C.radioMula]]){
  const guardada=spawn()
  guardada.lab=true;guardada.plano=item.id==='Museo'?3:2;guardada[k]=inicio
  const w=new World(structuredClone(guardada)),ahora=w.data,q=ahora[k]
  assert(w.ajustePlano)
  assert.deepEqual(ahora.s,guardada.s)
  assert(!wall(q,r-.0005,true)&&!invadido(q,r-.0005))
  assert(!new World(structuredClone(ahora)).ajustePlano)
  stat.agentes.push({k,q,distancia_m:dist(inicio,q)})
 }
 informe.anteriores.push(stat)
}
assert(informe.anteriores.length>=10)
console.log(informe.anteriores.map(item=>item.agentes.map(z=>z.distancia_m.toFixed(2))))
console.log(informe.referencia,informe.asistida,informe.ejemplos.length)
if(!process.argv.includes('--sin-escribir'))writeFileSync(new URL('Web/compatibilidad.json',import.meta.url),JSON.stringify(informe,null,2)+'\n')
