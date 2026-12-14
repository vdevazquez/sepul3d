// Fijar el dibujo y el controlador de las versiones contrastadas aunque cambie producción.
import {readFileSync} from 'node:fs'
import {registerHooks} from 'node:module'
const web=new URL('../../../PrototipoWeb/',import.meta.url)
const fijas=new Map(),archivo=s=>new URL(s,import.meta.url)
const fijar=(nombre,copia)=>fijas.set(new URL(nombre,web).href,readFileSync(archivo(copia),'utf8'))
fijar('figuras.js','AN2/figuras.js.txt')
fijar('llegada.js','AN2/llegada.js.txt')
fijar('semillas.js',process.env.ESCENA==='AN5'?'Hilo/AN5/semillas.js.txt':'AN2/semillas.js.txt')
fijar('ramal.js','Carga/ramal.mjs')
fijar('escena.js',['AN2','AN5'].includes(process.env.ESCENA)?'AN2/escena.js.txt':'escenaAM.js.txt')
if(!process.env.PARTIDA)process.env.PARTIDA=archivo('Carga/05.json').pathname
registerHooks({load(url,ctx,siguiente){
 if(fijas.has(url))return {format:'module',shortCircuit:true,source:fijas.get(url)}
 return siguiente(url,ctx)
}})
