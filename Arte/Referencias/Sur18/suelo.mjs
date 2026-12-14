// Montaje reversible en el proceso de Node. Mantiene el código publicado intacto durante los ensayos.
import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
const archivo=new URL('../../../PrototipoWeb/borde.js',import.meta.url)
export function sueloDePrueba(usar){
 const lector=readFileSync(archivo,'utf8')
 const patron=/^import (\w+) from '[^'\n]*Pie0762\.json'[^\n]*\n/m
 const previo=lector.match(patron)
 if(usar===!!previo)return lector
 let source
 if(usar){
  const imp="import bajo18 from '../Arte/Referencias/Sur18/Pie0762.json' with {type:'json'}\n"
  source=imp+lector.replace(/(const piezas=\[[^\]\n]+)/,'$1,bajo18')
 }else{
  const cmp=previo[1]
  source=lector.replace(patron,'').replace(/const piezas=\[([^\]\n]+)\]/,(_,c)=>
       'const piezas=['+c.split(',').filter(k=>k.trim()!==cmp).join(',')+']')
 }
 if(source===lector||source.includes('Pie0762')!==usar)throw Error('Revisar el montaje del suelo en España 18')
 registerHooks({load(url,c,next){
   if(url===archivo.href)return {format:'module',source,shortCircuit:true}
   return next(url,c)
 }})
 return source
}
