/**
 * Variante del ráster de continuidad, con colores independientes para cada
 * saco y para el ramal. La medida es potencial y solo considera a Elvira,
 * al animal y a la cuerda. Ignora la arquitectura y el resto de viandantes.
 */
import fs from 'node:fs'
const archivo=new URL('../medir.js',import.meta.url),f=fs.readFileSync(archivo,'utf8')
const fuente=f.slice(f.indexOf('({divisor='),f.indexOf(' const redondear='))
 .replace('else if(/Saco/.test(o.name))tipo=5',"else if(/^Saco [12]$/.test(o.name))tipo=o.name==='Saco 1'?5:6")
if(!fuente.includes('tipo=o.name'))throw Error('Revisar el asignador de sacos de medir.js')
export const leer=fuente+`
 const n=new Uint32Array(8)
 const suma=()=>{n.fill(0);for(let i=0;i<tag.length;i++)n[tag[i]]++;return Array.from(n,x=>x*divisor*divisor)}
 const pedir=()=>{
  proy.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
  z.fill(0);tag.fill(0)
  if(e.visible)actor(e,1)
  if(m.visible)actor(m,3)
  for(const p of s.cord)if(p.visible)actor(p,7)
  const [fondo,cuerpo,cara,lomo,cabeza,s1,s2,cuerda]=suma()
  return {cuerpo,cara,lomo,cabeza,s1,s2,cuerda}
 }
 return pedir
}`
export function lector(divisor=2){
 return new Function('return ('+leer+'\n)')()({divisor})
}
