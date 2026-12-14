// Construcción independiente. No ejecuta catalogo.mjs ni escribe en la carpeta del juego.
import {fileURLToPath,pathToFileURL}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write,existsSync as existe,rmSync,mkdtempSync}from'node:fs'
import {createHash}from'node:crypto'
import {registerHooks}from'node:module'
import {tmpdir}from'node:os'
import {adaptarAnclajes}from'./anclajes.mjs'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const WEB=resolve(S,'../../PrototipoWeb'),SAL=process.env.RECTA_OUT||D
const fuente=k=>existe(resolve(SAL,k))?resolve(SAL,k):resolve(D,k)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const {build}=await import(resolve(WEB,'node_modules/esbuild/lib/main.js'))
const temporal=mkdtempSync(resolve(tmpdir(),'sepulveda-recta-'))
const compresor=resolve(WEB,'comprimir.mjs'),url=pathToFileURL(compresor).href
const hook=registerHooks({load(u,c,next){
 if(u!==url)return next(u,c)
 // Consumir, sin modificar, la caché preexistente. Las altas se limitan al directorio temporal.
 const old=read(compresor,'utf8')
 const source='const carpetaTemporal=new URL('+JSON.stringify(pathToFileURL(temporal+'/').href)+');\n'+old
 .replace('mkdirSync(cache,{recursive:true})','').replaceAll('if(!hit)writeFileSync(key,payload)','if(!hit)writeFileSync(new URL(basename(key.pathname),carpetaTemporal),payload)')
 if(source.includes('writeFileSync(key'))throw Error('Revisar el contrato del compresor')
 return {format:'module',source,shortCircuit:true}
}})
const {empaquetar,transformarCapa,vidrios,report}=await import(url)
hook.deregister()
const taller=leer(fuente('Taller.json')),perfil=leer(fuente('Perfil_recta.json'))
const {extremo,longitud_eje_m,direccion_ascendente,normal_positiva}=leer(resolve(S,'medicion_desembarco.json'))
const eje={extremo,longitud_eje_m,direccion_ascendente,normal_positiva}
const {sustituye,triangulos,vertices}=leer(fuente('Canto.json'))
const canto={sustituye,triangulos,vertices}
const nodos=leer(fuente('Apoyo_jardin.json')).banda.nodos
const c106=leer(resolve(S,'../Geometria/Opticas.json')).C106
const fuentes=leer(fuente('Trazos.json')).fuentes
const modelos=Object.entries(taller.alternativas)
let usos=0
let entrada='import {compas,superficie} from '+JSON.stringify(resolve(D,'compas.mjs'))+';\n'
for(const [id,q]of modelos){
 const f=fuente(q.modelo)
 if(sha(f)!==q.sha)throw Error('Cambió el modelo '+id)
 entrada+='import '+id+' from '+JSON.stringify(f)+';\n'
}
entrada+='const especiales={'+modelos.map(([id])=>id).join(',')+'};\n'
entrada+='const {eje,nodos,canto,c106,taller,modulos}='+JSON.stringify({eje,nodos,canto,c106,taller,modulos:perfil.modulos})+';\n'
entrada+=read(resolve(D,'visor.js'),'utf8')
try{
 const r=await build({
 absWorkingDir:WEB,
 plugins:[{name:'mallasRecta',setup(b){
  b.onLoad({filter:/(suelo2025|MDT05|Oclusion)\.json$/},a=>transformarCapa(a.path))
  b.onLoad({filter:/Vidrios\.json$/},a=>({loader:'json',contents:vidrios(a.path)}))
  b.onLoad({filter:/\.glb$/},a=>({loader:'base64',contents:empaquetar(a.path)}))
  b.onLoad({filter:/\/figuras\.js$/},a=>{usos++;return {loader:'js',contents:adaptarAnclajes(read(a.path,'utf8'))}})
  b.onLoad({filter:/\/materiales\.js$/},a=>a.path!==resolve(WEB,'materiales.js')?undefined:{loader:'js',contents:read(a.path,'utf8')+'\nexport {detail}'})
 }}],
 stdin:{contents:entrada,resolveDir:WEB,sourcefile:'visor.js',loader:'js'},
 bundle:true,minify:true,legalComments:'inline',loader:{'.jpg':'dataurl','.html':'text'},target:'es2022',write:false
 })
 if(usos!==1)throw Error('Lectura de anclajes inválida')
 const html=read(resolve(D,'mesa.html'),'utf8')
 .replace('<!--FOTOGRAFIAS-->',()=>Object.entries(fuentes).map(([id,f])=>`<a href="${f.ficha}" target="_blank" rel="noopener">${id} · ${f.autor} · ${f.fecha}</a>`).join(' &nbsp; '))
 .replace('<!--LICENCIAS-->',()=>['THREE','FZSTD'].map(k=>read(resolve(WEB,k+'-LICENSE.txt'),'utf8')).join('\n').replaceAll('&','&amp;').replaceAll('<','&lt;'))
 .replace('/*VISOR*/',()=>r.outputFiles[0].text.replaceAll('</script','<\\/script'))
 const ruta=resolve(SAL,'El_Salvador.html')
 write(ruta,html)
 console.log('HTML autónomo',ruta,Buffer.byteLength(html),sha(ruta),report.length,'GLB')
}finally{
 // El directorio es exclusivo de este proceso.
 rmSync(temporal,{recursive:true,force:true})
}

