/** Compara los recorridos, las claves y los cuatro búferes del GLB con los
 * rangos anteriores. Los 17 primeros se verifican byte por byte.
 */
import fs from 'node:fs'
import {registerHooks,createRequire}from 'node:module'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {pathToFileURL}from 'node:url'
const archivo=s=>new URL(s,import.meta.url),web=archivo('../../../../../PrototipoWeb/figuras.js')
const antiguo=process.env.BASE||'/tmp/figurasCandidato.js',nuevo=process.env.FIGURAS||'/tmp/figurasRemiendo.js'
const rutaA=process.env.GLB_A?pathToFileURL(process.env.GLB_A+'/'):archivo('../../../GLB/')
const rutaB=process.env.GLB_B?pathToFileURL(process.env.GLB_B+'/'):archivo('GLB/')
const fuentes={antes:antiguo,despues:nuevo}
const T=createRequire(web)('three')
const h=registerHooks({load(url,ctx,next){
 for(const k in fuentes)if(url===web.href+'?'+k)return{format:'module',shortCircuit:true,source:fs.readFileSync(fuentes[k],'utf8')}
 return next(url,ctx)
}})
const A=(await import(web.href+'?antes')).mula(),B=(await import(web.href+'?despues')).mula()
h.deregister()
const sha=a=>createHash('sha256').update(fs.readFileSync(a)).digest('hex')
const r={antes:{},despues:{},datos:{},apoyos:{},ciclo:{},boca:{}}
const nombre='Rotura y cabos del remiendo',lomo='Lomo, cinchas, aparejo y esquila'
function glb(d,archivo,out){
 const f=new URL(archivo+'.glb',d),j=new URL(archivo+'.json',d)
 const b=fs.readFileSync(f),n=b.readUInt32LE(12),doc=JSON.parse(b.toString('utf8',20,20+n))
 const datos=doc.bufferViews.map(z=>b.subarray(28+n+z.byteOffset,28+n+z.byteOffset+z.byteLength))
 const vertices=doc.accessors[0].count,triangulos=doc.accessors[3].count/3
 const q=JSON.parse(fs.readFileSync(j))
 Object.assign(out,{glb:sha(f),ciclo:sha(j),vertices,triangulos,partes:q.partes.length,claves:q.cuadros.length})
 return {q,datos,doc,vertices,triangulos}
}
const a=glb(rutaA,'mula',r.antes),b=glb(rutaB,'mula',r.despues)
assert.equal(r.antes.glb,'0f9245fc4d8a071cea48512d9f0bfb9a1c28f490afd2c963d12df82a3c8cfec1')
assert.equal(r.antes.ciclo,'33a37d705408fcde99a3f2ce43abda3c24ed25c41f9b906898d350761f07a0d0')
assert.equal(r.despues.partes,18)
for(const [j,k]of ['posicion','normal','color','indices'].entries()){
 const base=a.datos[j],mayor=b.datos[j],cambio=mayor.subarray(base.length)
 assert(base.equals(mayor.subarray(0,base.length)))
 r.datos[k]={bytes_identicos:base.length,bytes_apendice:cambio.length}
 if(j===3){
  for(let i=0;i<cambio.length;i+=2){
   const ind=cambio.readUInt16LE(i)
   assert(ind>=a.vertices&&ind<b.vertices)
  }
 }else for(let i=0;i<cambio.length;i+=j===2?16:12){
  const v=[0,1,2].map(n=>cambio.readFloatLE(i+4*n))
  assert(v.every(Number.isFinite))
  if(j===1)assert(Math.abs(Math.hypot(...v)-1)<1e-5)
  if(j===2)assert(v.every(x=>x>=0&&x<=1))
 }
}
for(const k of ['fps','velocidad','duracion','anclajes'])assert.deepEqual(a.q[k],b.q[k])
assert.deepEqual(a.q.partes,b.q.partes.slice(0,-1))
assert.equal(b.q.partes.at(-1).nombre,nombre)
assert.equal(b.q.partes[0].nombre,lomo)
assert.deepEqual(b.q.partes.at(-1).base,b.q.partes[0].base)
assert.equal(b.q.partes.at(-1).inicio,a.vertices)
assert.equal(b.q.partes.at(-1).cantidad,b.vertices-a.vertices)
b.q.cuadros.forEach((q,i)=>{
 assert.deepEqual(q.slice(0,-1),a.q.cuadros[i])
 assert.deepEqual(q.at(-1),q[0])
})
const V=()=>new T.Vector3(),u=V(),v=V(),L=B.getObjectByName(lomo),R=B.getObjectByName(nombre)
assert(R.parent===L)
const g=R.geometry.attributes.position,origen=new T.Vector3(.353,1.130,.255)
let cerca=1
for(let i=0;i<R.geometry.index.count;i+=3){
 const tri=new T.Triangle(...[0,1,2].map(k=>V().fromBufferAttribute(g,R.geometry.index.getX(i+k))))
 assert(tri.getArea()>1e-10)
 cerca=Math.min(cerca,tri.closestPointToPoint(origen,u).distanceTo(origen))
}
r.boca={origen:origen.toArray(),separacion_m:cerca}
assert(cerca<1e-6)
const serie=b.q.cuadros.map(c=>new T.Matrix4().fromArray(c.at(-1)))
const pasos=serie.map((a,i)=>{
 let maximo=0
 const b=serie[(i+1)%serie.length]
 for(let j=0;j<g.count;j++){
  u.fromBufferAttribute(g,j);v.copy(u);maximo=Math.max(maximo,u.applyMatrix4(a).distanceTo(v.applyMatrix4(b)))
 }
 return maximo
})
r.ciclo={duracion:b.q.duracion,hz:b.q.fps,paso_maximo:Math.max(...pasos),paso_de_cierre:pasos.at(-1),
 proporcion:pasos.at(-1)/Math.max(...pasos),anclajes_iguales:a.q.anclajes.length}
