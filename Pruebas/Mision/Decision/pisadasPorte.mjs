// Cotejar con el pie de la figura cada tiempo que el porte envía al audio.
// La verificación de la mezcla grabada se hace por separado en sincronia.py.
import {readFileSync as leer,writeFileSync as escribir} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {montar,caso,V} from '../../Porte/mesa.mjs'
const [salida,registro]=process.argv.slice(2)
if(!salida)throw Error('Indica el destino del informe y, si existe, el registro de la partida.')
const referencia=registro?JSON.parse(leer(registro)):null
const sha=x=>createHash('sha256').update(x).digest('hex')
const fuentes=Object.fromEntries(['porte','figuras'].map(n=>[n,sha(leer(new URL('../../../PrototipoWeb/'+n+'.js',import.meta.url)))]))
const dt=1/60,red=x=>+x.toFixed(5),pruebas=[]
for(const viaje of [1,2])for(const cargar of [true,false]){
 const partida=caso(viaje,cargar)
 const m=montar(partida)
 const {p,actor}=m
 const marcas=p.inspeccion.marcas
 const id='Viaje_'+viaje+'_'+(cargar?'cargar':'entregar')+'_inicio'
 const evento=referencia?.eventos.find(e=>e.nombre===id)
 if(referencia){
  assert.ok(Math.abs(evento.porte-p.duracion)<1e-6&&evento.fraccion===0)
  assert.deepEqual(evento.marcas.pisadas,marcas.pisadas)
 }
 const apoyos=actor.userData.apoyos
 const cambios=[]
 let t=-p.preparar,i=0
 while(t<p.duracion){
  const siguiente=t+dt
  const golpe=marcas.pisadas.filter(v=>v>=t&&v<siguiente)
  if(golpe.length){
   assert.equal(golpe.length,1)
   const j=cambios.length,pie=apoyos[j%2]
   let aterriza=null
   const alturas=[]
   let centro,deriva=0
   for(const k of [-5,-1,0,1,2]){
    m.operar(t+k*dt)
    const vuelo=pie.userData.vuelo
    alturas.push(red(vuelo*1000))
    if(pie.userData.plantado){
     aterriza??=i+k
     const q=pie.getWorldPosition(V())
     centro??=q
     deriva=Math.max(deriva,centro.distanceTo(q))
    }
   }
   assert.ok(alturas[0]>0&&alturas.at(-1)===0&&deriva<.001,{id,i,alturas,deriva})
   assert.ok(aterriza!==null&&Math.abs(aterriza-i)<=1)
   cambios.push({marca_s:red(golpe[0]),paso_audio:i,paso_apoyo:aterriza,
    diferencia_ms:red((t-golpe[0])*1000),deslizamiento_mm:red(deriva*1000),alturas_mm:alturas,
    ...(evento?{muestra:(evento.cuadro*2+i)*800}:{})})
  }
  t=siguiente
  i++
 }
 assert.equal(cambios.length,marcas.pisadas.length)
 m.terminar()
 pruebas.push({id,partida:sha(JSON.stringify(partida.estado)),cambios})
}
const todos=pruebas.flatMap(q=>q.cambios)
const resumen={fuentes,registro:registro?sha(leer(registro)):null,Hz:60,apoyos:todos.length,
 mismo_paso:todos.filter(q=>q.paso_audio===q.paso_apoyo).length,
 un_paso_antes:todos.filter(q=>q.paso_audio+1===q.paso_apoyo).length,
 un_paso_despues:todos.filter(q=>q.paso_audio-1===q.paso_apoyo).length,
 mayor_anticipo_ms:Math.max(...todos.map(q=>-q.diferencia_ms)),
 mayor_deriva_mm:Math.max(...todos.map(q=>q.deslizamiento_mm)),
 viajes:pruebas.map(({id,partida,cambios})=>({id,partida,n:cambios.length,primero:cambios[0],ultimo:cambios.at(-1)}))}
escribir(salida,JSON.stringify({resumen,pruebas}))
console.log(JSON.stringify(resumen,null,1))
