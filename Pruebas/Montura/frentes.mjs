// Lee los mismos GLB que usa el escenario. No escribe en el catálogo web.
import {readFileSync} from 'node:fs'
import {basename} from 'node:path'
import {T,V} from '../../Arte/Montura/taller.mjs'
import {Arquitectura,Calles,PERFIL,pasoLab,situar,galiboPuerta} from '../../Arte/Montura/calles.mjs'
import {fileURLToPath} from 'node:url'
export function leer(ruta){
 const d=readFileSync(ruta)
 if(d.readUInt32LE(0)!==0x46546c67||d.readUInt32LE(4)!==2)throw Error('Se requiere GLB 2.0')
 const fin=20+d.readUInt32LE(12)
 const j=JSON.parse(d.subarray(20,fin).toString('utf8'))
 const inicio=d.byteOffset+fin+8
 function atributo(i){
  const a=j.accessors[i],b=j.bufferViews[a.bufferView]
  if(b.byteStride||a.sparse)throw Error('Accesor entrelazado')
  const tipo={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
  const n={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[a.type]
  return new tipo(d.buffer,inicio+(b.byteOffset??0)+(a.byteOffset??0),a.count*n)
 }
 return {d,j,atributo}
}
export function catalogo(){
 if(process.env.MALLAS==='pagina'){
  const {modelos}=JSON.parse(readFileSync(new URL('Fuentes_web.json',import.meta.url)))
  const {edificios}=JSON.parse(readFileSync(new URL('Recorrido.json',import.meta.url)))
  const orden=new Map(edificios.map((modelo,i)=>[modelo.archivo,i]))
  return modelos.sort((a,b)=>(orden.get(a.nombre)??1000)-(orden.get(b.nombre)??1000)).map(modelo=>new URL('tmp/mallas/'+modelo.nombre,import.meta.url))
 }
 const urls=[]
 for(const archivo of ['modelos.js','lotes.js']){
  const ruta=new URL('../../PrototipoWeb/'+archivo,import.meta.url)
  for(const m of readFileSync(ruta,'utf8').matchAll(/from\s+['"]([^'"]+\.glb)['"]/g))urls.push(new URL(m[1],ruta))
 }
 return urls
}
export function edificios(){
 const r=new Arquitectura()
 for(const ruta of catalogo()){
  const {j,atributo}=leer(ruta)
  for(const n of j.nodes){
   if(n.rotation||n.scale||n.children||n.matrix)throw Error('Matriz no prevista en '+ruta.pathname)
   const m=new T.Matrix4().makeTranslation(...(n.translation||[0,0,0]))
   for(const t of j.meshes[n.mesh].primitives){
    r.agregar(basename(ruta.pathname),atributo(t.attributes.POSITION),atributo(t.indices),m)
   }
  }
 }
 return r
}
if(process.argv[1]===fileURLToPath(import.meta.url)){
 const f=edificios(),calles=new Calles(f)
 console.log('Fuentes',f.modelos.size,'caras',f.originales,'indexadas',f.caras,'gálibo',galiboPuerta)
 for(const perfil of Object.values(PERFIL)){
  let antes=''
  console.log(perfil.nombre)
  for(let m=.25;m<pasoLab.length;m+=.125){
   const r=situar(m),h=calles.consulta(r,perfil)
   const id=h?h.tipo+' '+(h.pieza??''):'libre'
   if(id!==antes)console.log(m,id)
   antes=id
  }
 }
}
