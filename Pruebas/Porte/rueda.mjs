// Codifica vértices antes de retirar la ropa. Las consultas de distancia
// son independientes de los rayos que determinan la posición de las manos.
import {caso,montar,V} from './mesa.mjs'
import {writeFileSync,readFileSync} from 'node:fs'
import {once} from 'node:events'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const hz=240,actual=!process.argv.includes("--sin-contrapeso"),acta={hz,actual,medidas:[],archivos:{}}
for(const k of ['figuras','vestuario','porte','locomocion']){
 const datos=readFileSync(new URL('../../PrototipoWeb/'+k+'.js',import.meta.url))
 acta.archivos[k]=createHash('sha256').update(datos).digest('hex')
}
const datos=async a=>{if(!process.stdout.write(Buffer.from(a.buffer,a.byteOffset,a.byteLength)))await once(process.stdout,'drain')}
const cabecera=(...xs)=>datos(new Uint32Array(xs))
const v=V()
function puntos(o){
  const pos=o.geometry.attributes.position
  const p=new Float64Array(3*pos.count)
  for(let i=0;i<pos.count;++i){
    v.fromBufferAttribute(pos,i).applyMatrix4(o.matrixWorld)
    p[i*3]=-v.z*100
    p[i*3+1]=v.x*100
    p[i*3+2]=v.y*100
  }
  return p
}
function mallas(raiz){
  const lista=[]
  raiz.traverseVisible(o=>{
    if(!o.isMesh||o.material?.visible===false)return
    assert(!o.isSkinnedMesh&&!o.isInstancedMesh)
    lista.push(o)
  })
  return lista
}
await cabecera(0x31444552)
for(const i of [1,2]){
  const m=montar(caso(i,true)),salida=m.p.inspeccion.marcas.salida
  const N=1+Math.ceil(hz*salida)
  // Para A, retirar únicamente el desplazamiento de la pelvis. Ambas
  // variantes reciben el mismo suelo, ritmo, objetivos y ruta del saco.
  const pose=m.actor.userData.porte
  if(!actual)m.actor.userData.porte=q=>pose({...q,contrapeso:0})
  m.operar(0)
  const mujer=mallas(m.actor),carro=mallas(m.stage.nodes.corral)
     .filter(o=>!o.name.startsWith('Saco'))
  const todos=[...mujer,...carro]
  const informe={saco:i,tiempo_s:salida,cuadros:N,piezas:mujer.map(o=>o.name),carro:carro.map(o=>o.name),topologia:[],
      agarres:0,maximo_palma_mm:0,deriva_zapato_mm:0}
  acta.medidas.push(informe)
  await cabecera(i,N,mujer.length,carro.length)
  for(const o of todos){
    const g=o.geometry,n=g.attributes.position.count
    const ix=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:n},(_,k)=>k)
    assert.equal(ix.length%3,0)
    await cabecera(n,ix.length/3)
    await datos(ix)
    await datos(puntos(o))
    informe.topologia.push([n,ix.length/3])
  }
  const apoyos=m.actor.userData.apoyos.map(o=>o.getWorldPosition(V()))
  for(let k=0;k<N;k++){
    const t=Math.min(salida,k/hz)
    m.operar(t)
    const {actor,cerrar,objetivos}=m.p.inspeccion
    if(cerrar>=.999999)actor.userData.palmas.forEach((o,j)=>{
      informe.agarres++
      informe.maximo_palma_mm=Math.max(informe.maximo_palma_mm,1000*o.getWorldPosition(v).distanceTo(objetivos[j]))
    })
    actor.userData.apoyos.forEach((o,j)=>{
      informe.deriva_zapato_mm=Math.max(informe.deriva_zapato_mm,1000*o.getWorldPosition(v).distanceTo(apoyos[j]))
    })
    for(let j=0;j<todos.length;j++){
      const o=todos[j]
      assert(o.visible&&o.geometry.attributes.position.count===informe.topologia[j][0])
      await datos(puntos(o))
    }
  }
  m.terminar()
}
writeFileSync(process.env.ACTA,JSON.stringify(acta,null,2)+'\n')
