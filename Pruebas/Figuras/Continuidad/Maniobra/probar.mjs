// Intercambia los módulos de una variante en memoria sin escribir en el árbol del juego.
import {registerHooks}from'node:module'
import {readFileSync}from'node:fs'
const base=new URL('../../../../PrototipoWeb/',import.meta.url)
const parches={}
const g=new URL("geo.js",base)
parches[g.href]=readFileSync(g,"utf8")+"\nexport const carasEn=p=>cells.get(cell(p))||[]\n"
for(const key of ['RAMAL','ESCENA','FIGURAS','CONTACTOMULA']){
 const ruta=process.env[key]
 if(!ruta)continue
 const m=key==='CONTACTOMULA'?'contactoMula':key.toLowerCase()
 parches[new URL(m+'.js',base).href]=readFileSync(ruta,'utf8')
}
registerHooks({load(url,ctx,next){
 if(Object.hasOwn(parches,url))return{format:'module',source:parches[url],shortCircuit:true}
 return next(url,ctx)
}})
await import(process.env.DEMORAS?'./retomar.mjs':'./medir.mjs')
