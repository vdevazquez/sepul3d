// Copia independiente entregada por stdout. No usa la caché de producción ni el catálogo.
import {readFileSync as file} from 'node:fs'
import {inflateSync,zstdCompressSync,constants} from 'node:zlib'
import {fileURLToPath} from 'node:url'
import {join,resolve} from 'node:path'
import {build} from '../../../../../../PrototipoWeb/node_modules/esbuild/lib/main.js'
import {transponer} from '../../../../../../PrototipoWeb/columnas.js'
import assert from 'node:assert/strict'
const aqui=fileURLToPath(new URL('.',import.meta.url)),web=resolve(aqui,'../../../../../../PrototipoWeb')
const read=p=>JSON.parse(file(p)),local=p=>join(aqui,p),cwd=p=>join(web,p)
const modo=process.argv[2]||'ambos'
assert(['ambos','base','rasante','seis'].includes(modo))
const suelo=['ambos','rasante'].includes(modo),seis=['ambos','seis'].includes(modo)
const comprimir=src=>zstdCompressSync(src,{params:{[constants.ZSTD_c_compressionLevel]:3}})
const json=d=>({loader:'json',contents:JSON.stringify(d)})
const js=contents=>({loader:'js',contents,resolveDir:web})
const piezas=[read(local('Rasante_estudio.json')),read(local('Encaje_estudio.json'))]
const clave='LevanteEstudio'
const pris=read(local('Prismas_estudio.json')).map(p=>({...p,id:clave}))
const out=await build({absWorkingDir:web,entryPoints:['juego.js'],nodePaths:[join(web,'node_modules')],bundle:true,minify:true,write:false,target:'es2022',
 loader:{'.jpg':'dataurl','.html':'text'},plugins:[{name:'lectura-este',setup(b){
  b.onLoad({filter:/borde\.js$/},a=>{
   const src=file(a.path,'utf8'),key=/const piezas=(\[[^\n]*?\])\n/
   assert(key.test(src))
   return js(src.replace(key,(_,l)=>{
    const ids=l.slice(1,-1).split(',').filter(q=>!['levante','encaje'].includes(q.trim()))
    return 'const piezas=['+ids.join(',')+']'+(suelo?'.concat('+JSON.stringify(piezas)+')':'')+'\n'
   }))
  })
  {
   b.onLoad({filter:/lotes\.js$/},a=>js(file(a.path,'utf8')+'\nfor(let i=lotes.length-1;i>=0;i--)if(lotes[i].id==="Levante")lotes.splice(i,1)\n'+(seis?'\nimport levante from '+JSON.stringify(local('Apoyo_levante.glb'))+'\nlotes.push({id:"LevanteEstudio",glb:levante,partes:[],sobre:[394,396]})\n':'')))
   b.onLoad({filter:/contornos\.json$/},a=>json([...read(a.path).filter(q=>q.id!=='Levante'),...(seis?pris:[])]))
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
