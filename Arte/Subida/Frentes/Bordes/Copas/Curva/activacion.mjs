import {flight} from '../../../../../../PrototipoWeb/vuelo.js'
import {Scene} from '../../../../../../PrototipoWeb/node_modules/three/build/three.module.js'
import {readFileSync as file,writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const path=f=>new URL(f,import.meta.url),sha=f=>createHash('sha256').update(file(path(f))).digest('hex')
const s=new Scene(),activar=flight(s)
const {coches,copas,seto}=activar.capas
assert.equal(copas.children.length,12)
assert.equal(seto.children.length,1)
assert.ok(!copas.visible&&!coches.visible&&!seto.visible)
assert.equal(seto.parent,copas.parent)
const cambios=[]
for(const [a,b]of [[true,false],[false,true],[true,true],[false,false]]){
 activar(a,b)
 assert.equal(coches.visible,a);assert.equal(copas.visible,b);assert.equal(seto.visible,b)
 cambios.push({vehiculos:a,vegetacion:b,copas_2023:copas.visible,ramaje_2025:seto.visible})
}
const r=seto.children[0]
const lod=r.children.find(p=>p.isLOD),madera=r.children.find(p=>p.isMesh)
assert.equal(madera.geometry.index.count/3,5536)
const niveles=lod.levels.map(l=>{
 const g=l.object.children
 assert.equal(g.length,2)
 const [a,b]=g
 assert.ok(a.castShadow&&!b.castShadow)
 return {distancia_m:l.distance,ramillas:a.count+b.count,sombra:a.count,triangulos:5536+(a.count+b.count)*a.geometry.index.count/3}
})
assert.deepEqual(niveles.map(r=>r.triangulos),[18752,12200,9528])
const salida={vuelo:sha('../../../../../../PrototipoWeb/vuelo.js'),datos:sha('Ramaje.json'),modulo:sha('ramaje.js'),nombres:[seto.name,copas.name],copas:copas.children.length,cambios,niveles}
if(process.argv.includes('--guardar'))write(path('Activacion.json'),JSON.stringify(salida,null,2)+'\n')
console.log(salida)
