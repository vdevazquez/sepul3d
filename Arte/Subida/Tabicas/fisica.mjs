import{datos,sitio,original,insertar,web}from'./variante.mjs'
import{readFileSync}from'node:fs'
import{resolve}from'node:path'
import assert from'node:assert/strict'
const altura=readFileSync(resolve(sitio,'tabicas.js'),'utf8')
export function capa(src,activar='true'){
 let patch=insertar(src,'visible').slice(src.length)
 const re=/const vista=(.*)\n/
 const datos=patch.match(re)[0]
 patch=patch.replace(re,'').replace('if(usarNube){','if(activaTabicas){')
 return src+'\nconst activaTabicas=usarNube&&('+activar+')\n'+datos+patch+'\n'+altura+'\nconst enTabica=superficieTabicas(vista,activaTabicas)\n'+
   'export function bordeApoyo(x,y){return enTabica(x,y)??bordeZ(x,y)}\n'
}
export function sustituir(path,src,modo,opcion='true'){
 if(original.includes('export const usarTabicas=')){
  // Comparaciones históricas. La opción sombra utiliza íntegramente H06.
  if(modo==='sombra')return src
  if(modo==='intacto')return path===resolve(web,'borde.js')?insertar(src,'intacto'):src
  if(path===resolve(web,'sombraContacto.js'))return src.replace('if(!sombraEnPiedra(sh,actor)){','{')
  if(path===resolve(web,'borde.js')&&modo==='simple')return src.replace('return enTabica(x,y)??bordeZ(x,y)','return bordeZ(x,y)')
  if(path===resolve(web,'pisadas.js')&&modo==='raiz')return src.replace('const base=bordeZ(...p)??sueloVisual(p)','const base=sueloVisual(p)')
  return src
 }
 if(modo==='intacto')return src
 if(path===resolve(web,'borde.js')){
  if(modo==='simple')return insertar(src,'visible')
  return capa(src,opcion)
 }
 if(modo==='simple')return src
 if(path===resolve(web,'sombraContacto.js')&&modo==='sombra'){
  const codigo=readFileSync(resolve(sitio,'sombra.js'),'utf8')
  const q=src.replace(' const a=sh.geometry.attributes.position',' if(!sombraEnPiedra(sh,actor)){\n const a=sh.geometry.attributes.position').replace(' a.needsUpdate=true',' a.needsUpdate=true\n }')
  assert(q.includes('if(!sombraEnPiedra'))
  return "import{bordeFaces,bordeVertices,bordeCells,usarNube}from'./borde.js'\nimport{height}from'./geo.js'\n"+q+"\n"+codigo+"\nconst sombraEnPiedra=contactosTabicas(T,bordeCells,bordeFaces,bordeVertices,height,usarNube&&("+opcion+"))\n"
 }
 if(path===resolve(web,'figuras.js')){
   const z=src.replace('import {bordeZ,bordeCells','import {bordeApoyo,bordeCells').replace('const borde=bordeZ(este,norte)','const borde=bordeApoyo(este,norte)')
   assert(z.includes('const borde=bordeApoyo('))
   return z
 }
 if(path===resolve(web,'pisadas.js')&&modo!=='raiz'){
  const v=src.replace('const base=sueloVisual(p),c=','const base=bordeZ(...p)??sueloVisual(p),c=')
  assert.notEqual(v,src)
  return "import {bordeZ} from './borde.js'\n"+v
 }
 return src
}
