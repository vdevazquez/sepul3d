// Serie de contraste sobre el prototipo. El juego libre y el arranque técnico
// de las pruebas mantienen dos historiales de llegada distintos.
import { strict as assert } from 'node:assert'
import { readFileSync,writeFileSync } from 'node:fs'
import { World,comienzo,spawn,restore } from '../../PrototipoWeb/motor.js'
import { calle,pista,previo } from '../../PrototipoWeb/llegada.js'
import { trigo,roads,dist } from '../../PrototipoWeb/geo.js'

const leyenda=roads.find(t=>t[5]==='35913295')[2].slice(-3)
assert.deepEqual(leyenda,calle.points.slice(0,3))
assert.deepEqual(trigo,calle.points.slice(2))
assert.equal(spawn().hilo,undefined)
const tabla=[]
const fila=(...args)=>tabla.push(args.flat().map(q=>+q.toFixed(10)).join(' '))
fila(calle.points.length,previo)
for (const pt of calle.points)fila(pt)
const casos=[[30,0],[60,0],[120,0],[60,1],[60,2]]
fila(casos.length)
for(const [hz,modo] of casos){
  const d=comienzo()
  d.lab=true
  if(modo===1)d.p=[14.1,-43.95]
  const w=new World(d)
  const comienzoCaso=tabla.length
  let j=0
  for(let i=0;i<=48*hz;i++){
    const k=d.hilo,stop=modo===2&&i===Math.round(hz*3.95)
    const caida=!!k.vuelo,n=d.trail.length,anterior=d.entry-k.resta,espera=d.entry>=20.5
    if(stop)d.entry=-1
    if(i>0)w.step(1/hz)
    const fin=modo===2?i===5*hz:d.entry<0
    const f=k.vuelo
    if(i%hz && n===d.trail.length && caida===!!f && !stop && !fin && 
        !(anterior<0 && k.resta===0) && espera===(d.entry>=20.5))continue
    assert.equal(w.indicio,pista(d).j)
    assert.deepEqual(restore(structuredClone(d)).trail,d.trail)
    fila(i,+stop,d.p,d.m,d.ma,d.entry,d.sideStep??0,k.resta,k.distancia,d.trail.length,w.indicio,
         d.trail.at(-1)??[0,0],f?.origen??[0,0],f?.fin??[0,0],f?.z??0,f?d.t-f.t:0,f?.duracion??0)
    j++
    if(fin)break
  }
  tabla.splice(comienzoCaso,0,[hz,modo,j].join(' '))
  if(modo===0)assert.equal(d.trail.length,34)
  if(modo!==2)assert.ok(dist(d.m,[31,-36.8])<.001)
  console.log('Llegada',hz+' Hz, caso',modo,'·',j,'controles y',d.trail.length,'depósitos.')
}
// Una reanudación en movimiento debe conservar la velocidad, mientras
// que una reanudación detenida debe eliminar el impulso del paso anterior.
const impulsos=[]
for(const hz of [30,60,120])for(const run of [false,true]){
  for(const x of [-.68,.32]){
    const d=comienzo()
    d.lab=true
    const w=new World(d)
    const entrada={y:.82,x,run}
    for(let k=0;k<hz;k++){
      w.step(1/hz,entrada)
      if(!d.impulso || k%3!==0)continue
      const copia=new World(restore(JSON.parse(JSON.stringify(d))))
      assert.deepEqual(copia.vel,d.impulso)
      const [e,n]=d.impulso
      assert.ok(Math.hypot(e,n)>0)
      impulsos.push([hz,+run,e,n].join(' '))
      copia.stop()
      assert.deepEqual(copia.vel,[0,0])
      assert.equal(copia.data.impulso,undefined)
    }
  }
}
assert.ok(impulsos.length>150)
const oraculo=impulsos.join('\n')+'\n'
const velocidad=new URL('./impulso.txt',import.meta.url)
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(velocidad,'utf8'),oraculo)
else writeFileSync(velocidad,oraculo)
const archivo=new URL('./entrada.txt',import.meta.url)
const salida=tabla.join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(archivo,'utf8'),salida)
else writeFileSync(archivo,salida)