assert(pasos.at(-1)<=Math.max(...pasos.slice(0,-1)))
function ensayar(o){
 const matrices=createHash('sha256'),topologia=createHash('sha256'),anclajes=createHash('sha256')
 let i=0,nodos=0,contactos=0,miembros=0
 const z=V()
 o.traverse(n=>{
  if(n.name===nombre)return
  nodos++
  if(n.isMesh){
   topologia.update(n.name)
   for(const a of [...Object.values(n.geometry.attributes),n.geometry.index])if(a)
    topologia.update(new Uint8Array(a.array.buffer,a.array.byteOffset,a.array.byteLength))
  }
 })
 for(const [v,xg,yg,ramal]of [[0,0,0,false],[1.32,.015,.075,false],[1.77,-.12,.025,true],[2.22,.06,-.055,true],[0,.12,.13,true]])
 for(const saco of [0,1,2,3]){
  const s={S1:saco&1?'mula':'corral',S2:saco&2?'mula':'corral'}
  const carga=Number(!!(saco&1))+Number(!!(saco&2))
  for(let j=0;j<90;j++){
   const t=++i/60,yaw=.6*Math.sin(2*t)
   o.rotation.y=-yaw
   o.position.set(i*.001,0,-j*v/60)
   o.userData.animate(t,v,carga,ramal,(x,z)=>x*xg-z*yg,s)
   o.updateMatrixWorld(true)
   o.traverse(n=>{
    if(n.name===nombre)return
    matrices.update(JSON.stringify([n.name,n.visible,n.matrixWorld.elements]));miembros++
   })
   for(const p of [o.userData.agarre,...o.userData.apoyos]){
    p.getWorldPosition(z)
    assert([z.x,z.y,z.z].every(Number.isFinite))
    anclajes.update(JSON.stringify([p.name,z.toArray(),p.userData.vuelo]))
    if((p.userData.vuelo??1)<=1e-6)contactos++
   }
   if(o===B)assert(R.matrixWorld.equals(L.matrixWorld))
  }
 }
 return {tics:i,nodos,matrices:miembros,contactos,geometria:topologia.digest('hex'),transformaciones:matrices.digest('hex'),agarre_y_apoyo:anclajes.digest('hex')}
}
r.apoyos.antes=ensayar(A);r.apoyos.despues=ensayar(B)
assert.deepEqual(r.apoyos.antes,r.apoyos.despues)
r.antes.figuras=sha(antiguo);r.despues.figuras=sha(nuevo)
fs.writeFileSync(archivo(process.env.SALIDA||'Control.json'),JSON.stringify(r,null,2)+'\n')
console.log(r.despues,r.ciclo,r.boca,r.apoyos.antes)
