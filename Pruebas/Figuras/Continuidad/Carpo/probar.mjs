/** Misma postura de los cascos, flexión de rodilla antes y después. */
import {World,main,L,spawn,comienzo,estado,bearing,banco,T,C,sueloVisual} from '../../Apoyo/Ramal/banco.mjs'
import {contrasteCarpo,medirCarpo} from './ajuste.mjs'
import {createHash} from 'node:crypto'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const archivo=s=>new URL(s,import.meta.url)
const sello=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const dt=1/60,xyz=()=>new T.Vector3(),a=xyz(),b=xyz(),p=xyz()
const grupo=()=>({reposo:[],apoyo:[],vuelo:[],ancla:0,rodilla:0,brazuelo:0,giro:0,casco:0,picos:{},cascoFijo:0,segmento:0})
const comparar=(v,w)=>Math.max(...v.map((k,i)=>Math.abs(k-w[i])))
const huella=o=>[...o.userData.apoyos.flatMap(c=>c.matrixWorld.elements),...o.userData.agarre.matrixWorld.elements,
 ...o.getObjectByName('Saco 2').matrixWorld.elements]
const redondear=x=>+x.toFixed(8)
const resumen=v=>{
 v.sort((a,b)=>a-b)
 return v.length?{n:v.length,min:v[0],mediana:v[Math.floor(v.length/2)],p95:v[Math.floor(v.length*.95)],max:v.at(-1)}:{n:0}
}
function probar(caso){
 const llegada=caso==='fueros',trigo=caso==='trigo',paso=caso==='azogue'
 const inicial=trigo?spawn():llegada?comienzo():structuredClone(estado)
 if(paso){
  const m=181.5
  Object.assign(inicial,{lab:true,entry:-1,t:0});inicial.s.ramal=true;delete inicial.paseo;delete inicial.rondaLope
  inicial.p=L.at(m);inicial.a=inicial.yaw=bearing(inicial.p,L.at(m-2));inicial.m=L.at(m+1.8);inicial.ma=inicial.yaw
 }
 inicial.lab=true
 const w=new World(inicial),d=w.data,st=banco(),m=st.nodes.mula,pares=medirCarpo(m)
 if(trigo){d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28}
 assert(w.configure(false,true))
 w.updateNPCs()
 if(trigo)w.startWalk(main)
 else if(paso)w.startWalk(L,-1,1.65,154)
 else if(caso==='marcha')w.startWalk(main,-1,C.andar,21)
 const modos={A:grupo(),B:grupo(),C:grupo(),D:grupo(),E:grupo(),F:grupo()},prev={A:[],B:[],C:[],D:[],E:[],F:[]},gestos=[]
 let tics=0
 const limite=trigo?600:llegada?1392:paso?1320:caso==='marcha'?546:267
 for(let i=0;i<limite;i++){
  const accion=trigo&&i===55?'tomar':caso==='reposo'&&i===90||caso==='marcha'&&i===195?'soltar':caso==='marcha'&&i===225?'tomar':''
  if(accion)assert.ok(w.act('mula',accion).ok)
  w.step(dt);st.pisadas.avanzar(w)
  m.updateMatrixWorld(true)
  const puntos=huella(m)
  if(paso&&!w.follow)break
  tics++
  for(const [k,r] of Object.entries(modos)){
   contrasteCarpo(m,w.state.carga,k,pares)
   m.updateMatrixWorld(true)
   r.casco=Math.max(r.casco,comparar(puntos,huella(m)))
   for(const [j,{a:alto,b:bajo,p:pie}]of pares.entries()){
    const pico=(id,v)=>{if(r[id]<v){r[id]=v;r.picos[id]={i,j,rapidez:w.ms,pk:L.near(d.m).m}}}
    const angulo=(alto.rotation.x-bajo.rotation.x)*180/Math.PI
    const clase=pie.userData.vuelo>.000001?'vuelo':w.ms<.01?'reposo':'apoyo'
    r[clase].push(angulo)
    if(caso==='reposo'&&i===129)gestos.push({modo:k,pata:j,angulo})
    const anterior=prev[k][j]
    alto.getWorldPosition(a);bajo.getWorldPosition(b);pie.getWorldPosition(p)
    if(anterior){
     pico('brazuelo',anterior.a.distanceTo(a));pico('rodilla',anterior.b.distanceTo(b))
     pico('giro',anterior.q.angleTo(alto.quaternion)*180/Math.PI)
     if(anterior.fija&&clase!=='vuelo')pico('cascoFijo',anterior.p.distanceTo(p))
    }
    prev[k][j]={a:a.clone(),b:b.clone(),p:p.clone(),q:alto.quaternion.clone(),fija:clase!=='vuelo'}
    p.y+=.104
    pico('segmento',Math.max(Math.abs(a.distanceTo(b)-.434),Math.abs(b.distanceTo(p)-.434)))
    pico('ancla',a.set(0,-.434,0).applyMatrix4(bajo.matrixWorld).distanceTo(p))
   }
  }
 }
 for(const [k,r]of Object.entries(modos)){
  for(const id of ['reposo','apoyo','vuelo'])r[id]=resumen(r[id])
  assert.equal(r.casco,0)
  assert(r.ancla<1e-6)
  console.log(caso,k,[r.reposo.mediana,r.apoyo.mediana,r.vuelo.mediana,r.giro,r.rodilla*100,r.brazuelo*100].map(x=>x?.toFixed(2)).join(' '))
 }
 return {caso,tics,gestos,modos}
}
const datos={motor:sello(process.env.MOTOR||archivo('../../../../PrototipoWeb/motor.js')),partida:sello(process.env.PARTIDA||archivo('../Carga/05.json')),
 propuesta:sello(archivo('ajuste.mjs')),hz:60,unidades:'Ángulos en grados y distancias en metros. Las magnitudes de rodilla y brazuelo son desplazamientos máximos por tic.',
 casos:[]}
for(const caso of (process.env.CASOS||'reposo,marcha,trigo,fueros,azogue').split(',')){
 datos.casos.push(probar(caso))
 fs.writeFileSync(archivo('Control.json'),JSON.stringify(datos,(k,x)=>typeof x==='number'?redondear(x):x,2)+'\n')
}
