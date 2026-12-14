/** Compara las poses para exportación sin función de terreno. */
import {registerHooks} from 'node:module'
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const archivo=s=>new URL(s,import.meta.url),web=archivo('../../../../PrototipoWeb/figuras.js')
const sello=x=>createHash('sha256').update(fs.readFileSync(x)).digest('hex')
const f={antes:archivo('../AN2/figuras.js.txt'),despues:process.env.FIGURAS||'/tmp/figurasCandidato.js'}
const h=registerHooks({load(url,ctx,next){
 for(const k in f)if(url===web.href+'?'+k)return {shortCircuit:true,format:'module',source:fs.readFileSync(f[k],'utf8')}
 return next(url,ctx)
}})
const r={antes:sello(f.antes),despues:sello(f.despues),hz:60,casos:{}}
for(const k in f){
 const {mula,objeto}=await import(web.href+'?'+k)
 for(const tipo of ['mula','oveja1']){
  const o=tipo==='mula'?mula():objeto(tipo)
  const g=createHash('sha256'),p=createHash('sha256')
  let tics=0,mallas=0,triangulos=0
  o.traverse(n=>{
   if(!n.isMesh)return
   mallas++
   g.update(n.name)
   const geo=n.geometry
   for(const [key,a]of Object.entries(geo.attributes)){
    g.update(key)
    g.update(new Uint8Array(a.array.buffer,a.array.byteOffset,a.array.byteLength))
   }
   if(geo.index)g.update(new Uint8Array(geo.index.array.buffer,geo.index.array.byteOffset,geo.index.array.byteLength))
   triangulos+=(geo.index?.count??geo.attributes.position.count)/3
  })
  for(const carga of [0,1,2])for(const v of [0,1.32,1.77,2.22])for(let i=0;i<75;i++){
   o.userData.animate(++tics/60,v,carga,i>24)
   o.updateMatrixWorld(true)
   o.traverse(n=>p.update(JSON.stringify([n.name,n.visible,n.matrixWorld.elements])))
  }
  const a=r.casos[tipo]??={}
  a[k]={tics,mallas,triangulos,geometria:g.digest('hex'),matrices:p.digest('hex')}
  if(k==='despues')assert.deepEqual(a.antes,a.despues)
 }
}
h.deregister()
fs.writeFileSync(archivo('Igualdad.json'),JSON.stringify(r,null,2)+'\n')
console.log(r.casos.mula.despues,r.casos.oveja1.despues)
