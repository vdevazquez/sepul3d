/**
 * Importación desde cero. Controles de huesos, piel y puntos de contacto
 * en cada clave, también entre claves tras interpolar los canales del GLB.
 */
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {GLTFLoader} from '../../PrototipoWeb/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import {T,V,Q} from '../../Arte/Montura/taller.mjs'
import {crearArriera,BOLA} from '../../Arte/Montura/arriera.mjs'
import {crearCaballo} from '../../Arte/Montura/caballo.mjs'
const carpeta=fileURLToPath(new URL('../..',import.meta.url))
const arte=carpeta+'/Arte/Montura/'
const archivo=fs.readFileSync(arte+'Castana.glb'),hash=createHash('sha256').update(archivo).digest('hex')
const datos=JSON.parse(fs.readFileSync(arte+'Poses.json'))
assert.equal(hash,datos.glb.sha256)
const original=await new GLTFLoader().parseAsync(archivo.buffer.slice(archivo.byteOffset,archivo.byteOffset+archivo.byteLength),'')
const {scene,animations}=original
let piel
scene.traverse(o=>{if(o.isSkinnedMesh){assert(!piel);piel=o}})
const {bones:huesos}=piel.skeleton
const atributos=piel.geometry.attributes
const salida={sha256:hash,bytes:archivo.length,articulaciones:huesos.length,
 vertices:atributos.position.count,triangulos:piel.geometry.index.count/3,
 atributos:Object.keys(atributos),clips:[]}
