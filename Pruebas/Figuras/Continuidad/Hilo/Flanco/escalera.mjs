/** Caso 9. Tras soltar y caminar hasta la escalera, se intenta retomar.
 * A continuación se repite hacia ocho direcciones sin desplazar al animal. */
import {empezar,avanzar,lugares,paso,marca}from './encerrar.mjs'
import {dist,onStairs}from '../../../Apoyo/Ramal/banco.mjs'
import {stairs}from '../../../../../PrototipoWeb/geo.js'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const cerca=p=>Math.min(...stairs.map(s=>s.near(p).d))
const salida=new URL(process.env.SALIDA||'Escalera.json',import.meta.url)
const r={k:9,lugar:lugares[9].nombre,nombre:'vuelta',teclado:[]}
const repetir=()=>{
 const w=empezar(9),acciones=[]
 for(let j=0;j<220;j++){
  avanzar(w,9,'vuelta',j,acciones)
  w.camera(paso,false,false)
 }
 assert(!w.data.s.ramal&&onStairs(w.data.p)&&!onStairs(w.data.m))
 return w
}
for(const x of [-1,0,1])for(const y of [-1,0,1]){
 if(!x&&!y)continue
 const w=repetir(),d=w.data
 const origen=JSON.stringify(d)
 r.marca=marca(220,w);r.distanciaEje=cerca(d.p)
 r.aviso=w.act('mula','tomar')
 assert(!r.aviso.ok&&r.aviso.escalera&&!d.s.ramal)
 assert.equal(JSON.stringify(d),origen)
 const t={x,y}
 r.teclado.push(t)
 const evaluar=()=>{w.step(paso,{x,y});w.camera(paso,false,false)}
 for(let i=1;i<=60;i++){
  evaluar()
  if(!onStairs(d.p)){
   t.salida=marca(220+i,w);t.separacion=dist(d.p,d.m);t.distanciaEje=cerca(d.p)
   t.accion=w.act('mula','tomar')
   if(t.accion.ok){
    assert(d.s.ramal)
    t.tras=marca(220+i,w)
    assert.equal(dist(t.tras.p,t.salida.p)+dist(t.tras.m,t.salida.m),0)
   }
   break
  }
 }
}
const validas=r.teclado.filter(t=>t.accion?.ok)
assert(validas.length)
r.salidas=r.teclado.filter(t=>t.salida).length
r.retomas=validas.length;r.menorTic=Math.min(...validas.map(q=>q.salida.i))
console.log('Aviso',r.aviso.texto,'Salidas',r.salidas,'Retomas',r.retomas,'más rápida',r.menorTic)
const w=repetir(),d=w.data
// Comprobación de simetría. Se permutan los dos puntos solo en el banco.
// No es una partida legal, ni debe permitirse llegar aquí con la mula.
;[d.p,d.m]=[d.m,d.p]
r.mulaEnPeldaños=w.act('mula','tomar')
assert(!r.mulaEnPeldaños.ok&&r.mulaEnPeldaños.escalera)
fs.writeFileSync(salida,JSON.stringify(r,null,2)+'\n')
