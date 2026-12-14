/**
 * Comprobar las fuentes exactas del HTML de estudio, incluso si la producción
 * ha cambiado ya de modelos o compresor. Solo extrae a la carpeta temporal
 * propia. Los SHA del inventario determinan los nombres y la integridad.
 */
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {zstdDecompressSync} from 'node:zlib'
import {transponer} from './columnas_original.mjs'
import {transponer as actual} from '../../PrototipoWeb/columnas.js'
const raiz=new URL('./',import.meta.url),archivo=s=>new URL(s,raiz)
const origen=archivo('../../Arte/Montura/Montar.html'),resumen=JSON.parse(readFileSync(archivo('Fuentes_web.json')))
const sha=b=>createHash('sha256').update(b).digest('hex')
const texto=readFileSync(origen,'utf8'),fuente=sha(texto)
if(fuente!==resumen.sha256)throw Error('La página no corresponde al inventario de Fuentes_web.json')
const nombres=new Map(resumen.modelos.map(q=>[q.sha256,q.nombre]))
const resultado={pagina:fuente,modelos:[],bytes:0},salida=archivo('tmp/mallas/')
mkdirSync(salida,{recursive:true})
for(const g of texto.matchAll(/["'](KLUv\/[A-Za-z0-9+/=]{128,})["']/g)){
 const datos=zstdDecompressSync(Buffer.from(g[1],'base64'))
 if(datos.toString('utf8',0,4)!=='glTF')continue
 let listo=false
 for(const [funcion,version] of [[transponer,'columnas_original.mjs'],[actual,'PrototipoWeb/columnas.js']]){
  const d=funcion(datos,true),hash=sha(d),nombre=nombres.get(hash)
  if(!nombre)continue
  if(!/^[^\\/]+\.glb$/.test(nombre))throw Error('Nombre de modelo no admitido en el inventario')
  writeFileSync(new URL(nombre,salida),d)
  resultado.modelos.push({nombre,sha256:hash,bytes:d.length,lector:version})
  resultado.bytes+=d.length
  nombres.delete(hash);listo=true;break
 }
 if(!listo)throw Error('No se pudo restaurar la huella del GLB')
}
if(nombres.size)throw Error('Faltan modelos del inventario')
resultado.modelos.sort((a,b)=>a.nombre.localeCompare(b.nombre,'es'))
writeFileSync(archivo('Recuperacion.json'),JSON.stringify(resultado,null,2)+'\n')
console.log(resultado.modelos.length,resultado.bytes,resultado.pagina)
