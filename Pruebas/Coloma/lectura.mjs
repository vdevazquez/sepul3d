import * as C from '../../Arte/Coloma/coloma.mjs'
import * as M from '../../PrototipoWeb/mision.js'
import {readdirSync,readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const ruta=x=>new URL(x,import.meta.url),clonar=structuredClone
const save=(n,out)=>writeFileSync(ruta(n),JSON.stringify(out,null,2)+'\n')
const sha=n=>createHash('sha256').update(readFileSync(ruta(n))).digest('hex')
const origen='../Mision/Partidas/'
const archivos=readdirSync(ruta(origen)).filter(p=>p.endsWith('.json')).sort().map(v=>origen+v)
const reparada='../Mision/Jugador/Alba_reparada.json'
const todo=archivos.concat(reparada)
const firmas=Object.fromEntries([...todo,'../../PrototipoWeb/mision.js','../../PrototipoWeb/mision.json','../../Arte/Coloma/coloma.mjs','lectura.mjs'].map(k=>[k,sha(k)]))
const documentos=todo.map(p=>JSON.parse(readFileSync(ruta(p))))
const originales=documentos.slice(0,-1).map(doc=>doc.s)
const firma_mision=Object.fromEntries(todo.map((p,i)=>[p,createHash('sha256').update(JSON.stringify(documentos[i].s)).digest('hex')]))
assert.equal(originales.length,9)
const albas=[],salidas=[],rechazos=[]
function proyeccion(s,titulo,escenario){
 const copia=clonar(s)
 assert(M.validar(s))
 const base=C.heredar(s,M)
 assert.deepEqual(copia,s)
 if(!base){rechazos.push(escenario);return}
 albas.push({titulo,escenario,base})
}
const nombres=['Queja con Sancha','Pacto con Sol','Silencio']
originales.forEach((s,i)=>proyeccion(s,nombres[i-6],archivos[i].split('/').pop()))
assert.equal(rechazos.length,6);assert.equal(albas.length,3)
function paso(s,cad){
 const [id,accion]=cad.split('.')
 assert(M.actuar(s,id,accion,{mulaCerca:true}).ok,cad)
}
const martin=clonar(originales[1])
for(const k of ['ines.ocho','cuenta.seis','lope.queja'])paso(martin,k)
proyeccion(martin,'Queja por confesión','02 + lectura de ambas cuentas y queja ante Lope')
paso(martin,'ines.aceptar')
assert(C.heredar(martin,M).adelanto==='cobrado')
const tarde=clonar(originales[8])
for(const k of ['martin.reparar','corral.cargarS1','corral.cargarS2','ines.descargarS1'])paso(tarde,k)
assert.equal(C.heredar(tarde,M).devueltos,1)
paso(tarde,'ines.descargarS2')
const diaTarde=C.heredar(tarde,M)
M.avanzar(tarde,1440)
proyeccion(tarde,'Devolución tardía','09 + viaje prometido, devolución de los dos sacos y otra mañana')
assert(diaTarde.pan<albas.at(-1).base.pan)
// El décimo archivo se exportó desde el juego con un plano antiguo. Debe dejar
// la misma memoria que el caso simulado desde 09, sin duplicar sus secuencias.
const muestra=documentos.at(-1).s,anterior=clonar(muestra)
assert(M.validar(muestra))
const base_reparada=C.heredar(muestra,M)
assert.deepEqual(base_reparada,albas.at(-1).base)
assert.deepEqual(anterior,muestra)
assert.deepEqual([base_reparada.dia,base_reparada.diaDevolucion,base_reparada.pan,base_reparada.cola],[3,2,8,4])
assert(base_reparada.deudora&&base_reparada.adelanto==='cancelado')
const entradas=Object.fromEntries(todo.map((p,i)=>[p,{plano:documentos[i].plano,alba:C.heredar(documentos[i].s,M)}]))
const vieja=clonar(tarde);delete vieja.diaDevolucionTardia
assert.equal(C.heredar(vieja,M).diaDevolucion,null)
assert(C.memoria(C.heredar(vieja,M)).some(l=>l.includes('falta la fecha')))
const sinPuesto=clonar(tarde);sinPuesto.minuto=1250
assert.equal(C.heredar(sinPuesto,M).pan,0)
const sol=clonar(originales[7]);paso(sol,'sol.aceptar')
assert(C.heredar(sol,M).trabajo.includes('confirmado'))
assert.equal(C.heredar({...tarde,version:-1},M),null)
function hacer(s,id){
 const antes=clonar(s)
 const v=C.vista(s)
 assert.equal(C.avanzar(s,id,v.revision+1),null)
 assert.equal(C.avanzar(s,'saltar',v.revision),null)
 const n=C.avanzar(s,id,v.revision)
 assert(n,v.etapa+' no admite '+id)
 assert.deepEqual(antes,s)
 const vuelta=C.restaurar(JSON.parse(JSON.stringify(n)),s.origen)
 assert.deepEqual(C.vista(vuelta),C.vista(n))
 return vuelta
}
let contador=0
for(const caso of albas){
 const {base,titulo}=caso
 const original=clonar(base)
 const inicial=C.iniciar(base)
 for(const falso of [{...base,trabajo:'no registrado'},{...base,pan:20},{...base,cola:41}])assert.throws(()=>C.iniciar(falso))
 assert.throws(()=>C.restaurar(inicial,{...base,dia:base.dia+1}))
 for(const corrupto of [{...inicial,version:2},{...inicial,comprador:'nadie'},{...inicial,pasos:['guardar','guardar']},{...inicial,pasos:['extension']},{...inicial,pasos:['reserva']},{...inicial,pasos:Array(30).fill('guardar')},{...inicial,origen:{...base,martin:!base.martin}}])assert.throws(()=>C.vista(corrupto))
 for(const compra of ['guardar','vender'])for(const guia of ['sola','sancha',...(base.martin?['martin']:[])])for(const lector of ['leer','oir'])for(const aviso of ['lope','sol',...(compra==='vender'?['nuno']:[])]){
  let s=hacer(inicial,compra)
  if(!base.martin)assert.equal(C.avanzar(s,'martin',s.pasos.length),null)
  if(guia==='sancha'&&!base.cliente){assert.equal(C.avanzar(s,'sancha',s.pasos.length),null);s=hacer(s,'ofrecer')}
  s=hacer(s,guia)
  if(compra==='vender'){
   assert.equal(C.avanzar(s,'leer',s.pasos.length),null)
   s=hacer(s,'buscar-mencia');s=hacer(s,'buscar-nuno')
   assert(C.vista(s).prestamo)
  }
  for(const id of ['fiar',lector,'calle','picazos','entre','molinos','propiedad','union','posee','extension','cobro','todos','reserva',aviso])s=hacer(s,id)
  const v=C.vista(s)
  assert.equal(v.aviso,aviso)
  assert.equal(v.etapa,'fin');assert.equal(v.opciones.length,0)
  assert.equal(v.custodia,compra==='vender'?'Nuño':'Elvira')
  assert.equal(v.comprador,compra==='vender'?'nuno':null)
  assert.equal(v.entrego,'mencia')
  assert.equal(v.favor,guia==='sancha'&&!base.cliente)
  assert.equal(v.rectificaciones.length,compra==='vender'?9:8)
  assert.deepEqual(v.origen,original)
  salidas.push([titulo,compra,guia,lector,aviso,v.revision])
  contador+=v.revision
 }
 assert.deepEqual(base,original)
}
const rutas=salidas.length
for(const [k,h] of Object.entries(firmas))assert.equal(sha(k),h)
const resumen={rutas,acciones_revalidadas:contador,partidas_leidas:todo.length,entradas,pendientes:rechazos,desenlaces:albas.map(e=>e.titulo),firmas,firma_mision,casos:salidas}
if(process.argv.includes('--guardar')){
 save('../../Arte/Coloma/Albas.json',albas)
 save('Lectura.json',resumen)
}
console.log(rutas,contador,albas.map(a=>[a.titulo,a.base.pan,a.base.cola]))
