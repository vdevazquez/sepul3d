// Con y sin la mula junto a Elvira. Los ejemplos provienen del juego.
import {World} from '../PrototipoWeb/motor.js'
import {wall,dist,clear,onStairs} from '../PrototipoWeb/geo.js'
import {cuello,hueco} from '../PrototipoWeb/contactoMula.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const leer=s=>readFileSync(new URL(s,import.meta.url))
const nombres=['04_Uno_entregado','05_Camino_del_Trigo','06_Ultima_entrega']
const ejemplos=nombres.map(n=>JSON.parse(leer('Mision/Partidas/'+n+'.json')))
const estado=o=>[o.p,o.m,o.a,o.ma,o.yaw,o.s.sacos,o.s.pacto,o.s.resolucion,o.s.deuda,o.s.hora]
const pruebas=[]
for(const [i,ej] of ejemplos.entries()){
 for(const distancia of ['cerca','lejos','socorro'])for(let k=0;k<16;k++){
  const d=structuredClone(ej)
  d.yaw=k*Math.PI/8
  if(distancia==='lejos'){
   d.s.ramal=false
   if(i===0){d.m=ejemplos[1].m.slice();d.ma=ejemplos[1].ma}
   else {d.p=ejemplos[i===1?0:1].p.slice()}
   assert(dist(d.m,d.p)>4)
  }
  const w=new World(d)
  const origen=structuredClone(d)
  const a=distancia==='socorro'?'recuperar':'pedirAyuda'
  const r=w.act('descanso',a)
  assert(r.ok,r.texto)
  const sin=distancia==='cerca',cargada=i!==0
  assert.equal(!!r.recuperar,!sin&&!cargada)
  assert.equal(!!r.volverMula,!sin&&cargada)
  assert.equal(d.s.auxilio,distancia!=='socorro')
  assert.equal(d.s.ramal,true)
  if(sin)assert.deepEqual(estado(d),estado(origen))
  else assert.deepEqual(d[cargada?'m':'p'],origen[cargada?'m':'p'])
  assert.deepEqual(d.s.sacos,origen.s.sacos)
  assert.deepEqual(d.s.deuda,origen.s.deuda)
  const separacion=dist(d.p,d.m),margen=hueco(d.p,cuello(d.m,d.ma))
  assert(margen>-.0005&&separacion<=3.15&&clear(d.p,d.m,.06,d.lab))
  assert(!wall(d.p,.274,d.lab)&&!wall(d.m,.569,d.lab)&&!onStairs(d.m))
  const guardado=JSON.parse(JSON.stringify(d))
  const otra=new World(guardado)
  assert.deepEqual(estado(otra.data),estado(d))
  if(a==='pedirAyuda'){
   assert(!otra.act('descanso','pedirAyuda').ok)
   assert.deepEqual(estado(otra.data),estado(d))
  }
  pruebas.push({muestra:nombres[i],distancia,k,accion:a,margen,Elvira:dist(origen.p,d.p),mula:dist(origen.m,d.m)})
 }
}
const salida={descripcion:'Pedir ayuda con y sin el ramal, junto al animal y en otra calle. Socorro explícito adicional. Todos los casos comprueban carga, deudas y reapertura.',sha256:Object.fromEntries(['motor.js','geo.js','mision.js','contactoMula.js'].map(n=>[n,createHash('sha256').update(leer('../PrototipoWeb/'+n)).digest('hex')])),pruebas:pruebas.length,ramal_sin_traslado:pruebas.filter(p=>p.distancia==='cerca'&&p.Elvira===0&&p.mula===0).length,holgura_minima:Math.min(...pruebas.map(p=>p.margen))}
console.log(salida)
if(process.argv.includes('--guardar'))writeFileSync(new URL('Web/auxilio.json',import.meta.url),JSON.stringify({...salida,casos:pruebas},null,2)+'\n')

