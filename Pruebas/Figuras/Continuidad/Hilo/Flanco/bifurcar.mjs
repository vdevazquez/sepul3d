/** Las versiones comparadas viven en esta carpeta. No se escribe en el motor. */
import {registerHooks}from 'node:module'
import fs from 'node:fs'
if(!process.env.ACTIVO)await import('../fijar.mjs')
const direccion=s=>new URL(s,import.meta.url)
const geo=process.env.GEO||direccion('../AN9/geo.js.txt')
const contacto=process.env.CONTACTO||direccion('../AN9/contactoMula.js.txt')
const ruta=nombre=>direccion('../../../../../PrototipoWeb/'+nombre+'.js').href
const base=fs.readFileSync(geo,'utf8')+'\nexport const carasEn=(p)=>cells.get(cell(p))||[]\n'
const cu=fs.readFileSync(contacto,'utf8')
registerHooks({load(url,ctx,next){
 if(url===ruta('motor'))return{format:'module',shortCircuit:true,source:fs.readFileSync(process.env.MOTOR,'utf8')}
 if(url===ruta('geo'))return{format:'module',shortCircuit:true,source:base}
 if(url===ruta('contactoMula'))return{format:'module',shortCircuit:true,source:cu}
 if(url===ruta('ramal')&&process.env.RAMAL)return{format:'module',shortCircuit:true,source:fs.readFileSync(process.env.RAMAL,'utf8')}
 return next(url,ctx)
}})
