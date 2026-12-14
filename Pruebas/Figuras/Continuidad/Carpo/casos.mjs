/** Recoge una sola vez los movimientos del controlador para contrastar las cuatro extremidades. */
import {createHash} from 'node:crypto'
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {World,main,L,estado,bearing,C,spawn,comienzo} from '../../Apoyo/Ramal/banco.mjs'
const dt=1/60
const sello=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const archivo=s=>new URL(s,import.meta.url)
const partida=process.env.PARTIDA||archivo('../Carga/05.json')
export function casos(nombres){
 const motor=sello(process.env.MOTOR||archivo('../AN2/motor.js.txt')),sha=sello(partida)
 const cachename=process.env.CACHE
 if(cachename && fs.existsSync(cachename)){
  const cache=JSON.parse(fs.readFileSync(cachename))
  assert.equal(cache.motor,motor);assert.equal(cache.sha,sha)
  assert(nombres.every(k=>cache.casos[k]))
  return cache.casos
 }
 const datos={motor,sha,casos:{}}
 for(const caso of nombres){
  const entrada=caso.startsWith('ida'),vuelta=caso.startsWith('azogue')
  const a=entrada||vuelta,inicio=caso.startsWith('trigo'),fuera=caso.startsWith('fueros')
  const rapida=caso==='rapida',larga=caso.includes('Largo'),retoma=caso.includes('Retoma')
  const inicial=inicio?spawn():fuera?comienzo():structuredClone(estado)
  inicial.lab=true
  if(a){
   const m=entrada?154:181.5,sg=entrada?1:-1
   Object.assign(inicial,{entry:-1,t:0});inicial.s.ramal=true
   delete inicial.paseo;delete inicial.rondaLope
   inicial.p=L.at(m);inicial.a=inicial.yaw=bearing(inicial.p,L.at(m+2*sg))
   inicial.m=L.at(m-sg*1.8);inicial.ma=inicial.yaw
  }
  if(caso==='doble'||caso.endsWith('Doble'))inicial.s.sacos.S1='mula'
  const w=new World(inicial),d=w.data
  if(inicio){d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28}
  assert(w.configure(false,true))
  w.updateNPCs()
  if(inicio)w.startWalk(main)
  else if(a)w.startWalk(L,entrada?1:-1,1.65,entrada?182:154)
  else if(caso==='marcha'||caso==='doble'||rapida)w.startWalk(main,-1,C.andar,21)
  const secuencia=datos.casos[caso]=[]
  const limite=inicio?(larga||retoma?3150:600):fuera?(larga?3270:1392):a?1320:caso==='marcha'||caso==='doble'||rapida?546:267
  const artificial=['positivo','negativo','cambios'].includes(caso)
  for(let i=0;i<limite;i++){
   const accion=inicio&&i===55?'tomar':caso==='reposo'&&i===90||['marcha','doble'].includes(caso)&&i===195?'soltar':['marcha','doble'].includes(caso)&&i===225?'tomar':''
   const soltar=a?720:2820
   const breve=rapida&&[180,186,192,199,205,234].includes(i)?([180,192,205].includes(i)?'soltar':'tomar'):''
   const mando=accion||breve||(retoma||larga&&inicio?(i===soltar?'soltar':retoma&&i===soltar+30?'tomar':''):'')
   if(mando)assert(w.act('mula',mando).ok,caso+' en '+i+' al '+mando)
   if(artificial){d.t+=dt;w.ms=0;if(i>8&&i<210)d.ma+=dt*2.9*(caso==='negativo'?-1:caso==='cambios'&&i%74>36?-1:1)}
   else w.step(dt,inicio&&i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{})
   secuencia.push([d.t,d.m[0],d.m[1],d.ma,w.ms,w.state.carga,d.s.ramal,d.s.sacos.S1,d.s.sacos.S2])
   if(a&&!w.follow&&i>20)break
  }
 }
 if(cachename)fs.writeFileSync(cachename,JSON.stringify(datos))
 return datos.casos
}
if(process.argv[1]===archivo('casos.mjs').pathname){
 const r=casos((process.env.CASOS||'marcha,doble,reposo,trigo,fueros,azogue,ida,positivo,negativo,cambios').split(','))
 console.log(Object.entries(r).map(([k,v])=>k+' '+v.length))
}
