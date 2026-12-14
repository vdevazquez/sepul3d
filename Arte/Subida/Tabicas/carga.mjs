import{registerHooks}from'node:module'
import{pathToFileURL,fileURLToPath}from'node:url'
import{resolve}from'node:path'
import{web}from'./variante.mjs'
import{sustituir}from'./fisica.mjs'
const paths=['borde.js','figuras.js','pisadas.js','sombraContacto.js'].map(k=>pathToFileURL(resolve(web,k)).href)
registerHooks({load(path,ctx,next){
 const out=next(path,ctx)
 if(!paths.includes(path))return out
 return{...out,source:sustituir(fileURLToPath(path),Buffer.from(out.source).toString('utf8'),process.env.APOYO||'completo')}
}})
