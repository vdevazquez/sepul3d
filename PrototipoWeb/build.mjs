import './catalogo.mjs'
import {empaquetar,report,vidrios,transformarCapa,capas} from './comprimir.mjs'
import {build} from 'esbuild'
import {writeFileSync,readFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const r=await build({
 absWorkingDir:process.cwd(),
 plugins:[{name:'mallas',setup(b){
  b.onLoad({filter:/(suelo2025|MDT05|Oclusion)\.json$/},a=>transformarCapa(a.path))
  b.onLoad({filter:/Vidrios\.json$/},a=>({loader:'json',contents:vidrios(a.path)}))
  b.onLoad({filter:/\.glb$/},args=>({loader:'base64',contents:empaquetar(args.path)}))
 }}],
 entryPoints:['juego.js'],bundle:true,minify:true,legalComments:'inline',
 loader:{'.jpg':'dataurl','.glb':'dataurl','.html':'text'},target:'es2022',write:false
})
const html=readFileSync('plantilla.html','utf8').replace('/*JUEGO*/',()=>r.outputFiles[0].text.replaceAll('</script','<\\/script'))
writeFileSync('Jugar.html',html)
console.log(Buffer.byteLength(html),'bytes. Abre Jugar.html en un navegador de escritorio.')
const tabla=(l)=>JSON.stringify(l.sort((a,b)=>a.archivo.localeCompare(b.archivo,'es')),null,2)+'\n'
writeFileSync('geometria.json',tabla(report))
writeFileSync('capas.json',tabla(capas))
console.log('GLB recompuestos byte por byte', report.length,report.reduce((a,b)=>a+b.comprimido,0))
console.log('Capas numéricas recuperadas',capas.length,capas.reduce((a,b)=>a+b.elementos,0))
