import {World,spawn,comienzo,estado,bearing,main,L,C,dist}from '../../../Apoyo/Ramal/banco.mjs'
import assert from 'node:assert/strict'
import {paso}from './encerrar.mjs'
function azogue(direccion){
 const t=direccion===1?154:181.5
 return {fin:1220,inicio:()=>{
  const p=structuredClone(estado)
  delete p.paseo;delete p.rondaLope
  p.p=L.at(t);p.m=L.at(t-1.8*direccion)
  p.a=p.ma=p.yaw=bearing(p.p,L.at(t+direccion*2));p.t=0
  return p
 },preparar(w){w.startWalk(L,direccion,1.65,direccion===1?182:154)}}
}
export const guiones={
 // Las mismas entradas que en Pruebas/reproducir.js hasta la salida de la mula.
 ruta:{fin:3100,inicio:spawn,tomas:[55],sueltas:[2820],preparar(w){
  const d=w.data
  d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28
  w.updateNPCs();w.startWalk(main)
 },entrada:i=>i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{}},
 // Partida 05, retorno llevando el S2, un giro, y dos pulsaciones de R.
 s2:{fin:780,inicio:()=>structuredClone(estado),sueltas:[672],preparar(w){w.startWalk(main,-1,C.andar,21)}},
 espera:{fin:458,inicio:()=>structuredClone(estado),sueltas:[54,335],tomas:[149,406]},
 giro:{fin:285,inicio:()=>structuredClone(estado),sueltas:[64],tomas:[153],
  entrada:i=>i<48?{turn:1.76,look:true}:{}},
 acercarse:{fin:770,inicio:comienzo,tomas:[480],sueltas:[612],entrada:i=>i>=510&&i<570?{y:.70}:{}},
 alrededor:{fin:925,inicio:comienzo,tomas:[480],sueltas:[863],
  entrada:i=>i>=510&&i<572?{x:-1}:i>=572&&i<652?{y:1}:i>=652&&i<729?{x:1}:i>=729&&i<814?{y:-1}:{}}
}
if(process.env.AMPLIAR)Object.assign(guiones,{
 retroceder:{fin:600,inicio:()=>structuredClone(estado),entrada:i=>
    i<83?{y:-1}:i<112?{}:i<226?{y:1}:i<302?{y:-1}:i<387?{turn:2.2,look:true}:i<465?{y:-1}:i<535?{y:1}:{}},
 rodear:{fin:740,inicio:()=>structuredClone(estado),entrada:i=>
    i<69?{x:1}:i<156?{y:-1}:i<226?{x:-1}:i<376?{y:1}:i<453?{x:1}:i<541?{y:-1}:i<680?{x:-1}:{}},
 camino:{fin:815,inicio:()=>structuredClone(estado),preparar(w){w.startWalk(main,-1,C.andar,21)},
   entrada:i=>i<307?{}:i<440?{y:-1}:i<500?{}:i<665?{y:1}:{}},
 ida:azogue(1),vuelta:azogue(-1)
})
export function abrir(nombre){
 const guion=guiones[nombre],partida=guion.inicio()
 partida.lab=true
 const w=new World(partida)
 assert(w.configure(false,true))
 guion.preparar?.(w)
 return w
}
export function ejecutar(w,nombre,i,acciones){
 const script=guiones[nombre],d=w.data
 const accion=script.tomas?.includes(i)?'tomar':script.sueltas?.includes(i)?'soltar':null
 if(accion){
  const q=w.act('mula',accion)
  acciones.push([i,accion,q.ok,q.texto,dist(d.p,d.m)])
 }
 w.step(paso,script.entrada?.(i)||{})
}
