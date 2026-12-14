// Coste CPU del recorte y de la escritura de atributos, sin render ni texturas.
import {montar,piezas,liberar,archivos,T} from './mallas.mjs'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {performance} from 'node:perf_hooks'
import {cpus} from 'node:os'
const u=k=>new URL(k,import.meta.url)
const sha=k=>createHash('sha256').update(readFileSync(u(k))).digest('hex')
const r=x=>+x.toFixed(4)
const mediana=t=>t.slice().sort((a,b)=>a-b).slice(t.length/2-1,t.length/2+1).reduce((a,b)=>(a+b)*.5)
const media=t=>t.reduce((a,b)=>a+b,0)/t.length
const recursos=['tramado.js','Referencia.js.txt','mallas.mjs','medir.mjs','borde.mjs','tiempos.mjs','../banda.js',
 '../../../../PrototipoWeb/mezcla.js','../../../../PrototipoWeb/borde.js','../../../../PrototipoWeb/geo.js',
 '../../../Subida/Frentes/Bordes/Pavimento/canaleta.js','../../Paso591/jardin.js',...archivos]
const salida={metodo:'CPU en un proceso Node. Recorte y creación de atributos, sin imagen, GPU ni texturas. Orden alterno, dos tandas de calentamiento y ocho medidas por lote. El coste de byte muestra todos los atributos de cada geometría final, con tratamiento de canal, alpha, jardín y UV cuando procede.',
 cpu:cpus()[0].model,node:process.version,three:T.REVISION,fuentes:Object.fromEntries(recursos.map(k=>[k,sha(k)]))}
const casos=[0,1].map(i=>piezas.map(t=>{
 const g=montar(t,i)
 let bytes=g.index?.array.byteLength||0
 for(const a of Object.values(g.attributes))bytes+=a.array.byteLength
 const registro={id:t.id,bytes,triangulos:(g.index?.count||g.attributes.position.count)/3,vertices:g.attributes.position.count,ms:[]}
 liberar(g);return registro
}))
const todos=[[],[]]
for(let n=0;n<10;n++)for(const i of n%2?[1,0]:[0,1]){
 global.gc?.()
 const t0=performance.now()
 for(let k=0;k<piezas.length;k++){
  const a=performance.now(),g=montar(piezas[k],i,false),d=performance.now()-a
  liberar(g)
  if(n>=2)casos[i][k].ms.push(r(d))
 }
 if(n>=2)todos[i].push(r(performance.now()-t0))
}
for(const i of [0,1]){
 const lotes=casos[i]
 for(const k of lotes){k.mediana=r(mediana(k.ms));k.media=r(media(k.ms))}
 const sumar=k=>lotes.reduce((s,r)=>s+r[k],0)
 const totales={bytes:sumar('bytes'),triangulos:sumar('triangulos'),vertices:sumar('vertices'),ms:todos[i],mediana:r(mediana(todos[i])),media:r(media(todos[i]))}
 console.log(i,totales)
 salida[i===0?'referencia':'ensayo']={totales,lotes}
}
if(process.argv.includes('--guardar'))writeFileSync(u('Tiempos.json'),JSON.stringify(salida,null,1)+'\n')
