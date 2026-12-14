/**
 * Mismo World y dos compañías nuevas. La primera se queda en la animación
 * original a 60 Hz. La otra recibe la cuerda propuesta una vez por dibujo.
 * Verificación por matrices completas de las dos botas y de los cuatro cascos.
 */
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {World,main,L,spawn,estado,bearing,banco,T,C,sueloVisual} from '../../Apoyo/Ramal/banco.mjs'
import {actualizarRamal} from './ramal.mjs'
const archivo=s=>new URL(s,import.meta.url)
const sello=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const dt=1/60,xyz=()=>new T.Vector3()
const a=xyz(),b=xyz(),p=xyz(),q=xyz(),f=xyz()
const huella=st=>['elvira','mula'].flatMap(id=>st.nodes[id].userData.apoyos.flatMap(o=>o.matrixWorld.elements))
const error=(a,b)=>Math.max(...a.map((v,i)=>Math.abs(v-b[i])))
function verificar(caso,cada,carga=1){
 const gen=caso==='trigo',paso=caso==='salida'||caso==='entrada'
 const inicial=gen?spawn():structuredClone(estado)
 if(carga===2)inicial.s.sacos.S1='mula'
 const adelante=caso==='entrada'?1:-1
 if(paso){
  Object.assign(inicial,{lab:true,entry:-1,t:0});inicial.s.ramal=true;delete inicial.paseo;delete inicial.rondaLope
  const m=adelante>0?154:181.5
  inicial.p=L.at(m);inicial.a=inicial.yaw=bearing(inicial.p,L.at(m+adelante*2))
  inicial.m=L.at(m-adelante*1.8);inicial.ma=inicial.yaw
 }
 const w=new World(inicial),d=w.data
 if(gen){
  w.camera(dt,false,false)
  d.lab=true;d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28
  w.configure(false,true);w.updateNPCs();w.startWalk(main)
 }else if(paso)w.startWalk(L,adelante,1.65,adelante===1?182:154)
 else if(caso==='marcha')w.startWalk(main,-1,C.andar,21)
 const st=banco(false),ref=banco(false),shaA=createHash('sha256'),shaB=createHash('sha256')
 const liberar=gen?2820:paso?720:caso==='marcha'?195:60
 const recuperar=caso==='rapida'?6:caso==='parada'?53:30
 const acciones=new Map([[liberar,'soltar'],[liberar+recuperar,'tomar']])
 if(gen)acciones.set(55,'tomar')
 if(caso==='rapida')for(const k of [12,19,25,54])acciones.set(liberar+k,[12,25].includes(k)?'soltar':'tomar')
 const out={caso,cada,carga:gen?0:carga,acciones:[],tics:0,cuadros:0,comparados:0,muestrasCuerda:0,agarres:0,caidas:0,
  matrices:0,eventos:0,anilla:0,mano:0,juntas:0,altura:Infinity,distanciaOjo:Infinity,pausa:0,visible:0,picos:{}}
 const pico=(k,v,i,menor=false)=>{if(menor?v<out[k]:v>out[k]){out[k]=v;out.picos[k]=i}}
 let antes,previa
 for(let i=0;i<liberar+recuperar+90;i++){
  if(acciones.has(i)){
   const accion=acciones.get(i),r=w.act('mula',accion)
   out.acciones.push({i,accion,ok:r.ok})
   assert.ok(r.ok,caso+' '+accion+' '+r.texto)
  }
  w.step(dt,{})
  out.tics++
  if(i<liberar-60&&!(gen&&i<=114)){if(i%cada===0)w.camera(dt*cada);continue}
  const e1=st.pisadas.avanzar(w),e2=ref.pisadas.avanzar(w)
  assert.deepEqual(e1,e2)
  out.eventos+=e1.mula.length+e1.elvira.length
  if(i%cada!==0)continue
  w.camera(dt*cada)
  st.draw(w,dt*cada,false,true)
  ref.draw(w,dt*cada,false,true)
  actualizarRamal(st,w,sueloVisual)
  st.scene.updateMatrixWorld(true);ref.scene.updateMatrixWorld(true)
  const sa=huella(st),sb=huella(ref)
  shaA.update(JSON.stringify(sa));shaB.update(JSON.stringify(sb))
  pico('matrices',error(sa,sb),i)
  out.comparados+=6;out.cuadros++
  st.nodes.elvira.userData.agarre.getWorldPosition(a)
  st.nodes.mula.userData.agarre.getWorldPosition(b)
  if(antes&&previa!==d.s.ramal){
   const r=out.acciones.filter(r=>r.i<=i).at(-1)
   if(r){r.dMano=a.distanceTo(antes[0]);r.dBoca=b.distanceTo(antes[1])}
  }
  antes=[a.clone(),b.clone()];previa=d.s.ramal
  let n=0
  for(const [j,o] of st.cord.entries()){
   if(!o.visible)continue
   const end=.5-.0015/o.scale.y
   p.set(0,-end,0).applyMatrix4(o.matrixWorld)
   if(j===0){pico('mano',p.distanceTo(a),i);out.agarres++}
   if(n)pico('juntas',p.distanceTo(q),i)
   q.set(0,end,0).applyMatrix4(o.matrixWorld)
   for(let k=0;k<=12;k++){
    f.lerpVectors(p,q,k/12)
    const h=f.y-sueloVisual([f.x,-f.z])
    pico('altura',h,i,true);pico('distanciaOjo',f.distanceTo(st.cam.position),i,true)
    out.muestrasCuerda++
   }
   n++
  }
  const ver=st.nodes.mula.visible&&!st.view.shoulder
  if(ver)out.visible++
  if(n){
   if(!d.s.ramal)out.caidas++
   pico('anilla',q.distanceTo(b),i)
   assert.equal(n,d.s.ramal?10:9)
  }
  if(d.s.ramal&&ver)assert.ok(st.cord[0].visible)
  // Dos dibujos sin avance de reloj dejan idéntico el gesto y la caída.
  if(i>=liberar&&i<liberar+recuperar+24){
   const snapshot=()=>[...st.cord.flatMap(o=>o.matrixWorld.elements),...st.nodes.elvira.userData.agarre.matrixWorld.elements,...st.nodes.mula.userData.agarre.matrixWorld.elements]
   const anterior=snapshot()
   st.draw(w,0,false,true);actualizarRamal(st,w,sueloVisual);st.scene.updateMatrixWorld(true)
   pico('pausa',error(anterior,snapshot()),i)
  }
 }
 out.shaPropuesta=shaA.digest('hex');out.shaControl=shaB.digest('hex')
 assert.equal(out.shaPropuesta,out.shaControl)
 assert.ok(out.mano<1e-5&&out.juntas<1e-5&&out.anilla<1e-5&&out.matrices===0)
 console.log(caso,cada,carga,out.comparados,out.acciones.map(a=>a.ok),'altura',out.altura,'pausa',out.pausa)
 return out
}
const datos={motor:sello(process.env.MOTOR||archivo('../../../../PrototipoWeb/motor.js')),ramal:sello(archivo('ramal.mjs')),
 partida:sello(process.env.PARTIDA||archivo('../../../Mision/Partidas/05_Camino_del_Trigo.json')),hz:60,unidades:'Distancias en metros, tiempo en tics físicos de 1/60 s.',
 casos:[]}
const destino=archivo((process.env.SERIE||'Contactos')+'.json')
for(const caso of (process.env.CASOS||'parada,rapida,marcha,salida,entrada,trigo').split(','))
 for(const cada of (process.env.CADA||'1,2,5').split(',').map(Number)){
  datos.casos.push(verificar(caso,cada))
  if(['entrada','salida'].includes(caso))datos.casos.push(verificar(caso,cada,2))
  fs.writeFileSync(destino,JSON.stringify(datos,null,2)+'\n')
 }
