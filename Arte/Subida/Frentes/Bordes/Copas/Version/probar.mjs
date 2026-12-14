// Monta exclusivamente en memoria una copia de lectura. Sin modificar el catálogo ni el HTML compartidos.
import {readFileSync as file} from 'node:fs'
import {inflateSync,zstdCompressSync,constants} from 'node:zlib'
import {fileURLToPath} from 'node:url'
import {basename,join,relative,resolve} from 'node:path'
import {build} from '../../../../../../PrototipoWeb/node_modules/esbuild/lib/main.js'
import {transponer} from '../../../../../../PrototipoWeb/columnas.js'
const aqui=fileURLToPath(new URL('.',import.meta.url)),web=resolve(aqui,'../../../../../../PrototipoWeb')
const casco=resolve(process.argv[2]||join(aqui,'../../../../../Geometria/Techos'))
const read=p=>JSON.parse(file(p)),local=p=>join(aqui,p),cwd=p=>join(web,p)
const base=read(join(casco,'partes.json'))
if(base.includes(507))throw Error('Proporcionar el conjunto Casco sin la parte 0507')
const originales=file(cwd('lotes.js'),'utf8'),existente=read(cwd('contornos.json'))
const extras=['Cierre'],contornos=existente.filter(q=>!extras.includes(q.id))
let lotes=originales
for(const id of extras){
 const prefijo=local('../../'+id+'_estudio')
 const manifiesto=read(prefijo+'.json')
 if(!originales.includes('id:"'+id+'"')){
  lotes='import '+id+' from '+JSON.stringify(relative(web,prefijo+'.glb'))+'\n'+lotes+
   '\nlotes.push({id:'+JSON.stringify(id)+',glb:'+id+',partes:'+JSON.stringify(manifiesto.sustituye_visual)+',sobre:[]})\n'
 }
 contornos.push(...read(local('../../'+manifiesto.mobiliario)).map(q=>({...q,id})))
}
const activo=file(cwd('vuelo.js'),'utf8')
const nativo=activo
 .replace(/^import\s*\{\s*copasCierre\s*\}[^\n]*\n/m,'')
 .replace(/copasCierre\(\s*T\s*,\s*(?:copas|seto)\s*,\s*hoja\s*,\s*hojas\s*,\s*Pieza\s*,\s*corteza\s*\)\s*;?/,'')
if(nativo.includes('copasCierre'))throw Error('Revisar el montaje nativo de Curva')
const clave='const hoja=superficieHojas(),ruedas=[];'
if(!nativo.includes(clave))throw Error('Cambió vuelo.js')
const grupo=process.env.COPAS==='Curva'?'Curva':'Version'
const vuelo=grupo==='Curva'&&activo.includes('copasCierre(T,seto,')?activo:'import {copasCierre} from "../Arte/Subida/Frentes/Bordes/Copas/'+grupo+'/ramaje.js"\n'+nativo.replace(clave,clave+'copasCierre(T,copas,hoja,hojas,Pieza,corteza);')
const comprimir=src=>zstdCompressSync(src,{params:{[constants.ZSTD_c_compressionLevel]:4}})
const json=d=>({loader:'json',contents:JSON.stringify(d)})
const out=await build({absWorkingDir:web,entryPoints:['juego.js'],nodePaths:[join(web,'node_modules')],bundle:true,minify:true,write:false,target:'es2022',
 loader:{'.jpg':'dataurl','.html':'text'},plugins:[{name:'prueba-local',setup(b){
 b.onLoad({filter:/vuelo\.js$/},()=>({loader:'js',contents:vuelo,resolveDir:web}))
 b.onLoad({filter:/lotes\.js$/},()=>({loader:'js',contents:lotes,resolveDir:web}))
 b.onLoad({filter:/contornos\.json$/},()=>json(contornos))
 b.onLoad({filter:/Techos\/partes\.json$/},()=>json(base))
 b.onLoad({filter:/Oclusion\.json$/},args=>json({...read(args.path),...read(local('../../Oclusion_estudios.json'))}))
 b.onLoad({filter:/Vidrios\.json$/},args=>{
   const d=read(args.path)
   d.zstd=comprimir(inflateSync(Buffer.from(d.textura,'base64'))).toString('base64')
   delete d.textura;return json(d)
 })
 b.onLoad({filter:/\.glb$/},args=>{
  const p=basename(args.path)==='Casco_2025.glb'?join(casco,'Casco_2025.glb'):args.path
  return {loader:'base64',contents:comprimir(transponer(file(p)))}
 })
 }}]})
const html=file(cwd('plantilla.html'),'utf8').replace('/*JUEGO*/',()=>out.outputFiles[0].text.replaceAll('</script','<\\/script'))
process.stdout.write(html)
