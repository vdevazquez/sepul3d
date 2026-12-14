// Mesa de inspección sin WebGL. Posiciones y obstáculos de World, mallas de Stage.
import {World,bearing} from '../../PrototipoWeb/motor.js'
import {dist,places,wall} from '../../PrototipoWeb/geo.js'
import {persona,personaFila,rumboFila,mula,objeto,detalleFiguras} from '../../PrototipoWeb/figuras.js'
import {situar} from '../../PrototipoWeb/pisadas.js'
import {prepararActores,liberarActores} from '../../PrototipoWeb/actuacion.js'
import {iniciarPorte} from '../../PrototipoWeb/porte.js'
import {createRequire} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const T=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url))('three')
const a=k=>new URL(k,import.meta.url)
const contacto=Function('return ('+readFileSync(a('../Mision/Decision/contactos.js'),'utf8')+'\n)')()
export const huella=o=>createHash('sha256').update(JSON.stringify(o)).digest('hex')
export const red=v=>+v.toFixed(5)
export const V=(...p)=>new T.Vector3(...p)
export const par=v=>[v.x,-v.z]
export function caso(num,carga){
 const tipo=carga?'cargar':'descargar',carpeta=process.env.MANIOBRAS||a('Maniobras/')
 const f=(typeof carpeta==='string'?carpeta+'/':carpeta.pathname)+tipo+'S'+num+'.json'
 return {tipo:tipo+'S'+num,estado:JSON.parse(readFileSync(f)),num,carga}
}
export function montar(caso,{optima=iniciarPorte,aspecto=16/9,suave=false}={}){
 const {estado,num,carga}=caso
 const d=structuredClone(estado),w=new World(d),s=d.s,antes=huella(d)
 const cam=new T.PerspectiveCamera(56,aspecto,.052,740)
 const stage={scene:new T.Scene(),cam,nodes:{},cord:[],opt:{gentle:suave}}
 const {nodes}=stage
 const cerca=pt=>dist(pt,d.p)<43
 const poner=(id,o,p,angulo,n=0,atado=false)=>{
  stage.scene.add(o);nodes[id]=o
  if(!(o.visible=cerca(p)))return
  detalleFiguras(o,true)
  const suelo=situar(o,p,angulo)
  o.userData.animate(d.t,0,n,atado,suelo,s.sacos)
  o.updateWorldMatrix(true,true)
 }
 poner('elvira',persona('elvira'),d.p,d.a,0,s.ramal)
 poner('mula',mula(),d.m,d.ma,w.state.carga,s.ramal)
 poner('corral',objeto('corral'),places.corral,Math.PI,Object.values(s.sacos).filter(k=>k==='corral').length,s.intrusion||s.permiso)
 poner('puesto',objeto('puesto'),places.puesto,Math.PI,w.state.pan)
 for(const k of w.state.activos){
  const p=w.pos[k]
  if(cerca(p))poner(k,persona(k),p,dist(p,d.p)<3.6?bearing(p,d.p):k==='lope'?1.55:Math.PI)
 }
 for(let i=0;i<w.state.cola;i++){
  const k='fila'+i,q=w.pos[k]
  poner(k,personaFila(i),q,rumboFila(i,q,w.pos[i?'fila'+(i-1):'ines']))
 }
 const inicio=performance.now()
 const p=stage.porte=optima(stage,w,'S'+num,carga)
 const tardanza=performance.now()-inicio
 const {actor,saco}=p.inspeccion
 // Como Stage.draw, ajustar las palmas y la saya antes del cálculo de porte.
 // Conservarlas hasta después de la lectura de malla de este fotograma.
 let restaurar
 const operar=t=>{
  restaurar?.()
  stage.pasoPorte=t
  restaurar=prepararActores(stage,w,{reloj:d.t+p.preparar+t})
  p.actualizar(t)
  stage.scene.updateMatrixWorld(true)
 }
 const terminar=()=>{
  restaurar?.()
  liberarActores(stage)
  p.liberar()
  assert.equal(huella(w.data),antes)
 }
 const medir=(t,completo=true)=>{
  operar(t)
  const pie=par(actor.position),pos=par(saco.position),c=par(cam.position)
  const dir=Math.atan2(c[0]-pie[0],c[1]-pie[1])
  const golpe=!!wall(c,.16,d.lab,cam.position.y)
  const r={t:red(t),pie:pie.map(red),saco:pos.map(red),angulo:red(-actor.rotation.y),ojo:c.map(red),z:red(cam.position.y),dir:red(dir),desvio:red(Math.cos(dir+actor.rotation.y)),golpe}
  if(completo)Object.assign(r,contacto(true))
  return r
 }
 globalThis.game={stage,w}
 return {stage,cam,w,d,actor,saco,p,tardanza,operar,terminar,medir}
}
export function paso(una,opts={},hz=10){
 const mesa=montar(una,opts),q=mesa.p,a=q.inspeccion
 const resumen={caso:una.tipo,partida:huella(una.estado),duracion:red(q.duracion),inicio:red(mesa.tardanza),margen:a.margen,ruta:a.ruta.map(p=>p.map(red)),tiempos:a.marcas,intervalo:1/hz,datos:[]}
 for(let j=0;j<=Math.ceil(q.duracion*hz);j++)resumen.datos.push(mesa.medir(Math.min(q.duracion,j/hz),!opts.rapido))
 mesa.terminar()
 return resumen
}
export function imprimir(res){
 for(const r of res) {
  const d=r.datos
  const libres=d.filter(x=>x.rayos?.includes('saco')),n=libres.reduce((s,q)=>s+q.rayos.filter(x=>x==='saco').length,0)
  const impactos=d.filter(q=>q.cruces?.length).map(q=>q.t)
  const bloqueos=d.filter(q=>q.rayos&&!q.rayos.includes('saco')).map(q=>q.t)
  console.log(r.caso,r.duracion,r.margen,r.ruta,n+'/'+d.length*5,'ocultación',bloqueos.length,'contactos',impactos.length,impactos[0],impactos.at(-1),'pared',d.filter(q=>q.golpe).length)
 }
}