const {referencia,clips}=datos
assert.equal(huesos.length,referencia.length)
assert.equal(animations.length,clips.length)
for(const [i,n] of huesos.entries()){
 assert.equal(n.name,referencia[i].nombre)
 if(i)assert.equal(n.parent.name,referencia[referencia[i].padre].nombre)
}
const modelos=[crearCaballo(),crearArriera()]
const total=modelos.reduce((s,m)=>s+m.objeto.geometry.attributes.position.count,0)
assert.equal(total,atributos.position.count)
const mover=(n,p,q)=>{n.position.fromArray(p);n.quaternion.fromArray(q,3).normalize()}
function colocar(pose){
 for(const [i,m] of modelos.entries()){
  const inicio=datos.modelos[i].primerHueso
  for(const n of m.rig.nudos)mover(n.b,pose[inicio+n.i],pose[inicio+n.i])
  m.objeto.updateMatrixWorld(true)
 }
}
const distancia=(a,b)=>a.distanceTo(b),mixer=new T.AnimationMixer(scene)
const uno=V(),dos=V(),punto=(o,d)=>V(...d).applyMatrix4(o.matrixWorld)
const patas=['Mano_I','Mano_D','Pie_I','Pie_D'].map(n=>scene.getObjectByName(n+'_Casco'))
const lado=['I','D'].map(n=>['Rienda_'+n+'_12','Codo_'+n,'Estribo_'+n,'Zapato_'+n].map(n=>scene.getObjectByName(n)))
const palma=[0,-.287,-.008],origen=[0,0,0]
const max=(a,b)=>Math.max(a,b)
for(const clip of animations){
 const ajuste=clips.find(k=>k.nombre===clip.name)
 assert(ajuste)
 const act=mixer.clipAction(clip)
 act.setLoop(T.LoopOnce);act.clampWhenFinished=true;act.reset().play()
 const lineas=ajuste.claves
 const r={nombre:clip.name,curvas:clip.tracks.length,claves:lineas.length,duracion:clip.duration,
  muestreo:((lineas.length-1)/clip.duration),cierre:ajuste.cierre,cajas:[],
  vertices_muestreados:0,puntos_sujetos:0,puntos_interpolados:0,
  maximo_traslacion:0,maximo_angulo:0,maximo_vertice:0,maximo_casco:0,maximo_ancla:0,
  agarre:0,apoyo:0,agarre_intermedio:0,apoyo_intermedio:0}
 for(let k=0;k<lineas.length;k++){
  const h=lineas[k],s=lineas[k+1]
  const pose=referencia.map(t=>t.pose)
  for(const [i,j] of ajuste.indices.entries())pose[j]=h.filas[i]
  colocar(pose)
  const completa=[0,.25,.5,.75,1].some(q=>Math.round((lineas.length-1)*q)===k)
  const saltar=k%17===0||completa?1:127
  for(const medio of s?[false,true]:[false]){
   act.time=medio?(h.t+s.t)*.5:h.t
   mixer.update(0);scene.updateMatrixWorld(true)
   if(!medio){
    const caja=new T.Box3()
    for(let i=0;i<huesos.length;i++){
     const n=huesos[i],p=pose[i]
     r.maximo_traslacion=max(r.maximo_traslacion,n.position.distanceTo(uno.fromArray(p)))
     r.maximo_angulo=max(r.maximo_angulo,n.quaternion.clone().normalize().angleTo(Q().fromArray(p,3).normalize()))
    }
    for(const [i,{objeto:m}] of modelos.entries()){
     const {primerVertice}=datos.modelos[i]
     const longitud=m.geometry.attributes.position.count
     for(let v=k%saltar;v<longitud;v+=saltar){
      const error=distancia(m.getVertexPosition(v,uno),piel.getVertexPosition(v+primerVertice,dos))
      r.maximo_vertice=max(r.maximo_vertice,error);r.vertices_muestreados++
      if(completa)caja.expandByPoint(dos)
     }
    }
    if(completa)r.cajas.push({t:h.t,min:caja.min.toArray(),max:caja.max.toArray()})
    for(const [j,n] of patas.entries())r.maximo_casco=max(r.maximo_casco,distancia(n.getWorldPosition(uno),dos.fromArray(h.anclas.cascos[j])))
   }
   for(const [i,[rienda,codo,estribo,zapato]] of lado.entries()){
    const mano=punto(codo,palma),hierro=punto(estribo,origen)
    if(!medio)r.maximo_ancla=max(r.maximo_ancla,max(distancia(mano,uno.fromArray(h.anclas.palmas[i])),distancia(hierro,dos.fromArray(h.anclas.estribos[i]))))
    if(h.anclas.agarre[i]&&(!medio||s.anclas.agarre[i])){
     const d=distancia(mano,punto(rienda,origen))
     if(medio){r.agarre_intermedio=max(r.agarre_intermedio,d);r.puntos_interpolados++}
     else{r.agarre=max(r.agarre,d);r.puntos_sujetos++}
    }
    if(h.anclas.botas[i]&&(!medio||s.anclas.botas[i])){
     const d=distancia(hierro,punto(zapato,BOLA))
     if(medio){r.apoyo_intermedio=max(r.apoyo_intermedio,d);r.puntos_interpolados++}
     else{r.apoyo=max(r.apoyo,d);r.puntos_sujetos++}
    }
   }
  }
 }
 act.stop()
 salida.clips.push(r)
 console.log(r.nombre,r.vertices_muestreados,...[r.maximo_vertice,r.agarre,r.apoyo,r.agarre_intermedio,r.apoyo_intermedio].map(n=>(n*1e3).toFixed(5)))
}
fs.writeFileSync(carpeta+'/Pruebas/Montura/Control_GLB.json',JSON.stringify(salida,null,2)+'\n')
for(const r of salida.clips){
 assert(r.muestreo>29.99)
 for(const clave of ['maximo_traslacion','maximo_angulo','maximo_vertice','maximo_casco','maximo_ancla','agarre','apoyo'])
  assert(r[clave]<.00003,r.nombre+' '+clave+' '+r[clave])
 for(const clave of ['agarre_intermedio','apoyo_intermedio'])assert(r[clave]<.006,r.nombre+' '+clave+' '+r[clave])
}
