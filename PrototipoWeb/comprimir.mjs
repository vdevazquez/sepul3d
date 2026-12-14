import {zstdCompressSync,constants,inflateSync} from 'node:zlib'
import {decompress} from 'fzstd'
import {transponer} from './columnas.js'
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {basename} from 'node:path'
import {createHash} from 'node:crypto'
export const report=[]
const cache=new URL('./node_modules/.cache/sepulveda/',import.meta.url)
const nivel=17
const digest=src=>createHash('sha256').update(src).digest('hex')
const firma=digest(readFileSync(new URL('./columnas.js',import.meta.url)))
mkdirSync(cache,{recursive:true})
export function empaquetar(path){
 const src=readFileSync(path),sha256=digest(src)
 const key=new URL(sha256+'-'+firma+'-'+nivel+'.zst',cache)
 const hit=existsSync(key)
 const payload=hit?readFileSync(key):zstdCompressSync(transponer(src),{params:{[constants.ZSTD_c_compressionLevel]:nivel}})
 const restore=transponer(decompress(payload),true)
 if(Buffer.compare(restore,src)!==0)throw Error('Los datos de '+path+' cambiaron al recomponer el GLB')
 if(!hit)writeFileSync(key,payload)
 report.push({archivo:basename(path),original:src.length,comprimido:payload.length,algoritmo:'Zstandard '+nivel,sha256})
 return payload
}
export function vidrios(path){
 const r=JSON.parse(readFileSync(path))
 const bytes=inflateSync(Buffer.from(r.textura,'base64'))
 if(bytes.length!==2*r.columnas*r.filas*r.w*r.h)throw Error('Parrilla de reflexiones incompleta')
 const zip=zstdCompressSync(bytes,{params:{[constants.ZSTD_c_compressionLevel]:nivel}})
 if(Buffer.compare(decompress(zip),bytes))throw Error('Reflejo alterado')
 r.zstd=zip.toString('base64')
 delete r.textura
 return JSON.stringify(r)
}

import {recuperarCotas,recuperarOclusion} from './gradientes.js'
import {dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
export const capas=[]
export function transformarCapa(path){
 const src=readFileSync(path),sha256=digest(src),contenido=JSON.parse(src)
 const oclusion=path.endsWith('Oclusion.json'),info={}
 let lista,cuenta
 if(oclusion){
  // La iluminación es local a cada GLB. El lote inicial engloba hasta el
  // Figón. A partir de ahí, una edición de la villa no debe invalidar los
  // datos comprimidos de las fachadas que conservan sus muestras.
  const agregados=new Set(JSON.parse(readFileSync(new URL('../Arte/Villa/Exterior/Alzados.json',import.meta.url)))
    .map(q=>q.lote).filter(k=>k!=='Figon_ensayo'))
  const grupos=new Map([['Casco',[]]])
  const indices=[]
  for(const [clave,valor] of Object.entries(contenido)){
   const r=Buffer.from(valor,'base64')
   const lote=clave.split(' · ').at(-1)
   const k=agregados.has(lote)?lote:'Casco'
   if(!grupos.has(k))grupos.set(k,[])
   const a=grupos.get(k)
   indices.push([clave,r.byteLength,[...grupos.keys()].indexOf(k)]);a.push(r)
  }
  info.indices=indices;lista=Array.from(grupos.values(),a=>Buffer.concat(a))
  cuenta=lista.reduce((s,t)=>s+t.length,0)
 }else{
   const f=contenido.length,c=contenido[0].length,k=path.endsWith('MDT05.json')?1:100,n=c*f
   const bytes=new Uint8Array(2*n);cuenta=n;lista=[bytes]
   const altura=(y,x)=>x<0||y<0?0:Math.round(contenido[y][x]*k)
   for(let j=0,i=0;j<f;j++)for(let x=0;x<c;x++,i++){
    const v=altura(j,x)
    if(v/k!==contenido[j][x]||!Number.isInteger(v))throw Error('No se puede representar el valor exacto de la cota')
    const r=v-altura(j-1,x)-altura(j,x-1)+altura(j-1,x-1)
    if(r>32767||r< -32768)throw Error('Desnivel imprevisto en '+path)
    const q=(r<<1)^(r>>31)
    bytes[i]=q&255;bytes[i+n]=q>>8
   }
   Object.assign(info,{f,c,k})
 }
 let total=0
 const tramos=lista.map(bytes=>{
    const key=new URL('capa-'+digest(bytes)+'-'+nivel+'.zst',cache)
    const hit=existsSync(key),payload=hit?readFileSync(key):zstdCompressSync(bytes,{params:{[constants.ZSTD_c_compressionLevel]:nivel}})
    if(!hit)writeFileSync(key,payload)
    total+=payload.length
    return payload.toString('base64')
 })
 info.s=oclusion?tramos:tramos[0]
 const control=oclusion?recuperarOclusion:recuperarCotas
 if(JSON.stringify(control(info))!==JSON.stringify(contenido))throw Error('Capa distinta al recuperar '+path)
 capas.push({archivo:basename(path),original:src.length,comprimido:total,algoritmo:'Zstandard '+nivel,sha256,elementos:cuenta,control:digest(JSON.stringify(contenido))})
 const nombre=oclusion?'recuperarOclusion':'recuperarCotas'
 const firma="if(new URLSearchParams(location.search).has('verificar'))(window.controlesCapa??={})["+JSON.stringify(basename(path))+"]=capa;"
 return {loader:'js',contents:"import {"+nombre+"} from './gradientes.js';const capa="+nombre+"("+JSON.stringify(info)+");"+firma+"export default capa",resolveDir:dirname(fileURLToPath(import.meta.url))}
}
