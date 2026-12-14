// Montaje local del banco A/B. No altera ficheros ni catálogo del prototipo.
import {fileURLToPath} from 'node:url'
import {dirname,resolve} from 'node:path'
import {readFileSync,mkdirSync} from 'node:fs'
import {inflateSync,zstdCompressSync} from 'node:zlib'
import {build} from '../../../PrototipoWeb/node_modules/esbuild/lib/main.js'
const raiz=dirname(fileURLToPath(import.meta.url))
const web=resolve(raiz,'../../../PrototipoWeb')
if(!process.argv[2])throw Error('Indica un directorio para el banco temporal')
const out=resolve(process.argv[2])
mkdirSync(out,{recursive:true})
const leer=n=>readFileSync(resolve(web,n),'utf8')
function tramo(s,a,b){
 const i=s.indexOf(a),j=s.indexOf(b,i+1)
 if(i<0||j<=i)throw new Error('Revisar el corte al principio de '+a)
 return s.slice(i,j)
}
await build({
 absWorkingDir:web,entryPoints:[resolve(raiz,'muestra.js')],outfile:resolve(out,'T02.js'),
 alias:{three:"three"}, // Resolver también los imports externos desde PrototipoWeb, incluso en un monorepo.
 nodePaths:[resolve(web,'node_modules')],bundle:true,target:'es2022',
 loader:{'.jpg':'dataurl','.html':'text'},minify:true,legalComments:'inline',
 plugins:[{name:'muestra',setup(b){
  b.onResolve({filter:/^piezas-t02$/},()=>({path:'piezas-t02',namespace:'banco'}))
  b.onLoad({filter:/.*/,namespace:'banco'},()=>{
   const p=leer('paisaje.js'),f=leer('firme.js')
   return {loader:'js',resolveDir:web,contents:[
    "import * as T from 'three'",
    "import {mojado,canto} from './humedad.js'",
    "import {parts,portico,feet,equipamiento} from './geo.js'",
    "import solar from '../Arte/Trigo/Solar/abierto.json' with {type:'json'}",
    tramo(p,'function contactMap()','function relief('),
    tramo(f,'function paño(tipo)','export function firmes('),
    'export {contactMap,paño,pavimento}'
   ].join('\n')}
  })
  b.onLoad({filter:/Vidrios\.json$/},o=>{
   const g=JSON.parse(readFileSync(o.path))
   const a=inflateSync(Buffer.from(g.textura,'base64'))
   g.zstd=zstdCompressSync(a).toString('base64')
   delete g.textura
   return {loader:'json',contents:JSON.stringify(g)}
  })
 }}]})
