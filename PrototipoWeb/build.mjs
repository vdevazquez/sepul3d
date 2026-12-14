import './catalogo.mjs'
import {empaquetar,report,vidrios,transformarCapa,capas} from './comprimir.mjs'
import {build} from 'esbuild'
import {writeFileSync,readFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const libre=process.argv.includes('--visita'),s=libre?'-visita':'',destino=libre?'Visitar.html':'Jugar.html'
const ligero=process.argv.includes('--ligero')
const r=await build({
 absWorkingDir:process.cwd(),
 plugins:[{name:'mallas',setup(b){
  if(ligero)b.onLoad({filter:/[/]Campo2500[.]jpg$/},()=>({loader:'dataurl',contents:readFileSync('../Arte/Referencias/IGN/Villa/Campo750.jpg')}))
  if(ligero)b.onLoad({filter:/[/]ortofoto[.]js$/},()=>({
    loader:'js',resolveDir:process.cwd(),
    contents:"import general from '../Arte/Referencias/IGN/Villa/1500.jpg';export default [general]"
  }))
  b.onLoad({filter:/(suelo2025|MDT05|Oclusion)\.json$/},a=>transformarCapa(a.path))
  b.onLoad({filter:/Vidrios\.json$/},a=>({loader:'json',contents:vidrios(a.path)}))
  b.onLoad({filter:/\.glb$/},args=>({loader:'base64',contents:empaquetar(args.path)}))
 }}],
 entryPoints:[libre?'libre.js':'juego.js'],bundle:true,minify:true,legalComments:'inline',
 loader:{'.jpg':'dataurl','.glb':'dataurl','.html':'text'},target:'es2022',write:false
})
// Los dos ejecutables incluyen fuentes, avisos y licencia. Sin peticiones de red.
const fuentes=['BarlowCondensed','Manrope'].map((f,i)=>{
 const dir='Tipografia/'+f
 const datos=readFileSync(dir+'.woff2').toString('base64')
 const licencia=readFileSync(dir+'-OFL.txt','utf8')
 return '<script type="text/plain" data-ofl="'+f+'">\n'+licencia+'\n</script><style>@font-face{font-family:"'+f+'";src:url(data:font/woff2;base64,'+datos+') format("woff2");font-weight:'+(i?'200 800':'800')+';font-style:'+(i?'normal':'italic')+';font-display:swap}</style>'
}).join('')
const html=readFileSync(libre?'libre.html':'plantilla.html','utf8').replace('<!--TIPOGRAFIA-->',()=>fuentes).replace('/*JUEGO*/',()=>r.outputFiles[0].text.replaceAll('</script','<\\/script'))
writeFileSync(destino,html)
console.log(Buffer.byteLength(html),'bytes. Abre '+destino+' en un navegador de escritorio.')
const tabla=(l)=>JSON.stringify(l.sort((a,b)=>a.archivo.localeCompare(b.archivo,'es')),null,2)+'\n'
writeFileSync('geometria'+s+'.json',tabla(report))
writeFileSync('capas'+s+'.json',tabla(capas))
console.log('GLB recompuestos byte por byte', report.length,report.reduce((a,b)=>a+b.comprimido,0))
console.log('Capas numéricas recuperadas',capas.length,capas.reduce((a,b)=>a+b.elementos,0))
