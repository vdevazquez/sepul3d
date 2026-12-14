/**
 * Acciones de soltar y tomar en la partida 05, con y sin movimiento. La
 * variante de dos sacos es un control de volumen con posiciones idénticas.
 */
import {createHash} from 'node:crypto'
import fs from 'node:fs'
import {World,main,estado,banco,T,C,sueloVisual} from '../../Apoyo/Ramal/banco.mjs'
import {actualizarRamal} from './ramal.mjs'
import {lector} from './lector.mjs'
const archivo=s=>new URL(s,import.meta.url)
const sello=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const propuesta=process.env.PROPUESTA==='1'
const dt=1/60,v=()=>new T.Vector3(),a=v(),b=v(),p=v(),q=v()
const fijas=process.env.MOTOR||archivo('../../../../PrototipoWeb/motor.js')
const paso=Number(process.env.DIVISOR||2)
function ensayo(caso,carga,op,ensayo='serie') {
 const st=banco(op==='suave')
 st.opt.eye=op==='primera'
 const copia=structuredClone(estado)
 if(carga===2)copia.s.sacos.S1='mula'
 if(carga===0)copia.s.sacos.S2='corral'
 const w=new World(copia),d=w.data,{mula,elvira}=st.nodes
 if(!w.configure(false,true))throw Error('Capa de arbolado bloqueada')
 globalThis.game={stage:st,w}
 const medir=lector(paso)
 st.draw(w,dt,false,false)
 const andar=caso==='marcha'
 const suelta=andar?195:60,retoma=andar?null:113,duracion=andar?286:171
 const acciones=[],cuadros=[]
 if(andar)w.startWalk(main,-1,C.andar,21)
 let ultimaMano,ultimaBoca
 for(let i=0;i<duracion;i++){
  const accion=i===suelta?'soltar':i===retoma?'tomar':null
  if(accion){
   const r=w.act('mula',accion)
   acciones.push([i,accion,r.ok])
   if(!r.ok)throw Error(accion+' falló, '+r.texto)
  }
  const mirar=caso==='lateral'&&i<40
  w.step(dt,mirar?{look:true,turn:1.75}:{})
  st.pisadas.avanzar(w);w.camera(dt,st.opt.eye,st.opt.gentle)
  if(i<suelta-44)continue
  st.draw(w,dt,false,true)
  if(propuesta){actualizarRamal(st,w,sueloVisual);st.scene.updateMatrixWorld(true)}
  const r={i,tiempo:(i-suelta)/60,tomada:d.s.ramal,carga:w.state.carga,mula:mula.visible,cuerdaVisible:st.cord[0].visible}
  elvira.userData.agarre.getWorldPosition(a);mula.userData.agarre.getWorldPosition(b)
  r.boca=a.distanceTo(b);r.dmano=ultimaMano?ultimaMano.distanceTo(a):0;r.dboca=ultimaBoca?ultimaBoca.distanceTo(b):0
  ultimaMano=a.clone();ultimaBoca=b.clone()
  r.largo=0;r.mano=0;r.argolla=0;r.juntas=0
  r.altura=null;r.tramos=0
  if(st.cord.some(o=>o.visible)){
   for(const [j,o] of st.cord.entries()){
    if(!o.visible)continue
    const semilargo=.5-.0015/o.scale.y
    p.set(0,-semilargo,0).applyMatrix4(o.matrixWorld)
    if(j===0)r.mano=p.distanceTo(a)
    else if(r.tramos)r.juntas=Math.max(r.juntas,q.distanceTo(p))
    q.set(0,semilargo,0).applyMatrix4(o.matrixWorld)
    r.largo+=p.distanceTo(q);r.tramos++
    for(const u of [0,.5,1]){
     const z=v().lerpVectors(p,q,u)
     r.altura=Math.min(r.altura??Infinity,z.y-sueloVisual([z.x,-z.z]))
    }
   }
   r.argolla=q.distanceTo(b)
  }
  Object.assign(r,medir())
  cuadros.push(r)
 }
 return {caso,carga,op,suelta,retoma,acciones,cuadros}
}
const datos={propuesta:propuesta?sello(archivo('ramal.mjs')):null,motor:sello(fijas),escena:sello(archivo('../escenaAM.js.txt')),partida:sello(process.env.PARTIDA||archivo('../../../Mision/Partidas/05_Camino_del_Trigo.json')),
 divisor:paso,hz:60,unidades:'Áreas en píxeles potenciales de 1280 × 720, distancias en metros, tiempos en segundos relativos a la suelta.',
 esquemas:[]}
for(const caso of (process.env.CASOS||'marcha,parada,lateral').split(','))for(const carga of (process.env.CARGAS||'1,2').split(',').map(Number))
 for(const op of (process.env.MODOS||'tercera').split(',')){
 const r=ensayo(caso,carga,op)
 const ventana=r.cuadros.filter(f=>f.tiempo>=-.37&&f.tiempo<.37)
 const max=k=>Math.max(...r.cuadros.map(q=>q[k]))
 const antes=ventana.filter(f=>f.tiempo<0),media=(k,p)=>p.reduce((x,a)=>x+a[k],0)/p.length
 console.log(caso,carga,op,'mano/boca mm',Math.round(max('dmano')*1e3),Math.round(max('dboca')*1e3),
  'px cuerda',Math.round(media('cuerda',antes)),'S1/S2',Math.round(media('s1',ventana)),Math.round(media('s2',ventana)))
 datos.esquemas.push(r)
}
fs.writeFileSync(archivo((process.env.SERIE||'Base')+'.json'),JSON.stringify(datos,(k,x)=>typeof x==='number'?+x.toFixed(7):x)+'\n')
