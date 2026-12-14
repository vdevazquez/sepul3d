/** Guarda solo los giros del brazo y los diez tramos de cuerda para cotejarlos
 * con fotogramas equivalentes de Chromium. Incluye el guion de entradas, la
 * huella de apoyos y los anclajes de cada toma. */
import {banco,T}from '../../../../Apoyo/Ramal/banco.mjs'
import {abrir,ejecutar,guiones}from '../guiones.mjs'
import {paso,empezar,avanzar,planes}from '../encerrar.mjs'
import {createHash}from 'node:crypto'
import fs from 'node:fs'
const citas={s2:[32,66,176,232,282,308,338],retroceder:[78,126,208,216,240,306,466],espera:[54,66,84,128,150,172],
 giro:[54,64,80,110,148,154,166],camino:[308,384,482,536,604],alrededor:[526,664,738,756],pared:[88,100,132,150,242]}
const url=s=>new URL(s,import.meta.url),sha=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex')
const salida=url(process.env.SALIDA||'Poses.json')
const ramal=process.env.RAMAL||url('../../../Carga/ramal.mjs')
const tics=process.env.DIBUJO==='60'?1:2
const resultado={ramal:sha(ramal),motor:sha(process.env.MOTOR),perfil:sha(process.env.CONTACTO),figuras:sha(process.env.FIGURAS),
 geo:sha(process.env.GEO),partida:sha(process.env.PARTIDA),fisicaHz:60,dibujoHz:60/tics,series:{}}
const v=()=>new T.Vector3(),u=v(),q=v()
const matriz=o=>o.matrixWorld.elements
function pose(st,w,i){
 const {mano,anilla,bajo,brazo}=st.gestoRamal
 const {p,m,ma,a}=w.data
 const ini=mano.getWorldPosition(v()),fin=anilla.getWorldPosition(v())
 const brazos=[brazo,bajo].map(o=>o.quaternion.toArray())
 const tramos=st.cord.map(o=>[+o.visible,...o.position.toArray(),...o.quaternion.toArray(),o.scale.y])
 return {tic:i,p,m,ma,a,brazos,tramos,mano:ini.toArray(),anilla:fin.toArray(),ojo:st.cam.position.toArray(),
   apoyos:['elvira','mula'].flatMap(id=>st.nodes[id].userData.apoyos.flatMap(matriz))}
}
function serie(nombre,capturas){
 const pared=nombre==='pared'
 const w=pared?empezar(13):abrir(nombre),st=banco()
 const r={datos:structuredClone(w.data),mandos:[],acciones:[],tomas:[],cuadros:0,matrices:0,mano:0,anilla:0,juntas:0,pausa:0}
 if(!pared)st.draw(w,paso,false,false)
 const apoyo=createHash('sha256'),n=pared?planes.flanco.fin:guiones[nombre].fin
 const inicio=w.step.bind(w)
 w.step=(dt,input={})=>{
  const ultimo=r.mandos.at(-1)
  if(ultimo&&JSON.stringify(ultimo[1])===JSON.stringify(input))ultimo[0]++
  else r.mandos.push([1,input])
  return inicio(dt,input)
 }
 for(let i=0;i<n;i++){
  if(pared)avanzar(w,13,'flanco',i,r.acciones)
  else ejecutar(w,nombre,i,r.acciones)
  st.pisadas.avanzar(w);w.camera(paso,false,false)
  if((i+1)%tics)continue
  st.draw(w,tics*paso,false,true)
  const p=pose(st,w,i+1)
  r.cuadros++
  r.matrices+=6;apoyo.update(Buffer.from(new Float64Array(p.apoyos).buffer))
  let j=0
  for(const o of st.cord){
   if(!o.visible)continue
   const h=.5-.0015/o.scale.y
   u.set(0,-h,0).applyMatrix4(o.matrixWorld)
   if(j)r.juntas=Math.max(r.juntas,q.distanceTo(u))
   else if(w.data.s.ramal)r.mano=Math.max(r.mano,u.distanceTo(v().fromArray(p.mano)))
   q.set(0,h,0).applyMatrix4(o.matrixWorld);j++
  }
  if(j)r.anilla=Math.max(r.anilla,q.distanceTo(v().fromArray(p.anilla)))
  if(capturas.includes(i+1)){
   r.tomas.push(p)
   st.draw(w,0,false,true)
   const y=pose(st,w,i+1)
   for(const k of ['mano','anilla','apoyos','ojo','tramos','brazos']){
    const a=y[k].flat(),b=p[k].flat()
    for(let j=0;j<a.length;j++)r.pausa=Math.max(r.pausa,Math.abs(a[j]-b[j]))
   }
  }
 }
 r.huella=apoyo.digest('hex')
 console.log(nombre,r.cuadros,r.mano,r.anilla,r.juntas,r.pausa)
 return r
}
for(const [nombre,tomas]of Object.entries(citas)){
 resultado.series[nombre]=serie(nombre,tomas)
 fs.writeFileSync(salida,JSON.stringify(resultado)+'\n')
}
