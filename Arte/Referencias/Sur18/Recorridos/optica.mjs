// Cámara y volumen animado de la cabeza en la postura que consume el prototipo.
import {join,resolve}from'node:path'
import {pathToFileURL}from'node:url'
import {writeFileSync as guardar}from'node:fs'
import {gzipSync}from'node:zlib'
const n=x=>Math.round(x*1e7)/1e7
export async function observatorio(Web,C){
 const modulo=p=>import(pathToFileURL(resolve(Web,p)))
 const [{persona},{pisadas,situar},T]=await Promise.all([modulo('figuras.js'),modulo('pisadas.js'),modulo('node_modules/three/build/three.module.js')])
 const rango=new T.PerspectiveCamera(C.fovVertical,1,.052,740)
 const matriz=new T.Matrix4(),local=new T.Vector3(),v=new T.Vector3(),centro=new T.Vector3()
 const datos=[]
 let elvira,cabeza,pasos,esquinas
 function nuevo(w){
   elvira??=persona('elvira')
   cabeza=elvira.getObjectByName('Cabeza y tocado')
   cabeza.geometry.computeBoundingBox()
   const caja=cabeza.geometry.boundingBox
   esquinas=[]
   for(const x of [caja.min.x,caja.max.x])for(const y of [caja.min.y,caja.max.y])for(const z of [caja.min.z,caja.max.z])esquinas.push(new T.Vector3(x,y,z))
   caja.getCenter(centro)
   pasos=pisadas({elvira})
   // El ensayo se limita al recorrido sin animales en esta galería.
   if(w.data.s.ramal||Math.hypot(w.data.p[0]-w.data.m[0],w.data.p[1]-w.data.m[1])<=44)throw Error('Mula próxima en la toma')
 }
 function paso(w){pasos.avanzar(w)}
 function mirar(f,w){
  if(w.data.t===0){
    const suelo=situar(elvira,w.data.p,w.data.a)
    elvira.userData.animate(w.data.t,w.speed,0,w.data.s.ramal,suelo)
  }
  if(f.shoulder){datos.push([0,0,0,0,0,0,0,0,0,0,0]);return}
  elvira.updateMatrixWorld(true)
  rango.position.set(f.position[0],f.z,-f.position[1])
  rango.rotation.set(-f.pitch,-f.yaw,0,'YXZ')
  rango.updateMatrixWorld()
  matriz.multiplyMatrices(rango.matrixWorldInverse,cabeza.matrixWorld)
  let min=Infinity,max=-Infinity,xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity
  for(const a of esquinas){
    v.copy(a).applyMatrix4(matriz)
    const z=-v.z
    min=Math.min(min,z);max=Math.max(max,z)
    v.applyMatrix4(rango.projectionMatrix)
    xmin=Math.min(xmin,v.x);xmax=Math.max(xmax,v.x)
    ymin=Math.min(ymin,v.y);ymax=Math.max(ymax,v.y)
  }
  local.copy(centro).applyMatrix4(matriz)
  const d=-local.z
  local.applyMatrix4(rango.projectionMatrix)
  let exacto=0
  if(min<=.052){
    const attrs=cabeza.geometry.attributes.position
    for(let i=0;i<attrs.count;i++){
      v.fromBufferAttribute(attrs,i).applyMatrix4(matriz)
      if(-v.z<=.052)exacto++
    }
  }
  datos.push([f.presencia,min,max,xmin,xmax,ymin,ymax,local.x,local.y,d,exacto].map(n))
 }
 function finalizar(ruta){
   guardar(ruta+'_cabeza.gz',gzipSync(JSON.stringify(datos),{level:2}))
 }
 return {nuevo,paso,mirar,finalizar}
}
