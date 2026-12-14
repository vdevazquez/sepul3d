/** Conserva la versión de los obstáculos y el motor en las pruebas de llegada. */
import {readFileSync,existsSync} from 'node:fs'
import {registerHooks} from 'node:module'
import '../fijar.mjs'
const base=new URL((process.env.VERSION||'AN7')+'/',import.meta.url)
const web=new URL('../../../../PrototipoWeb/',import.meta.url)
process.env.MOTOR??=new URL('motor.js.txt',base).pathname
const fijas=new Map()
for(const id of ['contactoMula','geo','llegada','semillas','escena']){
 const url=new URL(id+'.js.txt',base)
 if(existsSync(url))fijas.set(new URL(id+'.js',web).href,readFileSync(url,'utf8'))
}
registerHooks({load(url,ctx,siguiente){
 if(fijas.has(url))return {format:'module',shortCircuit:true,source:fijas.get(url)}
 return siguiente(url,ctx)
}})
