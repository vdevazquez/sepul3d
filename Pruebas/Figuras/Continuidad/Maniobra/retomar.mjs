import {guardar,verificar,leer,sha,prueba,web,fuentes,func,guion,maniobra,modo,tics,divisor,dest} from './base.mjs'
import assert from'node:assert/strict'
import {gestos}from'./gestos.mjs'
const {T,World,main,banco,persona,spawn,C,dist}=await import(prueba('Figuras/Apoyo/Ramal/banco.mjs'))
const {huellaSombra}=await import(web('sombraContacto'))
globalThis.window=globalThis
function medir(demora){
 const st=banco(),w=new World(spawn())
 st.resize=()=>{}
 st.opt.cars=false;st.opt.trees=true
 st.shadows.mula=huellaSombra(st.nodes.mula,1.7,1.7*1.65)
 const postura=gestos(st,w)
 function tick(dt,input){w.step(dt,input);st.pisadas.avanzar(w)}
 const draw=(dt,previa)=>st.draw(w,dt,false,previa)
 function applyLayers(){assert(w.configure(false,true))}
 globalThis.game={w,main,stage:st,opt:st.opt,applyLayers,tick,draw}
 applyLayers();draw(1/60,false)
 func(leer(maniobra).replace("[3075,'tomar']",demora?"["+(3060+demora)+",'tomar']":"[65535,'tomar']"))()
 func(leer(guion))({kind:'ruta'})
 const serie=[]
 for(let i=0;i<2700;i+=tics)window.advance(i)
 for(let k=2700;k<=(demora?3240:3178);k+=tics){
  window.advance(k)
  postura.cuadro()
  if(k<3056||k>3208)continue
  const {p,m,s}=w.data
  const v=()=>new T.Vector3()
  const a=st.gestoRamal.mano.getWorldPosition(v())
  const libre=st.cord.find(o=>o.visible)
  const u=libre?v().set(0,-.5+.0015/libre.scale.y,0).applyMatrix4(libre.matrixWorld):null
  const b=st.gestoRamal.anilla.getWorldPosition(v())
  const hombro=st.gestoRamal.brazo.getWorldPosition(v())
  serie.push({i:k,t:k/60,dt:k-3060,tomada:s.ramal,legal:w.nearby().includes('mula'),d:dist(p,m),mano:u?.distanceTo(a),hombro:u?.distanceTo(hombro),boca:u?.distanceTo(b)})
 }
 const g=postura.cerrar()
 const salida={fuentes,demora,limite:C.alcance+.55,acciones:window.record,serie,g}
 verificar()
 guardar('Demora'+demora+'.json',salida)
 console.log('demora',demora,'picos',g.cambios.map(q=>[q.t,q.hausdorff,q.cabo,q.deltaL].map(x=>x?.toFixed(3))))
 if(!demora)console.log(serie.filter(q=>[2,4,8,14,16,20,24,30,32,34,36,40,48].includes(q.dt)).map(q=>[q.dt,+q.d.toFixed(3),+q.mano?.toFixed(3),+q.hombro?.toFixed(3),+q.legal]))
}
for(const n of (process.env.DEMORAS||'0').split(',').map(Number))medir(n)
