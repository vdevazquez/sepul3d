// Coordenadas de la textura métrica, antes de la cuantización de posición a BOR1.
import assert from 'node:assert/strict'
import { readFileSync, writeFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { coordenada, crearMapas, esMuro } from '../../Arte/Geometria/Barbacana/Muro/paramento.js'
const cargar = ruta => JSON.parse(readFileSync(new URL(ruta,import.meta.url),'utf8'))
const cara = cargar('../../Arte/Nube/Borde.json')
const mapas = cargar('../../Arte/Geometria/Barbacana/Muro/Mapas.json')
const {color,altura}=crearMapas()
for (const [nombre,datos] of [['Color',color],['Altura',altura]])
  assert.equal(createHash('sha256').update(datos).digest('hex'),mapas.sin_compresion_RGBA8_desde_abajo[nombre])
const pared=cara.triangulos.filter(q=>esMuro(...q))
assert.equal(pared.length,324)
const indices=[...new Set(pared.flatMap(t=>t.slice(0,3)))].sort((a,b)=>a-b)
assert.equal(indices.length,186)
const filas=indices.map(id=>{
  const xyz=cara.vertices[id]
  const [u,v]=coordenada(...xyz)
  return [id,...xyz,u,1-v].join(' ')
})
const destino=new URL('./muro.txt',import.meta.url)
const tabla=filas.join('\n')+'\n'
if(process.argv.includes('--comprobar'))assert.equal(readFileSync(destino,'utf8'),tabla)
else writeFileSync(destino,tabla)
console.log('Barbacana, 186 vértices compartidos y 324 caras con el mapa continuo de Three.js.')
