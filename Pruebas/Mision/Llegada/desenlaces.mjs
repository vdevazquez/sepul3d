/** Últimas palabras de Elvira. Prueba de guion aislada. */
import {nueva,actuar,avanzar,mundo,ficha,atribucion,validar} from '../../../PrototipoWeb/mision.js'
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const url=n=>new URL(n,import.meta.url)
const huella=n=>createHash('sha256').update(readFileSync(url(n))).digest('hex')
const informe={unidades:'minutos del pueblo, guion sin medir distancias',cierre:[],fuentes:{}}
for(const k of ['desenlaces.mjs','../../../PrototipoWeb/mision.js','../../../PrototipoWeb/mision.json'])informe.fuentes[k]=huella(k)
function aceptar(s,id,accion){
 const r=actuar(s,id,accion,{revision:s.revision})
 assert(r.ok&&validar(s))
 return r
}
for(const min of [540,1139.99,1140,1245,1439.99]){
 const s=nueva()
 for(const [id,k]of [['ines','ocho'],['cuenta','seis'],['martin','permiso'],['corral','marca'],['martin','confesion']])aceptar(s,id,k)
 assert(atribucion(s)&&!s.hechos.AroAusente)
 avanzar(s,min-540)
 const abierto=mundo(s).activos.includes('lope')
 assert.equal(abierto,min<1140)
 assert.equal(ficha(s,'lope').opciones.some(o=>o.id==='queja'),abierto)
 const silencio=structuredClone(s)
 const r=aceptar(silencio,'descanso','callar')
 assert.match(r.texto,/Callaste.*Hoy hay menos pan.*retiró el adelanto/)
 assert.deepEqual([silencio.dia,silencio.minuto,mundo(silencio).pan,mundo(silencio).cola,silencio.adelanto],[2,540,3,7,'cancelado'])
 assert(ficha(silencio,'martin').opciones.some(o=>o.id==='reparar'))
 if(!abierto){
  assert.equal(actuar(s,'lope','queja').ok,false)
  aceptar(s,'descanso','amanecer')
 }
 const q=aceptar(s,'lope','queja')
 assert.match(q.texto,/Lope ordenó devolver los dos sacos. Hoy otra persona/)
 assert.deepEqual([s.dia,s.minuto,mundo(s).pan,mundo(s).cola,s.adelanto],[abierto?2:3,540,14,1,'disponible'])
 assert(ficha(s,'ines').opciones.some(o=>o.id==='aceptar'))
 informe.cierre.push({min,abierto,albaPublica:s.dia,albaSilencio:silencio.dia,publica:q.texto,silencio:r.texto})
}
console.log('Comprobaciones de queja y silencio',informe.cierre.length*2)
if(process.argv.includes('--guardar'))writeFileSync(url('Desenlaces.json'),JSON.stringify(informe,null,1)+'\n')
