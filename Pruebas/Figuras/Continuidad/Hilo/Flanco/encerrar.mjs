/** Entradas de teclado de lado y de frente en calles con desnivel. */
import {World,estado,C,wall,dist,offset,onStairs,bearing,nearObstacle}from '../../../Apoyo/Ramal/banco.mjs'
import * as contacto from '../../../../../PrototipoWeb/contactoMula.js'
const {cuello}=contacto,hueco=contacto.despeje??contacto.hueco
import fs from 'node:fs'
import assert from 'node:assert/strict'
const archivo=s=>new URL(s,import.meta.url)
export const lugares=JSON.parse(fs.readFileSync(archivo('Lugares.json'))).lugares
export const planes={
 flanco:{tramos:[[0,44,-1,1],[44,68,0,1],[68,115,1,0],[115,179,0,1],[179,224,-1,0],[224,257,-1,1],[278,311,1,0],[311,385,0,-1]],fin:408,acciones:[]},
 vuelta:{tramos:[[0,50,1,1],[50,122,0,1],[122,170,-1,0],[170,227,0,1],[237,283,-1,-1],[283,327,0,-1],[327,367,1,0]],fin:393,acciones:[[166,'soltar'],[220,'tomar']]}
}
export const paso=1/60
export function empezar(k){
 const lugar=lugares[k],datos=structuredClone(estado)
 const {p,m,ma}=lugar
 Object.assign(datos,{lab:true,t:0,p:p.slice(),m:m.slice(),ma,entry:-1,a:bearing(p,m),yaw:bearing(p,m)})
 delete datos.paseo;delete datos.rondaLope
 datos.s.ramal=true
 const w=new World(datos)
 assert(w.configure(false,true))
 w.updateNPCs()
 assert(dist(p,w.data.p)<1e-6&&dist(m,w.data.m)<1e-6)
 return w
}
export function avanzar(w,k,nombre,i,acciones){
 const plan=planes[nombre],d=w.data
 const tec=plan.acciones.find(([t])=>t===i)
 if(tec){const a=w.act('mula',tec[1]);acciones.push([i,tec[1],a.ok,a.texto,dist(d.p,d.m)])}
 const [, ,x=0,y=0]=plan.tramos.find(([a,b])=>i>=a&&i<b)||[]
 w.step(paso,{x:x*lugares[k].lado,y})
 return x||y
}
export function marca(i,w){
 const d=w.data
 return {i,p:d.p.slice(),m:d.m.slice(),ma:d.ma,t:d.t,v:w.speed,ms:w.ms,ramal:d.s.ramal}
}
const unPaso=(w,k,nombre)=>{
 const d=w.data,p=planes[nombre]
 const r={k,nombre,lugar:lugares[k].nombre,acciones:[],tics:p.fin,topes:{},parada:0,retenida:0,pasos:0,aprieta:0,traza:[]}
 let retenido=0
 for(let i=0;i<p.fin;i++){
  const a=d.p.slice(),m=d.m.slice(),ma=d.ma
  const pulsada=avanzar(w,k,nombre,i,r.acciones)
  w.camera(paso,false,false)
  const min=(id,valor,testigo,signo=1)=>{
   if(!r.topes[id]||signo*valor<signo*r.topes[id].valor)r.topes[id]={valor,testigo,...marca(i+1,w)}
  }
  if(pulsada&&w.speed<.005){r.parada++;retenido++}else retenido=0
  r.retenida=Math.max(r.retenida,retenido)
  r.pasos+=dist(a,d.p)
  min('saltoP',dist(a,d.p),null,-1);min('saltoM',dist(m,d.m),null,-1)
  min('giro',Math.abs(Math.atan2(Math.sin(ma-d.ma),Math.cos(ma-d.ma))),null,-1)
  const c=cuello(d.m,d.ma)
  let peor=5,id
  for(let j=0;j<=12;j++){
   const t=j/12,x=[c[0][0]*(1-t)+c[3].extremo[0]*t,c[0][1]*(1-t)+c[3].extremo[1]*t]
   const b=wall(x,1.75,true)
   if(b&&b.d<peor){peor=b.d;id=b.id}
  }
  min('testeraMuro',peor-c[1],id)
  if(peor<c[1])r.aprieta++
  min('testeraPersona',hueco(d.p,c))
  const hit=wall(d.m,1.75,true)
  min('discoMuro',(hit?.d??1.75)-C.radioMula,hit?.id)
  const otro=wall(d.p,1.75,true)
  min('personaMuro',(otro?.d??1.75)-C.radioElvira,otro?.id)
  min('discoPersona',dist(d.p,d.m)-C.radioMula-C.radioElvira)
  if(i%12===11)r.traza.push(marca(i+1,w))
 }
 return r
}
if(import.meta.main){
 const resultado={planes,casos:[]}
 for(const [k,lugar]of lugares.entries())for(const nombre of Object.keys(planes)){
  const r=unPaso(empezar(k),k,nombre);resultado.casos.push(r)
  if(r.aprieta||r.acciones.some(x=>!x[2]))console.log(k,nombre,r.aprieta,r.topes.testeraMuro.valor.toFixed(4),r.acciones.map(x=>x[2]),r.retenida)
 }
 for(const id in resultado.casos[0].topes){
  const signo=['saltoP','saltoM','giro'].includes(id)?-1:1
  const q=resultado.casos.slice().sort((a,b)=>signo*(a.topes[id].valor-b.topes[id].valor))[0]
  console.log(id,q.k,q.nombre,q.topes[id].valor,q.topes[id].i)
 }
 fs.writeFileSync(archivo(process.env.SALIDA||'Presion.json'),JSON.stringify(resultado,(k,v)=>typeof v==='number'?+v.toFixed(8):v,2)+'\n')
}
