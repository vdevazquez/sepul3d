// Reproduce una copia volátil del juego sin modificar catálogo, HTML, guardado ni caché.
import {readFileSync as file} from 'node:fs'
import {inflateSync,zstdCompressSync,constants} from 'node:zlib'
import {fileURLToPath} from 'node:url'
import {join,resolve} from 'node:path'
import {build} from '../../../../../PrototipoWeb/node_modules/esbuild/lib/main.js'
import {transponer} from '../../../../../PrototipoWeb/columnas.js'
const aqui=fileURLToPath(new URL('.',import.meta.url)),web=resolve(aqui,'../../../../../PrototipoWeb')
const read=p=>JSON.parse(file(p)),local=p=>join(aqui,p),cwd=p=>join(web,p)
const modo=process.argv[2]||'actual'
const activo=file(cwd('firme.js'),'utf8')
const quitar=activo
  .replace(/^import \{canaleta\}[^\n]+\n/m,'')
  .replace("if(id==='ES01')canaleta(T,geo,tiles[clave])",'')
  .replace("const clave=id==='T01'||id==='ES01'?", "const clave=id==='T01'?")
const seleccion=modo==='estudio'?'canaleta_inicial.js':'canaleta.js'
const reemplazo=modo==='base'?quitar:activo.replace('Pavimento/canaleta.js','Pavimento/'+seleccion)
const ficha=read(local(modo==='base'?'Firme_anterior.json':'Firme_estudio.json'))
if(modo==='base'?reemplazo.includes('canaleta'):!reemplazo.includes('canaleta(T,geo,tiles[clave])'))throw Error('Revisar puntos de entrada de firme.js')
const comprimir=src=>zstdCompressSync(src,{params:{[constants.ZSTD_c_compressionLevel]:4}})
const json=d=>({loader:'json',contents:JSON.stringify(d)})
const out=await build({absWorkingDir:web,entryPoints:['juego.js'],nodePaths:[join(web,'node_modules')],bundle:true,minify:true,write:false,target:'es2022',
 loader:{'.jpg':'dataurl','.html':'text'},plugins:[{name:'prueba-local',setup(b){
  {
   b.onLoad({filter:/firme-subida\.json$/},()=>json(ficha))
   b.onLoad({filter:/firme\.js$/},()=>({loader:'js',contents:reemplazo,resolveDir:web}))
  }
  b.onLoad({filter:/Vidrios\.json$/},args=>{
   const d=read(args.path)
   d.zstd=comprimir(inflateSync(Buffer.from(d.textura,'base64'))).toString('base64')
   delete d.textura;return json(d)
  })
  b.onLoad({filter:/\.glb$/},args=>({loader:'base64',contents:comprimir(transponer(file(args.path)))}))
 }}]})
const html=file(cwd('plantilla.html'),'utf8').replace('/*JUEGO*/',()=>out.outputFiles[0].text.replaceAll('</script','<\\/script'))
process.stdout.write(html)
