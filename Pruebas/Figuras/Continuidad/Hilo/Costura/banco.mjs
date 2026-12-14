import {readFileSync,writeFileSync}from 'node:fs'
import {fileURLToPath}from 'node:url'
import {createRequire}from 'node:module'
const web=fileURLToPath(new URL('../../../../../PrototipoWeb/',import.meta.url))
const pkg=createRequire(web+'package.json')
const figura=readFileSync(process.env.FIGURAS||'/tmp/figurasRemiendo.js','utf8')
const r=await pkg('esbuild').build({entryPoints:[fileURLToPath(new URL('mesa.js',import.meta.url))],nodePaths:[web+'node_modules'],
 plugins:[{name:'costura',setup(b){
  b.onResolve({filter:/^three$/},()=>({path:web+'node_modules/three/build/three.module.js'}))
  b.onResolve({filter:/^figura-de-control$/},()=>({path:'perfil',namespace:'paño'}))
  b.onLoad({filter:/.*/,namespace:'paño'},()=>({resolveDir:web,loader:'js',contents:figura}))
  // El ensayo visual en mesa no formula consultas del terreno.
  b.onResolve({filter:/^\.\/(geo|borde)\.js$/},()=>({path:'mesa',namespace:'mesa'}))
  b.onLoad({filter:/.*/,namespace:'mesa'},()=>({resolveDir:web,loader:'js',contents:'export const height=()=>0,bordeZ=()=>{},bordeCells=new Set(),bordeFaces=[],bordeVertices=[]'}))
 }}],bundle:true,write:false,format:'iife',target:'es2022',minify:true})
writeFileSync(process.argv[2],'<meta charset="utf-8"><body><script>'+r.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')+'</script>')
