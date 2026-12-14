/** Dos de las dieciséis posiciones de presión se encuentran sobre la huella
 * del pretil añadido en H06. Se comprueba la corrección de plano del guardado
 * contra un resultado conocido antes de mover ningún personaje. */
import {registerHooks}from'node:module'
import {readFileSync}from'node:fs'
import assert from'node:assert/strict'
import '../Hilo/Flanco/bifurcar.mjs'
const destino=s=>new URL(s,import.meta.url)
const archivo=destino('../Hilo/Flanco/encerrar.mjs'),banco=destino('../../Fernan/Migracion.json')
// El pretil no cambia con el plano 10. Se comprueba cada posición además
// de la versión para descubrir si un murete nuevo obliga a recolocarla.
const version=readFileSync(destino('../../../../PrototipoWeb/continuidad.js'),'utf8').match(/export const PLANO=(\d+)/)
const plano=Number(version?.[1])
assert([9,10].includes(plano))
const pares=JSON.parse(readFileSync(banco)).trazas.filter(z=>z.grupo==='inicial')
assert.deepEqual(pares.map(q=>q.k),[1,15])
const tras=Object.fromEntries(pares.map(({k,tras})=>[k,{p:tras.p,m:tras.m,ma:tras.ma}]))
const original='assert(dist(p,w.data.p)<1e-6&&dist(m,w.data.m)<1e-6)'
const nuevo=`const esperado=(${JSON.stringify(tras)})[k]||{p,m,ma}
 assert.equal(w.data.plano,${plano})
 assert(dist(esperado.p,w.data.p)<1e-6&&dist(esperado.m,w.data.m)<1e-6)
 assert(Math.abs(esperado.ma-w.data.ma)<1e-6)`
const fuente=readFileSync(archivo,'utf8')
assert.equal(fuente.split(original).length,2)
registerHooks({load(url,ctx,next){
 if(url===archivo.href)return{format:'module',shortCircuit:true,source:fuente.replace(original,nuevo)}
 return next(url,ctx)
}})
