// Hornea los siete momentos de espera al importar la rama 09. El origen
// está en el terreno bajo el centro de cada residente, mirando a -Z.
import{partida,personaFila,formar,T,f,tmp}from'./fuente.mjs'
import{registerHooks}from'node:module'
import{readFileSync,mkdirSync,writeFileSync}from'node:fs'
import{createHash}from'node:crypto'
import assert from'node:assert/strict'
const sha=b=>createHash('sha256').update(b).digest('hex')
const destino=tmp('GLB/')
mkdirSync(destino,{recursive:true})
process.env.FIGURAS_GLB=destino.href
const exportador=f('../Pruebas/Figuras/exportar.mjs')
registerHooks({load(url,ctx,next){
 if(url===exportador.href){
  return{source:readFileSync(exportador,'utf8')+'\nexport {grabar}',format:'module',shortCircuit:true}
 }
 return next(url,ctx)
}})
const {grabar,recorrerFigura}=await import(exportador)
const w=partida()
const salida={tiempo:w.data.t,figuras:sha(readFileSync(f('figuras.js'))),
 marco:'Metros, Y vertical, -Z frente. El rumbo se expresa en grados de Norte a Este.',
 calle:'Personajes ficticios y apoyos para las posiciones nominales del puesto de Inés, rama 09',
 integrantes:[]}
const punto=new T.Vector3()
for(let i=0;i<7;i++){
 const id='fila'+i,o=personaFila(i)
 formar(o,i,w)()
 const rumbo=-o.rotation.y*180/Math.PI
 const origen=o.position.toArray(),pt=w.pos[id]
 assert(Math.hypot(pt[0]-(25.65-.82*i),pt[1]-(-37.4-.39*i))<1e-5)
 const local={id,este:pt[0],norte:pt[1],z:origen[1],rumbo,
  desviorad:rumbo*Math.PI/180-Math.atan2((i?w.pos['fila'+(i-1)]:w.pos.ines)[0]-pt[0],
                                       (i?w.pos['fila'+(i-1)]:w.pos.ines)[1]-pt[1])}
 o.position.set(0,0,0)
 o.rotation.set(0,0,0)
 o.updateMatrixWorld(true)
 grabar(id,o)
 const raw=readFileSync(new URL(id+'.glb',destino)),fin=20+raw.readUInt32LE(12)
 const glb=JSON.parse(raw.toString('utf8',20,fin))
 const v=glb.accessors[0].count
 assert.equal(glb.nodes.length,1);assert.equal(glb.meshes.length,1)
 const atributo=(i,Tipo=Float32Array)=>{
  const v=glb.bufferViews[glb.accessors[i].bufferView]
  return new Tipo(raw.buffer,raw.byteOffset+fin+8+v.byteOffset,v.byteLength/Tipo.BYTES_PER_ELEMENT)
 }
 const p=atributo(0),n=atributo(1),c=atributo(2),index=atributo(3,Uint16Array)
 let base=0,j=0
 const tramos=[]
 recorrerFigura(o,q=>{
  const {position:a}=q.geometry.attributes
  tramos.push({nombre:q.name,inicio:base,cantidad:a.count})
  for(let t=0;t<a.count;t++){
   punto.fromBufferAttribute(a,t).applyMatrix4(q.matrixWorld)
   const i=(t+base)*3
   assert.equal(Math.fround(punto.x),p[i])
   assert.equal(Math.fround(punto.y),p[i+1])
   assert.equal(Math.fround(punto.z),p[i+2])
   assert(Math.abs(Math.hypot(n[i],n[i+1],n[i+2])-1)<2e-6)
  }
  for(const k of q.geometry.index.array)assert.equal(index[j++],k+base)
  base+=a.count
 })
 assert(c.every(v=>v>=0&&v<=1));assert.equal(base,v);assert.equal(j,index.length)
 salida.integrantes.push({...local,tramos,vertices:v,caras:j/3,sha256:sha(raw),bytes:raw.length})
}
writeFileSync(new URL('Fila.json',destino),JSON.stringify(salida,null,2)+'\n')
