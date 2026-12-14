// Reutiliza el ensayo de marcha nativo en un proceso local de solo lectura y
// conserva todos los fotogramas físicos en memoria para medir distancia a las copas.
import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const entrada=new URL('../guiadas.mjs',import.meta.url)
const original=readFileSync(entrada,'utf8')
const marca='filas.push({paso:i,pk_m:red(s)'
assert.ok(original.includes(marca))
const salida=original.replace(marca,'globalThis.muestras.push([sentido,+primera,+suave,i,s,...cam.position,cam.z,...p,zh]);'+marca)
registerHooks({load(path,context,next){
 if(path!==entrada.href)return next(path,context)
 return {format:'module',source:salida,shortCircuit:true}
}})
globalThis.muestras=[]
process.argv.splice(2,Infinity,'--nativo','--comprobar')
console.log=(...v)=>console.error(...v)
await import(entrada.href)
process.stdout.write(JSON.stringify(globalThis.muestras))
