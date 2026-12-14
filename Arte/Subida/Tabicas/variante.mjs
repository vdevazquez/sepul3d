// Ensayo en memoria. Carga íntegra de los sectores y del índice de alturas.
// La capa visible se vuelve a construir a partir de la misma lista al terminar.
import {readFileSync} from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
export const sitio=fileURLToPath(new URL('.',import.meta.url))
export const web=resolve(process.env.PROYECTO||resolve(sitio,'../../..'),'PrototipoWeb')
export const planeamiento=resolve(web,'../Arte/Subida/Planeamiento')
export const datos=JSON.parse(readFileSync(resolve(sitio,'Visible.json')))
const anterior=JSON.parse(readFileSync(resolve(planeamiento,'Perfil_2.json')))
const prueba=JSON.parse(readFileSync(resolve(sitio,'Prueba_visible.json')))
assert.deepEqual(datos.celdas,anterior.celdas)
export const original=readFileSync(resolve(web,'borde.js'),'utf8')
export function insertar(src,modo='visible'){
 assert.equal(src,original)
 assert(src.includes('const piezas=')&&src.includes('import superior from')&&src.includes('Perfil_2.json'))
 if(src.includes('export const usarTabicas=')){
  // H06. Variante integrada, que no necesita reconstruir datos en memoria.
  if(modo==='visible')return src
  if(modo==='intacto')return src.replace(/^export const usarTabicas=.*$/m,'export const usarTabicas=false')
  assert.equal(modo,'forzar')
  const salida=src.replace('const marcha=agrupar(piezas)','const marcha=agrupar(piezas.map(z=>z===superior?relieve:z))')
   .replace(' const entry=', ' if(D===0)continue\n const entry=')
  assert(salida.includes('if(D===0)continue')&&salida.includes('const marcha=agrupar(piezas.map'))
  return salida
 }
 if(modo==='intacto')return src
 if(modo==='forzar'){
  // Control negativo. Pasar al pie la misma superficie óptica a plomo. Se
  // omiten los triángulos sin área en planta antes de cualquier división.
  const nueva=src.replace(/^import superior from [^\n]+$/m,()=> 'const superior='+JSON.stringify(datos)).replace(' const entry=', ' if(D===0)continue\n const entry=')
  assert(nueva.includes('if(D===0)continue'))
  return nueva
 }
 assert.equal(modo,'visible')
 return src+'\nif(usarNube){\n'+
  'const vista='+JSON.stringify(datos)+'\n'+
  'bordeFaces.length=bordeVertices.length=0\n'+
  'for(const sector of piezas){const zona=sector===superior?vista:sector\n'+
  ' const primero=bordeVertices.length\n'+
  ' bordeFaces.push(...zona.triangulos.map(([a,b,c,t])=>[a+primero,b+primero,c+primero,t]))\n'+
  ' bordeVertices.push(...zona.vertices.map(p=>p.map(Math.fround)))\n'+
  '}\n}\n'
}
