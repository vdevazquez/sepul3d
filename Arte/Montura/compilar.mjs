/**
 * Consolida una página autónoma. Se conserva el formato de los GLB del
 * prototipo y se comprueba su vuelta byte a byte. El empaquetado no genera
 * ficheros ni cachés en PrototipoWeb.
 */
import {readFileSync,writeFileSync,existsSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {basename} from 'node:path'
import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
import {zstdCompressSync,constants,inflateSync} from 'node:zlib'
import {transponer} from '../../PrototipoWeb/columnas.js'
const raiz=new URL('./',import.meta.url),web=new URL('../../PrototipoWeb/',raiz)
const requireWeb=createRequire(new URL('package.json',web))
const {build}=requireWeb('esbuild'),{decompress}=requireWeb('fzstd')
const firma=d=>createHash('sha256').update(d).digest('hex')
const algoritmo=firma(readFileSync(new URL('columnas.js',web)))
const zip=d=>zstdCompressSync(d,{params:{[constants.ZSTD_c_compressionLevel]:12}})
const glb=[]
const empaquetar=archivo=>{
 const datos=readFileSync(archivo),hash=firma(datos)
 const cache=new URL('node_modules/.cache/sepulveda/'+hash+'-'+algoritmo+'-17.zst',web)
 const archivoZip=existsSync(cache)?readFileSync(cache):zip(transponer(datos))
 if(Buffer.compare(datos,transponer(decompress(archivoZip),true)))throw Error('Error al recuperar '+archivo)
 glb.push({nombre:basename(archivo),sha256:hash})
 return {loader:'base64',contents:archivoZip}
}
function json(archivo){
 const d=readFileSync(archivo),z=zip(d)
 if(Buffer.compare(d,decompress(z)))throw Error('No se pudo reconstruir '+archivo)
 return {loader:'js',resolveDir:fileURLToPath(web),contents:"import {decompress} from 'fzstd';const texto='"+z.toString('base64')+"';const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(texto):Uint8Array.from(atob(texto),c=>c.charCodeAt(0));export default JSON.parse(new TextDecoder().decode(decompress(bytes)))"}
}
function cristales(archivo){
 const r=JSON.parse(readFileSync(archivo)),d=inflateSync(Buffer.from(r.textura,'base64'))
 if(d.length!==r.w*r.h*r.columnas*r.filas*2)throw Error('Sondas de reflexión incompletas')
 r.zstd=zip(d).toString('base64')
 delete r.textura
 return {loader:'json',contents:JSON.stringify(r)}
}
const resultado=await build({
 absWorkingDir:fileURLToPath(raiz),entryPoints:['visor.mjs'],bundle:true,
 target:'es2022',minify:true,write:false,legalComments:'inline',loader:{'.jpg':'dataurl'},
 plugins:[{name:'montura',setup(b){
  b.onLoad({filter:/\.glb$/},a=>empaquetar(a.path))
  b.onLoad({filter:/Vidrios\.json$/},a=>cristales(a.path))
  b.onLoad({filter:/(suelo2025|MDT05|Oclusion|oclusionFiguras|Volumenes_Catastro)\.json$/},a=>json(a.path))
 }}]
})
const guion=resultado.outputFiles[0].text.replaceAll('</script','<\\/script')
const html=readFileSync(new URL('pagina.html',raiz),'utf8').replace('/*MONTURA*/',()=>guion)
writeFileSync(new URL('Montar.html',raiz),html)
const registro={bytes:Buffer.byteLength(html),sha256:firma(html),modelos:glb.sort((a,b)=>a.nombre.localeCompare(b.nombre,'es'))}
writeFileSync(new URL('../../Pruebas/Montura/Fuentes_web.json',raiz),JSON.stringify(registro,null,2)+'\n')
console.log(registro.bytes,'bytes y',glb.length,'modelos en Montar.html',registro.sha256)
