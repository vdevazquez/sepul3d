import {readFileSync} from 'node:fs'
import {registerHooks} from 'node:module'
const web=new URL('../../../../../PrototipoWeb/figuras.js',import.meta.url)
const source=readFileSync(process.env.FIGURAS||'/tmp/figurasRemiendo.js','utf8')
registerHooks({load(url,ctx,next){
 if(url===web.href)return{format:'module',shortCircuit:true,source}
 return next(url,ctx)
}})
process.env.FIGURAS_GLB??=new URL('GLB/',import.meta.url).pathname
