// Comparación independiente con Three.js. Los rayos descendentes parten 130 m
// por encima del plano de origen local de la villa y actúan sobre ambas caras.
import {createRequire}from'node:module'
import {resolve}from'node:path'
import {writeFileSync,readFileSync}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
import {datos,sitio,web}from'./variante.mjs'
import {superficieTabicas}from'./tabicas.js'
const T=createRequire(resolve(web,'package.json'))('three')
const visual=superficieTabicas(datos,true)
const inactiva=superficieTabicas(datos,false)
const v=datos.vertices.map(p=>new T.Vector3(...p.map(Math.fround)))
const f=datos.triangulos.map(([i,j,k,t])=>[v[i],v[j],v[k],t])
const rayo=new T.Ray(new T.Vector3(),new T.Vector3(0,0,-1))
const hit=new T.Vector3()
const aristas=new Map()
for(const [a,b,c,t]of f)if(t===1){
 for(const v of [a,b,c]){
  const id=[v.x,v.y].join(',')
  const u=aristas.get(id)
  if(!u)aristas.set(id,[v.x,v.y,v.z,v.z])
  else{u[2]=Math.min(u[2],v.z);u[3]=Math.max(u[3],v.z)}
 }
}
function prueba(x,y){
 rayo.origin.set(x,y,130)
 let z=-Infinity
 for(const [a,b,c]of f){
  const q=rayo.intersectTriangle(a,b,c,false,hit)
  if(q)z=Math.max(q.z,z)
 }
 const h=visual(x,y),ausente=inactiva(x,y)
 assert.equal(ausente,undefined)
 const visible=z!==-Infinity
 if(!visible&&h===undefined)return null
 assert.ok(visible&&Number.isFinite(h),[x,y,h,z].join())
 const dif=Math.abs(h-z)
 assert.ok(dif<.000001,[x,y,h,z,dif].join())
 return dif
}
function resumen(r){
 const ok=r.filter(h=>h!==null)
 return {n:r.length,comunes:ok.length,sin_suelo:r.length-ok.length,error_maximo_m:Math.max(...ok)}
}
const centros=[],bordes=[],contiguos=[],periferia=[]
for(const [a,b,c,t]of f)if(t===0)centros.push(prueba((a.x+b.x+c.x)/3,(a.y+b.y+c.y)/3))
for(const [x,y,z,h]of aristas.values()){
 bordes.push(prueba(x,y))
 assert(Math.abs(visual(x,y)-h)<1e-7)
 for(const ds of [-.003,+.003])contiguos.push(prueba(x-.90942*ds,y+.41589*ds))
}
for(let i=0;i<64;i++)for(let j=0;j<17;j++)periferia.push(prueba(-57+i*.19,29+j*.69))
const sha=f=>createHash('sha256').update(readFileSync(resolve(sitio,f))).digest('hex')
const out={three:T.REVISION,sha256:{malla:sha('Visible.json'),modulo:sha('tabicas.js')},metodo:'THREE.Ray.intersectTriangle. Rayo vertical desde Z 130 sobre cada cara de la malla en Float32. En cantos se elige la mayor altura. Un segundo interpolador desactivado debe devolver undefined en todos los controles.',
 centros:resumen(centros),bordes:resumen(bordes),lados_a_3mm:resumen(contiguos),entorno:resumen(periferia)}
console.log(out)
writeFileSync(resolve(sitio,'Rayos.json'),JSON.stringify(out,null,1)+'\n')
