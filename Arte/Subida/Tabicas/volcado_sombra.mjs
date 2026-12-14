// Preparar una copia única con selector de relieve solo para las vistas de estudio.
import {readFileSync as read,writeFileSync}from'node:fs'
import {resolve}from'node:path'
import {inflateSync,zstdCompressSync,constants}from'node:zlib'
import {sitio,web,original,insertar}from'./variante.mjs'
import {sustituir} from './fisica.mjs'
const {build}=await import(resolve(web,'node_modules/esbuild/lib/main.js'))
const {transponer}=await import(resolve(web,'columnas.js'))
const comprimir=v=>zstdCompressSync(v,{params:{[constants.ZSTD_c_compressionLevel]:4}})
const output=await build({
 absWorkingDir:web,entryPoints:['juego.js'],nodePaths:[resolve(web,'node_modules')],minify:true,write:false,target:'es2022',bundle:true,
 loader:{'.jpg':'dataurl','.glb':'dataurl','.html':'text'},plugins:[{name:'prueba-tabicas',setup(b){
   b.onLoad({filter:/(borde|figuras|pisadas|sombraContacto)\.js$/},a=>{
     const src=read(a.path,'utf8')
     const op="new URLSearchParams(location.search).has('tabicas')"
     let out=sustituir(a.path,src,'sombra',op)
     if(a.path===resolve(web,'borde.js'))out+='\nwindow.tabicaPrueba={z:bordeZ,caras:bordeFaces.length}'
     return {loader:'js',resolveDir:web,contents:out}
   })
   b.onLoad({filter:/Vidrios\.json$/},a=>{
     const v=JSON.parse(read(a.path));v.zstd=comprimir(inflateSync(Buffer.from(v.textura,'base64'))).toString('base64');delete v.textura
     return {loader:'json',contents:JSON.stringify(v)}
   })
   b.onLoad({filter:/\.glb$/},a=>({loader:'base64',contents:comprimir(transponer(read(a.path)))}))
 }}]})
const html=read(resolve(web,'plantilla.html'),'utf8').replace('/*JUEGO*/',()=>output.outputFiles[0].text.replaceAll('</script','<\\/script'))
writeFileSync(resolve(process.env.DESTINO||sitio,'Revisada.html'),html)
console.log('Copia temporal',Buffer.byteLength(html))
