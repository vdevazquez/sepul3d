/** Pruebas independientes para la hornada posterior a la entrega tardía. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {execFileSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {nueva,actuar,avanzar,mundo,ficha,validar,diario} from '../../../PrototipoWeb/mision.js'
import datos from '../../../PrototipoWeb/mision.json' with {type:'json'}
const sha=nombre=>createHash('sha256').update(readFileSync(new URL(nombre,import.meta.url))).digest('hex')
const r={node:process.version,mision_js:sha('../../../PrototipoWeb/mision.js'),mision_json:sha('../../../PrototipoWeb/mision.json'),casos:[],incoherentes:0,recargas:0,consultas_menu:0}
const cerca={mulaCerca:true}
const copia=s=>{
  const c=JSON.parse(JSON.stringify(s))
  assert(validar(c));assert.deepEqual(s,c)
  r.recargas++
  return c
}
function hacer(s,id,k){
 const ok=actuar(s,id,k,cerca)
 assert(ok.ok,id+'.'+k+' '+ok.texto)
 assert(validar(s))
}
function opciones(s,id){
 r.consultas_menu++
 return ficha(s,id,cerca).opciones.map(o=>o.id)
}
function puesto(s,esperado){
 const m=mundo(s)
 assert.deepEqual([m.pan,m.cola,m.horario],esperado)
 assert.equal(m.abierto,m.activos.includes('ines'))
 assert.equal(m.abierto,esperado[0]>0)
 assert.equal(opciones(s,'ines').includes('leerOcho'),m.abierto)
 assert.equal(opciones(s,'ines').includes('horno'),m.abierto)
 assert(opciones(s,'ines').includes('ocho'))
}
function consecuencias(s){
 assert.equal(s.resolucion,'silencio')
 assert.equal(s.adelanto,'cancelado')
 assert(s.reparacionTardia && !s.pacto && !s.trabajo)
 assert.deepEqual(s.deuda,{martin:0,elvira:1,acreedor:'sol'})
 assert.deepEqual(s.sacos,{S1:'horno',S2:'horno'})
 assert(mundo(s).molinoActivo&&mundo(s).trabajoMartin&&mundo(s).clienteSancha)
 assert.equal(mundo(s).oferta,'Un viaje pendiente para Sol')
 for(const [id,acciones] of Object.entries({ines:['aceptar','descargarS1','descargarS2'],martin:['reparar'],
     sol:['aceptar','pacto','trato'],lope:['queja','callar'],descanso:['callar','pedirAyuda'],corral:['cargarS1','cargarS2']})){
   const disponibles=opciones(s,id)
   for(const a of acciones){
     assert(!disponibles.includes(a))
     const antes=structuredClone(s)
     assert.equal(actuar(s,id,a,cerca).ok,false)
     assert.deepEqual(s,antes)
   }
 }
}
const escasez=[3,7,'08:30–11:00'],parcial=[8,4,'07:30–14:00']
for(const orden of [['S1','S2'],['S2','S1']])for(const espera of [0,1,6])for(const minuto of [540,660,1260,1439.99]){
 let s=nueva()
 hacer(s,'descanso','callar');hacer(s,'martin','reparar')
 hacer(s,'corral','cargar'+orden[0]);hacer(s,'corral','cargar'+orden[1])
 hacer(s,'ines','descargar'+orden[0])
 assert.equal(s.diaDevolucionTardia,null)
 s=copia(s)
 for(let i=0;i<espera;i++){hacer(s,'descanso','amanecer');puesto(s,escasez)}
 avanzar(s,minuto-s.minuto)
 const dia=s.dia
 hacer(s,'ines','descargar'+orden[1])
 assert.equal(s.diaDevolucionTardia,dia)
 assert.equal(s.dia,dia);assert.equal(s.minuto,minuto)
 s=copia(s)
 if(minuto<660)puesto(s,escasez)
 else puesto(s,[0,0,escasez[2]])
 consecuencias(s)
 if(minuto===540)for(const [id,p] of Object.entries(datos.personas))assert.equal(ficha(s,id).texto,p.devuelta)
 assert(diario(s).visto.some(t=>t.includes('llegaron tarde')))
 avanzar(s,1440-s.minuto)
 assert.equal(s.dia,dia+1);assert.equal(s.minuto,0)
 puesto(s,[0,0,parcial[2]])
 avanzar(s,449.99);puesto(s,[0,0,parcial[2]])
 avanzar(s,450-s.minuto);puesto(s,parcial)
 avanzar(s,90);consecuencias(s)
 for(const [id,p] of Object.entries(datos.personas)){
   const aviso=minuto>=1200&&id==='ines'?'Apenas quedaba sebo en el candil al alba. ':''
   assert.equal(ficha(s,id).texto,aviso+p.recuperacion)
 }
 assert(diario(s).visto.some(t=>t.includes('alivió la cola')))
 avanzar(s,299.99);puesto(s,parcial)
 avanzar(s,840-s.minuto);puesto(s,[0,0,parcial[2]])
 s=copia(s)
 for(let i=0;i<7;i++){hacer(s,'descanso','amanecer');puesto(s,parcial);consecuencias(s)}
 assert.equal(s.diaDevolucionTardia,dia)
 r.casos.push({orden,espera,minuto,diaDevolucion:dia,diaUltimaPrueba:s.dia})
}
const antigua=nueva()
for(const [id,k] of [['descanso','callar'],['martin','reparar'],['corral','cargarS2'],['corral','cargarS1'],['ines','descargarS1'],['ines','descargarS2']])hacer(antigua,id,k)
for(const valor of [undefined,null]){
 const s=structuredClone(antigua)
 if(valor===undefined)delete s.diaDevolucionTardia
 else s.diaDevolucionTardia=valor
 avanzar(s,1440*8)
 const c=copia(s)
 consecuencias(c);puesto(c,escasez)
 assert(diario(c).visto.some(t=>t.includes('Falta la fecha')))
 for(const [id,p] of Object.entries(datos.personas))assert.equal(ficha(c,id).texto,p.devuelta)
 assert.equal(c.diaDevolucionTardia,valor)
}
const vieja=nueva()
delete vieja.diaDevolucionTardia
hacer(vieja,'descanso','callar');hacer(vieja,'martin','reparar')
hacer(vieja,'corral','cargarS1');hacer(vieja,'ines','descargarS1')
avanzar(vieja,1440)
hacer(vieja,'corral','cargarS2');hacer(vieja,'ines','descargarS2')
assert.equal(vieja.diaDevolucionTardia,3)
for(const valor of [-2,0,1,1.5,3,'2',false,{},Infinity]){
 const s=structuredClone(antigua);s.diaDevolucionTardia=valor
 assert(!validar(s));r.incoherentes++
}
for(const s of [{...nueva(),diaDevolucionTardia:1},{...antigua,sacos:{S1:'horno',S2:'mula'}},
 {...antigua,reparacionTardia:false}]){
 assert(!validar(s));r.incoherentes++
}
r.compatibilidad=['fecha ausente','fecha nula','partida antigua con entrega pendiente']
r.escasez=escasez;r.parcial=parcial;r.voces=Object.keys(datos.personas)
console.log(r.casos.length,'variantes de entrega',r.recargas,'recargas',r.incoherentes,'fechas o estados rechazados')
r.regresion={}
for(const nombre of ['comprobar','secuencias']){
  const script='../'+nombre+'.mjs'
  const out=execFileSync(process.execPath,[fileURLToPath(new URL(script,import.meta.url))],{encoding:'utf8'})
  r.regresion[nombre]={huella:sha(script),resumen:JSON.parse(out.slice(out.indexOf('{')))}
}
console.log(r.regresion)
if(process.argv.includes('--guardar'))writeFileSync(new URL('./Reparacion.json',import.meta.url),JSON.stringify(r,null,2)+'\n')
