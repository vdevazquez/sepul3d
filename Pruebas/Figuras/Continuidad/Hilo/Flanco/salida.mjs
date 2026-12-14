/** Desde la retención más larga reproduce las ocho direcciones de teclado.
 * Se vuelve a ejecutar el mismo prefijo de tics para que el impulso, la ronda
 * de vecinos y los gestos no dependan de una reconstrucción de la partida. */
import {empezar,avanzar,lugares,planes,paso,marca}from './encerrar.mjs'
import {dist}from '../../../Apoyo/Ramal/banco.mjs'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const salida=new URL(process.env.SALIDA||'Salida.json',import.meta.url)
const n=42,ordenes=[[-1,-1],[0,-1],[1,-1],[-1,0],[1,0],[-1,1],[0,1],[1,1]]
function repetir(k,nombre,hasta){
 const w=empezar(k),acciones=[]
 let atascada=0,peor=0,origen
 for(let i=0;i<hasta;i++){
  const pulsada=avanzar(w,k,nombre,i,acciones)
  w.camera(paso,false,false)
  if(pulsada&&w.speed<.005)atascada++
  else atascada=0
  if(atascada>peor){
   peor=atascada
   origen=marca(i+1,w)
  }
 }
 return {origen:origen||marca(hasta,w),peor,w}
}
function probar(k,nombre,origen,orden,soltar){
 const {w}=repetir(k,nombre,origen.i)
 assert.deepEqual(marca(origen.i,w),origen)
 const {p,m}=w.data,[x,y]=orden
 if(soltar&&w.data.s.ramal)assert(w.act('mula','soltar').ok)
 let arranca=null,escapa=null
 for(let i=1;i<=n;i++){
  w.step(paso,{x,y})
  const d=dist(w.data.p,p)
  if(d>.01)arranca??=i
  if(d>.25)escapa??=i
 }
 return {orden,arranca,escapa,distancia:dist(w.data.p,p),mula:dist(w.data.m,m)}
}
const resultado={tics:n,casos:[]}
for(const [k,lugar]of lugares.entries())for(const nombre of Object.keys(planes)){
 const {origen,peor}=repetir(k,nombre,planes[nombre].fin)
 const ensayar=soltar=>ordenes.map(t=>probar(k,nombre,origen,t,soltar))
 const opciones=ensayar(false)
 const utiles=opciones.filter(q=>q.distancia>.25)
 const r={k,nombre,lugar:lugar.nombre,origen,retenida:peor,opciones,
   direcciones:utiles.length,mejor:Math.max(...opciones.map(q=>q.distancia)),
   primerAvance:utiles.length?Math.min(...utiles.map(q=>q.arranca)):null,
   primeraSalida:utiles.length?Math.min(...utiles.map(q=>q.escapa)):null}
 if(utiles.length<2&&origen.ramal)r.soltando=ensayar(true)
 resultado.casos.push(r)
 if(utiles.length<2)console.log(k,nombre,r.direcciones,r.mejor)
}
fs.writeFileSync(salida,JSON.stringify(resultado,(k,v)=>typeof v==='number'?+v.toFixed(8):v,2)+'\n')
