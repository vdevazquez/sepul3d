/** Ejecuta los seis itinerarios oficiales sin escribir guardados del juego.
 * Registra cada decisión de la prueba y la firma de los recorridos a 60 Hz.
 */
import {World}from '../../../../../PrototipoWeb/motor.js'
import * as contacto from '../../../../../PrototipoWeb/contactoMula.js'
const {cuello}=contacto,hueco=contacto.despeje??contacto.hueco
import {dist,wall,wallTramo}from '../../../../../PrototipoWeb/geo.js'
import {createHash}from 'node:crypto'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const archivo=s=>new URL(s,import.meta.url),f=archivo('../../../../Mision/recorrer.mjs')
const sha=x=>createHash('sha256').update(fs.readFileSync(x)).digest('hex')
const firmado={
 motor:sha(process.env.MOTOR),geo:sha(process.env.GEO),contacto:sha(process.env.CONTACTO||archivo('../AN9/contactoMula.js.txt')),
 recorrido:sha(f)
}
assert(!process.argv.includes('--guardar'))
const salida={firmado,recorridos:[]}
const funciones={paso:World.prototype.step,accion:World.prototype.act,log:console.log}
let r,digest
const nuevo=()=>{
 r={tics:0,acciones:[],errores:0,conRamal:0,distanciaMinima:99,margenCabeza:1,margenPared:1,pulsos:0}
 digest=createHash('sha256')
}
nuevo()
const bytes=new Float64Array(9),bloque=Buffer.from(bytes.buffer)
World.prototype.step=function(...a){
 const res=funciones.paso.apply(this,a)
 const d=this.data
 bytes.set([d.t,...d.p,...d.m,d.a,d.ma,Number(d.s.ramal),this.state.carga])
 digest.update(bloque)
 r.tics++
 if(d.s.ramal){
  r.conRamal++
  const v=cuello(d.m,d.ma)
  r.distanciaMinima=Math.min(dist(d.p,d.m),r.distanciaMinima)
  r.margenCabeza=Math.min(hueco(d.p,v),r.margenCabeza)
  if(wall(d.m,1.95,d.lab)){
   for(const tramo of [v,v[3].grupa,v[3].flanco])if(tramo){
    const h=wallTramo(tramo[0],tramo[3].extremo,tramo[1]+.15,d.lab)
    if(h){r.margenPared=Math.min(r.margenPared,h.d-tramo[1]);if(h.d<tramo[1]-.0005)r.pulsos++}
   }
  }
 }
 return res
}
World.prototype.act=function(...a){
 const devuelve=funciones.accion.apply(this,a)
 r.acciones.push([r.tics,a[0],a[1],devuelve.ok])
 if(!devuelve.ok)r.errores++
 return devuelve
}
console.log=(...args)=>{
 funciones.log(...args)
 if(!args.includes('acciones'))return
 r.salida=args
 r.camino=digest.digest('hex')
 salida.recorridos.push(r)
 nuevo()
}
try{
 await import(f)
 assert.equal(salida.recorridos.length,6)
 salida.completo=true
}finally{
 if(!salida.completo)salida.incompleto=r
 fs.writeFileSync(archivo(process.env.SALIDA||'Viaje.json'),JSON.stringify(salida,null,2)+'\n')
}
