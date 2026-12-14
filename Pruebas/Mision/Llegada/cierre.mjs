/** Prueba unitaria de los dos límites del puesto. El tiempo aquí se avanza con la API de guion. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {nueva,actuar,ficha,avanzar,mundo,validar} from '../../../PrototipoWeb/mision.js'
const url=k=>new URL(k,import.meta.url)
const hash=k=>createHash('sha256').update(readFileSync(url(k))).digest('hex')
const doc={metodo:'Prueba unitaria de guion. Se reproduce la proximidad de la mula y se adelanta el reloj por la API de misión.',fuentes:{},series:[]}
for(const k of ['./cierre.mjs','../../../PrototipoWeb/mision.js','../../../PrototipoWeb/mision.json'])doc.fuentes[k]=hash(k)
const ctx={mulaCerca:true}
function aceptar(s,accion){
 const [id,k]=accion.split('.')
 const r=actuar(s,id,k,ctx)
 assert(r.ok&&validar(s),accion+' · '+r.texto)
 return r.texto
}
for(const clase of ['pacto','tardia']){
 const s=nueva()
 const inicio=clase==='pacto'?['martin.permiso','corral.marca','martin.confesion','sol.pacto']:['descanso.callar','martin.reparar']
 for(const k of [...inicio,'mula.tomar','corral.cargarS1','corral.cargarS2'])aceptar(s,k)
 const [abre,cierra]=clase==='pacto'?[360,1140]:[510,660]
 for(const h of [0,abre-1/60,abre,cierra-1/60,cierra,1182.4743,1439+59/60]){
  for(const primero of ['S1','S2']){
   const copia=structuredClone(s)
   avanzar(copia,(h<copia.minuto?1440:0)+h-copia.minuto)
   const abierto=h>=abre&&h<cierra
   const antes=ficha(copia,'ines',ctx)
   assert.equal(mundo(copia).abierto,abierto)
   assert.equal(antes.nombre.startsWith('Puesto de Inés'),!abierto)
   const otro=primero==='S1'?'S2':'S1'
   aceptar(copia,'ines.descargar'+primero)
   const cargar=JSON.parse(JSON.stringify(copia))
   const fecha=cargar.dia
   const respuesta=aceptar(cargar,'ines.descargar'+otro)
   const inmediato=mundo(cargar)
   assert.equal(cargar.deuda.elvira,1)
   assert.deepEqual(cargar.sacos,{S1:'horno',S2:'horno'})
   if(clase==='pacto'){
    assert.equal(cargar.dia,fecha+1)
    assert.equal(cargar.minuto,540)
    assert.equal(cargar.resolucion,'privada')
    assert.equal(inmediato.pan,12)
    assert.equal(respuesta.startsWith('Inés recibió el segundo saco.'),abierto)
    if(!abierto)assert.match(respuesta,/Dejaste el segundo saco en el puesto. Inés recogió el trigo al alba./)
   }else{
    assert.equal(cargar.resolucion,'silencio')
    assert.equal(cargar.diaDevolucionTardia,fecha)
    assert.equal(cargar.dia,fecha)
    assert.equal(inmediato.pan,abierto?3:0)
    assert.equal(inmediato.cola,abierto?7:0)
    assert.equal(cargar.adelanto,'cancelado')
    assert.match(respuesta,/próxima hornada/)
    avanzar(cargar,1440+540-cargar.minuto)
    assert.equal(mundo(cargar).pan,8)
    assert.equal(mundo(cargar).cola,4)
   }
   doc.series.push({clase,horaMin:h,primero,abierto,titulo:antes.nombre,respuesta})
  }
 }
}
console.log(doc.series.length,'entregas verificadas')
if(process.argv.includes('--guardar'))writeFileSync(url('Cierre.json'),JSON.stringify(doc,null,1)+'\n')
