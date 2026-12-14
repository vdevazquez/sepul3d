// Cotejo del color procedural de J01. No necesita WebGL ni red. Se capturan
// los dos DataTexture sin calcular una segunda geometría de jardín.
import {strict as assert} from 'node:assert'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {sueloJardin} from '../../Arte/Precision/Paso591/jardin.js'
const ruta=s=>new URL(s,import.meta.url)
const meta=JSON.parse(readFileSync(ruta('Mantillo.json'),'utf8'))
const sha=d=>createHash('sha256').update(d).digest('hex')
const T={
  Vector3: class {},Float32BufferAttribute:class {},
  DataTexture:class {constructor(imagen){this.pix=imagen}},
  MeshStandardMaterial:class {constructor(q){Object.assign(this,q)}},
  Mesh:class {constructor(_,material){this.material=material;this.userData={}}}
}
const contorno=()=>({toNonIndexed:()=>({attributes:{position:{count:0}},setAttribute(){}}),dispose(){}})
const {material:m}=sueloJardin(T,contorno)
const rgb=m.map.pix.filter((_,i)=>i%4!==3)
const h=m.bumpMap.pix.filter((_,i)=>i%4===0)
assert.equal(rgb.length,256*256*3)
assert.equal(h.length,256*256)
assert.equal(sha(rgb),meta.color_rgb8)
assert.equal(sha(h),meta.altura_g8)
assert.equal(m.bumpScale,meta.relieve_m)
assert.equal(m.roughness,meta.rugosidad)
assert.equal(m.vertexColors,true)
console.log('J01 · las 65.536 muestras RGB y de altura coinciden con el material web del jardín.')
