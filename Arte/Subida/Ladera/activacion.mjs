// Se mantiene la capa de árboles de 2023 y se añaden las dos lecturas independientes de 2025.
import {flight} from '../../../PrototipoWeb/vuelo.js'
import {Scene} from '../../../PrototipoWeb/node_modules/three/build/three.module.js'
import {readFileSync as file,writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const path=f=>new URL(f,import.meta.url),sha=f=>createHash('sha256').update(file(path(f))).digest('hex')
const leer=f=>JSON.parse(file(path(f)))
const s=new Scene(),activar=flight(s)
const {coches,copas,seto}=activar.capas
assert.equal(copas.children.length,12)
assert.equal(seto.children.length,2)
assert.ok(!copas.visible&&!coches.visible&&!seto.visible)
assert.equal(seto.parent,copas.parent)
const cambios=[]
for(const [a,b]of [[true,false],[false,true],[true,true],[false,false]]){
 activar(a,b)
 assert.equal(coches.visible,a);assert.equal(copas.visible,b);assert.equal(seto.visible,b)
 cambios.push({vehiculos:a,vegetacion:b,copas_2023:copas.visible,ramaje_2025:seto.visible})
}
const r=seto.children.find(o=>o.name==='Ladera · siete sectores de copa')
assert(r)
const lod=r.children.find(p=>p.isLOD),madera=r.children.find(p=>p.isMesh)
const niveles=lod.levels.map(l=>{
 const g=l.object.children
 assert.equal(g.length,2)
 const [a,b]=g
 assert.ok(a.castShadow&&!b.castShadow)
 return {distancia_m:l.distance,ramillas:a.count+b.count,sombra:a.count,triangulos:madera.geometry.index.count/3+(a.count+b.count)*a.geometry.index.count/3}
})
assert.deepEqual(niveles.map(r=>r.triangulos),[59764,36364,27228])
const ref=leer('../Margen_ensayo.json')
const web='../../../PrototipoWeb/'
assert.equal(ref.mobiliario,'Ladera/prismas_ladera.json')
assert.equal(sha('prismas_ladera.json'),ref.sha_prismas)
assert.equal(sha('Alineacion.json'),ref.sha_control)
assert.equal(sha('../firme.json'),ref.sha_acabado)
assert.deepEqual(leer(web+'firme-subida.json'),leer('ES01_ladera.json'))
const contornos=leer(web+'contornos.json').filter(h=>h.id==='Margen')
assert.deepEqual(contornos,leer('prismas_ladera.json').map(h=>({...h,id:'Margen'})))
const salida={vuelo:sha(web+'vuelo.js'),datos:sha('Ramaje.json'),modulo:sha('ramaje.js'),nombres:seto.children.map(o=>o.name),copas:copas.children.length,cambios,niveles,margen:sha('../Margen_ensayo.glb'),prismas:contornos.length}
if(process.argv.includes('--guardar'))write(path('Activacion.json'),JSON.stringify(salida,null,2)+'\n')
console.log(salida)
