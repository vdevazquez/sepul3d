/** Banco local del paso alto y la parcela de Fernán González. El motor activo
 * usa la rasante y los nueve polígonos del proyecto. El registro de Node solo
 * reconstruye la cartografía anterior para comprobar el origen de los casos. */
import {readFileSync,writeFileSync} from 'node:fs'
import {registerHooks} from 'node:module'
import {createHash} from 'node:crypto'
const base=new URL('./',import.meta.url)
const web=s=>new URL('../../../PrototipoWeb/'+s,base)
const texto=p=>readFileSync(p,'utf8')
const firma=p=>createHash('sha256').update(texto(p)).digest('hex')
const leer=p=>JSON.parse(texto(new URL(p,base)))
const contornos=JSON.parse(texto(web('contornos.json')))
const partes=contornos.filter(r=>r.id==='Fernan12')
if(partes.length!==9)throw Error('Hacen falta las nueve huellas de Fernán González.')
const muro={origen:[-30.55,75.9],T:[.70854,-.70567],N:[.70567,.70854],uvw:[]}
for(const [i,e] of partes.slice(0,8).entries()){
 for(const k of i?[2]:[0,2]){
  const a=e.puntos[k],b=e.puntos[k+1],x=(a[0]+b[0])*.5-muro.origen[0],y=(a[1]+b[1])*.5-muro.origen[1]
  muro.uvw.push([x*muro.T[0]+y*muro.T[1],x*muro.N[0]+y*muro.N[1]])
 }
}
const fuentes=Object.fromEntries(['geo.js','motor.js','continuidad.js','recuperarFernan.js','contactoMula.js','contornos.json','../Arte/Referencias/Fernan/Pie0571.json'].map(s=>[s,firma(web(s))]))
const previo=web('geo.js?antesDeFernan'),antes=web('contactoMula.js?antesDeFernan')
const hook=registerHooks({load(url,ctx,next){
 if(url===previo.href){
  // En este rectángulo el suelo del plano 8 procede de la retícula de 0,50 m.
  const source=texto(web('geo.js')).replace("import contornos from './contornos.json' with {type:'json'}",
   "import sinFiltro from './contornos.json' with {type:'json'}\nconst contornos=sinFiltro.filter(e=>e.id!=='Fernan12')")
   .replace('const patch=bordeZ(x,y)','const patch=x>-38&&x< -13&&y>55&&y<85?undefined:bordeZ(x,y)')
  if(!source.includes('sinFiltro')||!source.includes('x>-38'))throw Error('Revisar el plano anterior')
  return {format:'module',shortCircuit:true,source}
 }
 if(url===antes.href){
  const source=texto(web('contactoMula.js')).replaceAll("'./geo.js'","'./geo.js?antesDeFernan'")
  return {format:'module',shortCircuit:true,source}
 }
 return next(url,ctx)
}})
export const anterior=await import(previo),aparejoAnterior=await import(antes)
hook.deregister()
export const G=await import(web('geo.js')),M=await import(web('motor.js')),Q=await import(web('contactoMula.js'))
export const F=await import(web('recuperarFernan.js'))
export {leer,web,muro,partes,fuentes}
export function guardar(datos,nombre){
 for(const [s,v]of Object.entries(fuentes))if(v!==firma(web(s)))throw Error('Fuente modificada durante el ensayo. '+s)
 writeFileSync(new URL(nombre+'.json',base),JSON.stringify(datos,(k,v)=>typeof v==='number'?+v.toFixed(7):v,2)+'\n')
}
