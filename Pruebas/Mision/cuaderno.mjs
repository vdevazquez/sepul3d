/** Correspondencia entre cuaderno, horario y acción posible. Simulación sin dibujo.
 * Los puntos de partida son partidas del proyecto. El resto son condiciones de prueba.
 */
import {World} from '../../PrototipoWeb/motor.js'
import {diario,ficha,validar} from '../../PrototipoWeb/mision.js'
import assert from 'node:assert/strict'
import {readFileSync,readdirSync,writeFileSync} from 'node:fs'
const rel=f=>new URL(f,import.meta.url)
const original=n=>{
 const f=n===10?'Jugador/Alba_reparada.json':'Partidas/'+readdirSync(rel('Partidas/')).sort()[n-1]
 return JSON.parse(readFileSync(rel(f)))
}
const salida={tipo:'Cuaderno y puesto de Inés · World sin render. Posiciones y horas preparadas para los controles.',casos:[],ayuda:[]}
function examinar(n,titulo,preparar=()=>{}){
 const d=original(n)
 preparar(d)
 const w=new World(d),s=w.data.s
 assert(validar(s))
 const ctx=w.contextoDiario(),inicio=structuredClone(w.data),libro=diario(s,ctx)
 const depositar=ctx.enPuesto&&ficha(s,'ines',ctx).opciones.some(a=>a.id.startsWith('descargar'))
 assert.deepEqual(w.data,inicio,'Leer no debe modificar la partida.')
 assert.deepEqual(libro,diario(s,new World(structuredClone(inicio)).contextoDiario()))
 salida.casos.push({n,titulo,enPuesto:ctx.enPuesto,enTrigo:ctx.enTrigo,hora:s.minuto,depositar,indicaciones:libro.falta})
 return {ctx,depositar,texto:libro.falta.join(' ')}
}
for(const [n,h] of [[7,'06:00'],[8,'07:00'],[9,'08:30'],[10,'07:30']]){
 const a=examinar(n,'Ante el puesto')
 assert(a.ctx.enPuesto)
 assert.match(a.texto,/Escuchar a los vecinos del Trigo/)
 assert(!a.texto.includes('Volver a la'))
 const b=examinar(n,'Junto al Azogue',d=>{d.p=original(1).p})
 assert(!b.ctx.enTrigo&&b.texto.includes('Volver a la Plaza del Trigo'))
 const c=examinar(n,'De madrugada',d=>{d.s.minuto=295})
 assert(c.texto.includes('abre a las '+h))
 assert(!c.texto.toLowerCase().includes('escuchar a'))
 const e=examinar(n,'Desde el Trigo, fuera del alcance',d=>{d.p=[24,-41.5]})
 assert(e.ctx.enTrigo&&!e.ctx.enPuesto&&!e.texto.includes('Volver a la'))
}
for(const [n,p] of [[4,'Cargar el saco de la derecha'],[5,'Llevar la mula al puesto'],[6,'Entregar la carga aquí']]){
 const a=examinar(n,'Carga de la partida')
 assert(a.texto.includes(p)&&a.depositar===(n===6))
}
for(const S1 of ['corral','mula','horno'])for(const S2 of ['corral','mula','horno']){
 if(S1==='horno'&&S2==='horno')continue // El segundo depósito provoca el amanecer.
 const libro=examinar(4,'Saco 1 en '+S1+', saco 2 en '+S2,d=>{d.s.sacos={S1,S2}})
 const quedan=[S1,S2].filter(x=>x==='corral').length
 assert.equal(libro.texto.includes('Cargar los sacos'),quedan===2)
 assert.equal(libro.texto.includes('Cargar el saco de la izquierda'),quedan===1&&S1==='corral')
 assert.equal(libro.texto.includes('Cargar el saco de la derecha'),quedan===1&&S2==='corral')
 assert(libro.ctx.enPuesto)
 assert.equal(libro.texto.includes('Entregar la carga aquí'),S1==='mula'||S2==='mula')
 assert.equal(libro.depositar,S1==='mula'||S2==='mula')
}
const noche=examinar(6,'El puesto admite la entrega de noche',d=>{d.s.minuto=1280})
assert(noche.depositar&&noche.texto.includes('Entregar la carga aquí'))
const lejos=examinar(6,'Mula lejos del puesto',d=>{d.m=original(5).m;d.s.ramal=false})
assert(!lejos.depositar&&lejos.texto.includes('Acercar la mula'))
for(const auxilio of [false,true])for(const pasoMula of [false,true])for(const distanciaMula of [0,4.4,5.99,6,6.01,-1,NaN,Infinity]){
 const ctx={enPuesto:true,mulaCerca:false,pasoMula,distanciaMula}
 const s=original(6).s;s.auxilio=auxilio
 const muestra=diario(s,ctx).falta.join(' ')
 const oferta=ficha(s,'ines',ctx).opciones.some(a=>a.id==='descargarS2')
 assert.equal(oferta,auxilio&&pasoMula&&distanciaMula<=6&&distanciaMula>=0)
 assert.equal(oferta,muestra.includes('Entregar la carga aquí'))
 assert.equal(!auxilio,muestra.includes('pedir ayuda'))
 salida.ayuda.push({auxilio,pasoMula,distanciaMula:String(distanciaMula),oferta})
}
if(process.argv.includes('--guardar'))writeFileSync(rel('cuaderno.json'),JSON.stringify(salida,null,2)+'\n')
console.log('Lectura en tres desenlaces y reparación tardía ·',salida.casos.length,'situaciones ·',salida.ayuda.length,'límites de ayuda.')

