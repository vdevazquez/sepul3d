/** Contraste de las cuatro maniobras reales de la ruta del pacto. Nodo sin GPU.
 * La simulación se detiene durante el porte. No se toca la partida al dejar la escena.
 */
import {caso,montar,red,V,huella} from './mesa.mjs'
import {dist} from '../../PrototipoWeb/geo.js'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const guardar=process.argv.includes('--guardar')
const relativo=k=>new URL(k,import.meta.url)
const sha=k=>createHash('sha256').update(readFileSync(relativo(k))).digest('hex')
const modelos=['../../PrototipoWeb/porte.js','../../PrototipoWeb/figuras.js','../../PrototipoWeb/cederPaso.js','../../PrototipoWeb/apartarMula.js',
 '../../PrototipoWeb/motor.js','../Mision/Decision/contactos.js','mesa.mjs','verificar.mjs']
const huellas=Object.fromEntries(modelos.map(k=>[k,sha(k)]))
const ensayo={huellas,frecuencia_Hz:60,origen_partidas:'Ensayo AS. Guardados previos a cada interacción del acuerdo privado a 30 imágenes/s.',metodo:
 'Reproducir la postura original de los dos sacos, Elvira, la mula, los clientes, el carro, el puesto e Inés si está presente. Intersección de las aristas con las caras de ambas mallas a 60 Hz. Cinco segmentos desde la lente al saco. Las pruebas sobre rostro buscan objetos ajenos delante de la cabeza sin juzgar su orientación. Cámara normal y de movimiento reducido. No se miden fotogramas por segundo ni todos los emplazamientos de la mula.',casos:[]}
const pop=(o,k)=>o[k]=(o[k]??0)+1
function inspector(){
 const calzado=new Map()
 let deriva=0,apoyos=0,muestras=0
 function tomar(persona){
  for(const pie of persona.userData.apoyos){
   if(!pie.userData.plantado){calzado.delete(pie);continue}
   const centro=pie.getWorldPosition(V()),q=calzado.get(pie)
   muestras++
   if(!q){apoyos++;calzado.set(pie,centro)}
   else deriva=Math.max(deriva,centro.distanceTo(q))
  }
 }
 const lectura=()=>({apoyos,muestras,maximo_mm:red(deriva*1000)})
 return {tomar,lectura}
}
function realizar(c,op){
 const m=montar(c,op),{stage,p,cam,actor,saco,w}=m
 const {cesion,marcas,ruta,margen}=p.inspeccion
 const salida={nombre:c.tipo,sha256:sha('Maniobras/'+c.tipo+'.json'),suave:op.suave,
   origen:c.estado.s.sacos,duracion_s:red(p.duracion),margen,ruta,marcas,cruces:[],rayos:{},
   tapado:[],rostro_al_dejar:{},muestras:0,fuera:0,pared:0,objetos:0,palma_mm:0}
 const pies=inspector(),cliente=inspector(),segunda=stage.nodes.fila0
 let anterior=null,salto=0,alcance=0,distanciaFila=Infinity
 let t=0
 const inicial=segunda?.position.clone()
 const cotaPrimerPaso=cesion?.origen
 for(let i=0;i<=Math.ceil(60*p.duracion);i++){
  t=Math.min(p.duracion,i/60)
  const q=m.medir(t)
  salida.muestras++
  if(q.cruces.length||q.entorno.length)salida.cruces.push({t:red(t),pares:[...q.cruces,...q.entorno]})
  if(q.golpe)salida.pared++
  if(q.distancia_a_fila!=null)distanciaFila=Math.min(distanciaFila,q.distancia_a_fila)
  if(q.cerrar>.9999)alcance=Math.max(alcance,...q.palmas)
  for(const x of q.rayos)pop(salida.rayos,x)
  if(t>=marcas.llegada)for(const x of q.cara)pop(salida.rostro_al_dejar,x)
  if(!q.rayos.includes('saco'))salida.tapado.push(red(t))
  const otro=saco.localToWorld(V(0,.24,0))
  const puntos=[otro,actor.position,actor.position.clone().add(V(0,1.66,0)),...p.inspeccion.objetivos]
  const fuera=puntos.some(p=>{const v=p.clone().project(cam);return Math.max(Math.abs(v.x),Math.abs(v.y),Math.abs(v.z))>1})
  if(fuera)salida.fuera++
  for(const id of ['Saco 1','Saco 2']){
   const en=['corral','mula','puesto'].map(k=>stage.nodes[k]).filter(o=>o.visible&&o.getObjectByName(id).visible)
   if(id==='Saco '+c.num&&(en.length||!saco.visible))salida.objetos++
  }
  if(anterior)salto=Math.max(salto,anterior.distanceTo(cam.position))
  anterior=cam.position.clone()
  pies.tomar(actor)
  if(cesion)cliente.tomar(segunda)
 }
 salida.palma_mm=red(alcance*1000)
 salida.salto_camara_cm=red(100*salto)
 salida.apoyo=pies.lectura()
 salida.distancia_fila_m=Number.isFinite(distanciaFila)?distanciaFila:null
 if(cesion){
   salida.cliente={...cliente.lectura(),desplazamiento_m:red(dist(cotaPrimerPaso,cesion.destino)),desde:cesion.inicio,hasta:cesion.fin}
   m.operar((cesion.inicio+cesion.fin)/2)
   assert(segunda.position.distanceTo(inicial)>.3)
 }
 m.terminar();m.terminar()
 if(cesion)assert(segunda.position.distanceTo(inicial)<1e-6)
 assert.equal(huella(c.estado.s),huella(w.data.s))
 return salida
}
for(const suave of [false,true])for(const carga of [false,true])for(const n of [2,1]){
 const r=realizar(caso(n,carga),{suave})
 ensayo.casos.push(r)
 console.log(r.nombre,r.suave?'reducida':'normal',r.muestras,'cruces',r.cruces.length,'sin rayos',r.tapado.length,'mano',r.palma_mm,'pies',r.apoyo.maximo_mm,r.cliente?.maximo_mm,'pared',r.pared,'fuera',r.fuera,'duplicaciones',r.objetos)
}
if(guardar)writeFileSync(relativo('Verificacion.json'),JSON.stringify(ensayo,null,1)+'\n')
for(const r of ensayo.casos){
 assert.equal(r.cruces.length,0,r.nombre)
 assert.equal(r.pared+r.fuera+r.objetos,0,r.nombre)
 assert(r.margen>0&&r.palma_mm<5.001&&r.apoyo.maximo_mm<1)
 if(r.cliente)assert(r.cliente.maximo_mm<1)
 assert.equal(r.tapado.length,0,r.nombre)
}
