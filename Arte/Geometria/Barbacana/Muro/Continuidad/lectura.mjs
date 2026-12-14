// Prueba del tratamiento de dos glTF usando la misma versión local de Three que el visor.
// No se compila ni se ejecuta el juego.
import * as T from '../../../../../PrototipoWeb/node_modules/three/build/three.module.js'
import {GLTFLoader} from '../../../../../PrototipoWeb/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {ancho,fondo,cota,relieve,materialMuro,sobreMuro} from '../paramento.js'
import perfil from '../Perfil.json' with {type:'json'}
import meta from '../Mapas.json' with {type:'json'}
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const sha=x=>createHash('sha256').update(x).digest('hex')
const mat=materialMuro(T)
const fila={}
if(sha(mat.map.image.data)!==meta.sin_compresion_RGBA8_desde_abajo.Color||sha(mat.bumpMap.image.data)!==meta.sin_compresion_RGBA8_desde_abajo.Altura)throw Error('Mapas diferentes')
const loader=new GLTFLoader()
for(const [tag,ruta]of [['Remate','../../../Remate_ensayo.glb'],['Merlones','../../../../Precision/Merlones_ensayo.glb'],['Barbacana','../../../Barbacana_ensayo.glb']]){
 const b=readFileSync(ruta)
 const glb=await new Promise((resolve,reject)=>loader.parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'',resolve,reject))
 glb.scene.updateMatrixWorld()
 let n=0,m=0,k=0,error=0,coordenada=0
 glb.scene.traverse(o=>{
  if(!o.isMesh)return
  m++
  if(!sobreMuro(T,o.material))return
  n++
  for(const [q,ref]of [[o.material.map,mat.map],[o.material.bumpMap,mat.bumpMap]]){
   if(q.source!==ref.source || q.flipY!==false || q.wrapS!==T.RepeatWrapping || q.wrapT!==T.RepeatWrapping)throw Error('Reutilización o coordenadas')
   q.updateMatrix()
  }
  const {uv,position,normal}=o.geometry.attributes
  const C=new T.Vector2(),p=new T.Vector3()
  for(let i=0;i<uv.count;i++){
   const u=uv.getX(i),v=uv.getY(i)
   C.set(u,v).applyMatrix3(o.material.map.matrix)
   error=Math.max(error,Math.abs(C.x-u/ancho)*2048,Math.abs(C.y-(1-v-cota)/fondo)*1024)
   if(Math.abs(normal.getY(i))>.49)continue
   const dot=normal.getX(i)*(-perfil.T[1])-normal.getZ(i)*perfil.T[0]
   if(Math.abs(dot)<=.50)continue
   p.fromBufferAttribute(position,i).applyMatrix4(o.matrixWorld)
   k++
   coordenada=Math.max(coordenada,Math.abs((p.x-perfil.O[0])*perfil.T[0]+(-p.z-perfil.O[1])*perfil.T[1]-u),Math.abs(p.y-(1-v)))
  }
 })
 if(n!==(tag==='Barbacana'?0:1)||error>.0001||coordenada>.00002)throw Error([tag,n,error,coordenada].join(','))
 fila[tag]={sha256_glb:sha(b),primitivas:m,tratadas:n,vertices_frontales:k,error_transformacion_px:error,error_metrico_mm:coordenada*1000}
}
const informe={three:T.REVISION,lectura:'GLTFLoader y matriz de UV de Three. Sin sombreado ni lectura de pantalla.',sha256_paramento:sha(readFileSync('../paramento.js')),relieve_m:relieve,lotes:fila}
writeFileSync('Lectura.json',JSON.stringify(informe,null,2)+'\n')
console.log(informe)
