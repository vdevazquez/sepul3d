// Los 25 paños del HTML. Se carga el candidato en una URL de módulo aislada
// bajo el mismo punto de resolución de dependencias que tramado.js.
import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import * as T from '../../../../PrototipoWeb/node_modules/three/build/three.module.js'
import {height} from '../../../../PrototipoWeb/geo.js'
import {transicion,mezclaEnBorde} from '../../../../PrototipoWeb/mezcla.js'
import {canaleta,sobreCanal} from '../../../Subida/Frentes/Bordes/Pavimento/canaleta.js'
import {uvBanda,proyectorBanda} from '../banda.js'
import {sueloJardin} from '../../Paso591/jardin.js'
const u=k=>new URL(k,import.meta.url)
const leer=k=>JSON.parse(readFileSync(u(k)))
export const archivos=['../../../Geometria/firmes.json','../../../../PrototipoWeb/firme-subida.json','../LF01.json','../LF02.json','../../../Calzada/BA01.json','../../../Calzada/BA02.json','../../Paso591/J01.json']
export const piezas=archivos.flatMap(leer)
const urlPrueba=u('../../../../PrototipoWeb/tramado.js?hipotesis')
const urlReferencia=u('../../../../PrototipoWeb/tramado.js?referencia')
const hooks=registerHooks({
 load(url,ctx,next){
  const r=next(url,ctx)
  if(url===urlReferencia.href)return {...r,source:readFileSync(u('Referencia.js.txt'),'utf8')}
  return url===urlPrueba.href?{...r,source:readFileSync(u('tramado.js'),'utf8')}:r
 }})
const {superficie}=await import(urlReferencia.href)
const nuevo=await import(urlPrueba.href)
hooks.deregister()
export const generador=[superficie,nuevo.superficie]
export const liberar=g=>g.dispose()
export function montar(p,i,datos=true){
 const f=generador[i]
 if(p.id==='J01'&&datos){
  const mesh=sueloJardin(T,f),g=mesh.geometry
  mesh.material.map.dispose();mesh.material.bumpMap.dispose();mesh.material.dispose()
  return g
 }
 const g=f(p)
 if(datos){
  if(p.borde_difuso)transicion(T,g,{},p)
  if(p.id==='ES01')canaleta(T,g,new T.MeshStandardMaterial())
  if(p.id==='LF01')uvBanda(g,p.eje,p.periodo,p.origen_uv)
 }
 return g
}
export {T,height,mezclaEnBorde,sobreCanal,proyectorBanda}
