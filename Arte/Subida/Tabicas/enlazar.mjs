import {registerHooks} from 'node:module'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {web,insertar} from './variante.mjs'
registerHooks({load(path,ctx,next){
 const q=next(path,ctx)
 if(path!==pathToFileURL(resolve(web,'borde.js')).href)return q
 return {...q,source:insertar(Buffer.from(q.source).toString('utf8'),process.env.CAPA||'visible')}
}})
