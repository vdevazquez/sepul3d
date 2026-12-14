// Exportación del material visual J01. El recorte 3D se realiza sobre el terreno en Blender.
import * as T from '../../../PrototipoWeb/node_modules/three/build/three.module.js'
import {sueloJardin} from '../../Precision/Paso591/jardin.js'
import {writeFileSync,readFileSync} from 'node:fs'
import {deflateSync,crc32} from 'node:zlib'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
function be(n){const b=Buffer.alloc(4); b.writeUInt32BE(n);return b}
function chunk(k,b){const p=Buffer.concat([Buffer.from(k),b]);return Buffer.concat([be(b.length),p,be(crc32(p))])}
const geometria=({puntos,azimut})=>{
 const m=new T.BufferGeometry(),vertices=[],uv=[],a=azimut*Math.PI/180
 for(const [x,y]of puntos){
  vertices.push(x,0,-y)
  uv.push((x*Math.sin(a)+y*Math.cos(a))/1.86,(x*Math.cos(a)-y*Math.sin(a))/1.86)
 }
 m.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
 m.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 m.setIndex(T.ShapeUtils.triangulateShape(puntos.map(([x,y])=>new T.Vector2(x,y)),[]).flat())
 return m
}
const {material}=sueloJardin(T,geometria)
const {image:{width,height,data:color}}=material.map
const {image:{data:altura}}=material.bumpMap
if(width!==256||height!==256||material.map.flipY||material.bumpMap.flipY||material.map.colorSpace!==T.SRGBColorSpace)throw Error('Cambió la proyección de J01')

function img(d,c){
 const header=Buffer.concat([be(width),be(height),Buffer.from([8,c===3?2:0,0,0,0])])
 const data=Buffer.alloc((width*c+1)*height)
 let t=0
 for(let j=height-1;j>=0;j--){
  t++
  for(let i=0;i<width;i++)for(let a=0;a<c;a++)data[t++]=d[4*(j*width+i)+a]
 }
 return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),chunk('IDAT',deflateSync(data)),chunk('IEND',Buffer.alloc(0))])
}
function hash(d){return createHash('sha256').update(d).digest('hex')}
const salida={w:width,h:height,altura_m:material.bumpScale,rugosidad_uniforme:material.roughness,modulo_m:1.86,fuentes:{},
 origen:'jardin.js del prototipo. Muestras procedurales de cubierta vegetal, sin levantar especies ni acabado.',
 proyeccion:'UV en el plano normal por cada cara abrupta, azimut de la zona en las demás. PNG con origen arriba y motor con muestras desde abajo.'}
for(const [k,d,c]of[['Color',color,3],['Altura',altura,1]]){
 const archivo=img(d,c)
 writeFileSync(k+'.png',archivo)
 salida[k.toLowerCase()]=hash(archivo)
}
for(const k of ['jardin.js','J01.json'])salida.fuentes[k]=hash(readFileSync('../../Precision/Paso591/'+k))
writeFileSync('Texturas.json',JSON.stringify(salida,null,2)+'\n')
console.log(salida)
