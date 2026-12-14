// Las sustituciones de prueba existen solo dentro del compilador.
import {readFileSync as read,writeFileSync}from'node:fs'
import {resolve,dirname,basename}from'node:path'
import {fileURLToPath}from'node:url'
import {inflateSync,zstdCompressSync,constants}from'node:zlib'
import {orientada} from './orientar.mjs'
import {cambio,nuevas}from './banco.mjs'
const R=dirname(fileURLToPath(import.meta.url)),S=resolve(R,'..'),web=resolve(S,'../../PrototipoWeb')
const {build}=await import(resolve(web,'node_modules/esbuild/lib/main.js'))
const {transponer}=await import(resolve(web,'columnas.js'))
const comprimir=v=>zstdCompressSync(v,{params:{[constants.ZSTD_c_compressionLevel]:4}})
const fichero=f=>JSON.stringify(resolve(R,f))
const tmp=process.env.LADERA_TMP
const muro=process.env.MURO_GLB||resolve(S,'Margen_ensayo.glb')
const output=await build({
 absWorkingDir:web,entryPoints:['juego.js'],nodePaths:[resolve(web,'node_modules')],minify:true,write:false,target:'es2022',bundle:true,
 loader:{'.jpg':'dataurl','.glb':'dataurl','.html':'text'},plugins:[{name:'ladera-sin-guardar',setup(b){
   b.onLoad({filter:/(lotes|firme|vuelo|motor|continuidad|borde|juego)\.js$/},a=>{
     if(dirname(a.path)!==web)return undefined
     const nombre=basename(a.path)
     let src=read(a.path,'utf8')
     if(nombre==='lotes.js'&&!src.includes('id:"Margen"'))src=`import ladera from ${fichero(muro)};\n`+src+`\nlotes.push({id:"Margen",glb:ladera,partes:[],sobre:[]})`
     if(nombre==='firme.js'){
        src=`import {sobreCanal} from '../Arte/Subida/Frentes/Bordes/Pavimento/canaleta.js';import alternativa from ${fichero('ES01_ladera.json')} with {type:"json"};\n`+src
        const k="const tile=new T.Mesh(geo,tiles[clave]);"
        if(!src.includes(k))throw Error('Revisar composición de firmes')
        src=src.replace(k,k+`if(id==='ES01'){
          const extendida=superficie(alternativa[0]),v=extendida.getAttribute('position')
          const a=new Float32Array(v.count*4)
          for(let i=0;i<v.count;i++)a.set(sobreCanal(v.getX(i),-v.getZ(i)),i*4)
          extendida.setAttribute('canalES',new T.BufferAttribute(a,4))
          window.ampliarES=(encender)=>{tile.geometry=encender?extendida:geo;return tile.geometry.index.count/3}
        }`)
     }
     if(nombre==='borde.js')src+='\nwindow.rasanteLadera={z:bordeZ,caras:bordeFaces.length}'
     if(nombre==='motor.js')src=orientada(src)
     if(nombre==='continuidad.js')src=cambio(src)
     if(nombre==='juego.js'){
       if(!src.includes('afectaMuretes(d)')) throw Error('Aún falta la protección de la transición de maqueta en juego.js')
     }
     if(nombre==='vuelo.js'){
       const k='copasCierre(T,seto,hoja,hojas,Pieza,corteza);',l='copasLadera(T,seto,hoja,hojas,Pieza,corteza);'
       if(!src.includes(l))src="import {copasLadera} from "+fichero("ramaje.js")+";\n"+src.replace(k,k+l)
       src=src.replace(l,'window.arboladoLadera='+l)
     }
     return {loader:'js',resolveDir:web,contents:src}
   })
   b.onLoad({filter:/firme-subida\.json$/},a=>({loader:'json',contents:read(resolve(S,'Frentes/Bordes/Pavimento/Firme_estudio.json'))}))
   b.onLoad({filter:/contornos\.json$/},a=>{
     if(dirname(a.path)!==web)return undefined
     const anterior=JSON.parse(read(a.path)).filter(e=>!nuevas.some(h=>h.id===e.id))
     return {loader:'json',contents:JSON.stringify([...anterior,...nuevas])}
   })
   b.onLoad({filter:/Vidrios\.json$/},a=>{
     const v=JSON.parse(read(a.path));v.zstd=comprimir(inflateSync(Buffer.from(v.textura,'base64'))).toString('base64');delete v.textura
     return {loader:'json',contents:JSON.stringify(v)}
   })
   b.onLoad({filter:/\.glb$/},a=>({loader:'base64',contents:comprimir(transponer(read(a.path)))}))
 }}]})
const html=read(resolve(web,'plantilla.html'),'utf8').replace('/*JUEGO*/',()=>output.outputFiles[0].text.replaceAll('</script','<\\/script'))
writeFileSync(resolve(tmp,'Ladera.tmp.html'),html)
console.log('Copia temporal',Buffer.byteLength(html))
