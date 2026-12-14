/** Consulta de solo lectura para los bancos de UE. El módulo del juego
 * permanece cerrado y las listas devueltas son copias independientes. */
import {registerHooks}from'node:module'
import {readFileSync}from'node:fs'
const fuente=new URL('../../../PrototipoWeb/recuperarFernan.js',import.meta.url)
const consulta=new URL(fuente+'?candidatos')
const hook=registerHooks({load(url,ctx,next){
 if(url===consulta.href)return{format:'module',shortCircuit:true,source:readFileSync(fuente,'utf8')+'\nexport {candidatos}\n'}
 return next(url,ctx)
}})
const f=await import(consulta)
hook.deregister()
export function candidatos(k){
 if(k!==0&&k!==1)throw new RangeError('Se esperaba 0 para Elvira o 1 para la mula')
 return structuredClone(f.candidatos(k))
}
if(import.meta.main)for(let j=0;j<2;j++)console.log(j,candidatos(j).length)
