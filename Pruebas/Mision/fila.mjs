/** Reglas y distancia de la fila. Partidas de la misión con colocaciones de ensayo. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync,readdirSync} from 'node:fs'
import {World} from '../../PrototipoWeb/motor.js'
import {wall,clear,dist,nearObstacle} from '../../PrototipoWeb/geo.js'
import {turnoPan} from '../../PrototipoWeb/cola.js'
import {diario,mundo,validar,actuar,ficha} from '../../PrototipoWeb/mision.js'
import voces from '../../PrototipoWeb/voces.json' with {type:'json'}
const rel=f=>new URL(f,import.meta.url)
const partida=n=>JSON.parse(readFileSync(rel(n===10?'Jugador/Alba_reparada.json':'Partidas/'+readdirSync(rel('Partidas/')).sort()[n-1])))
const resultado={tipo:'Reglas y proximidad. Posiciones de ensayo a lo largo de la fila. Sin pintura.',clientes:voces.personas.length,casos:[],recargas:0,rechazos:0}
const rechazo=(w,id,rev)=>{
 const copia=structuredClone(w.data)
 assert(!w.act(id,'escuchar',rev).ok)
 assert.deepEqual(w.data,copia)
 resultado.rechazos++
}
for(const [n,turno] of [[1,'abierta'],[1,'demora'],[7,'publica'],[8,'privada'],[9,'silencio'],[10,'recuperacion']]){
 const d=partida(n)
 if(turno==='demora')d.s.dia++
 let w=new World(d),s=w.data.s
 assert.equal(turnoPan(s),turno)
 assert.equal(w.state.cola,voces.hornadas[turno].length)
 const antes=structuredClone(s)
 const espera=[]
 for(let i=0;i<w.state.cola;i++){
  const id='fila'+i,[saludo,pregunta,respuesta]=voces.hornadas[turno][i]
  const q=w.pos[id]
  const lejos=structuredClone(w.data);lejos.p=partida(3).p
  rechazo(new World(lejos),id)
  const noche=structuredClone(w.data);noche.s.minuto=1350
  const cerrado=new World(noche)
  assert(!ficha(cerrado.data.s,id).opciones.length)
  rechazo(cerrado,id)
  const rev=s.revision
  // Un paso de Elvira hacia la plaza desde el borde de la cola, sin tocar otra figura.
  const candidatos=Array.from({length:20},(_,j)=>[q[0]+Math.sin(j*Math.PI/10),q[1]-Math.cos(j*Math.PI/10)])
  const p=candidatos.find(c=>!wall(c,.275,true)&&dist(c,w.data.m)>.86&&clear(c,q,.08,true)&&!w.solid.some(o=>nearObstacle(c,o,.275)))
  assert(p)
  w.data.p=p
  assert(w.enLaFila().some(v=>v.id===id))
  const f=ficha(s,id)
  assert.equal(f.texto,saludo)
  assert.deepEqual(f.opciones,[{id:'escuchar',texto:pregunta}])
  const a=w.act(id,'escuchar',rev)
  assert(a.ok&&a.texto===respuesta)
  assert.equal(s.revision,rev+1)
  rechazo(w,id,rev)
  rechazo(w,id)
  assert.deepEqual(s,{...antes,revision:s.revision,historial:s.historial})
  assert.deepEqual(s.historial.at(-1),{dia:s.dia,minuto:s.minuto,id,accion:'escuchar',hornada:turno})
  const reabierta=new World(JSON.parse(JSON.stringify(w.data)))
  assert.deepEqual(reabierta.data.s,s);w=reabierta;s=w.data.s
  resultado.recargas++
  assert.equal(ficha(s,id).texto,respuesta)
  assert(!ficha(s,id).opciones.length)
  const libro=diario(s,w.contextoDiario())
  assert.equal(libro.dicho.filter(l=>l.includes(respuesta)).length,1)
  assert(!libro.falta.some(l=>l.includes('vecinos')))
  espera.push({id,persona:voces.personas[i].nombre,p,distancia:dist(p,q),revision:s.revision})
 }
 for(let i=w.state.cola;i<7;i++)rechazo(w,'fila'+i)
 const invalida=structuredClone(s)
 invalida.historial.at(-1).hornada='constructor'
 assert(!validar(invalida))
 const repetida=structuredClone(s)
 repetida.historial.push(repetida.historial.at(-1));repetida.revision++
 assert(!validar(repetida))
 resultado.casos.push({n,turno,espera})
}
// Responder antes y después de la decisión no convierte a nadie en testigo.
const b=partida(1).s
for(const [id,cmd] of [['fila0','escuchar'],['descanso','callar'],['fila0','escuchar'],['martin','reparar'],['corral','cargarS1'],['corral','cargarS2'],['ines','descargarS1'],['ines','descargarS2'],['descanso','amanecer'],['fila0','escuchar']]){
 if(cmd==='escuchar')assert(ficha(b,id).opciones.length===1)
 assert(actuar(b,id,cmd,{mulaCerca:true}).ok,id+cmd)
}
assert.deepEqual(b.historial.filter(f=>f.accion==='escuchar').map(f=>f.hornada),['abierta','silencio','recuperacion'])
assert.equal(b.adelanto,'cancelado')
assert.equal(mundo(b).pan,8)
assert.equal(diario(b).dicho.filter(x=>x.startsWith('Beltrán ·')).length,3)
resultado.entreDias={dia:b.dia,pan:mundo(b).pan,adelanto:b.adelanto,entradas:3}
console.log(resultado.clientes,'clientes en',resultado.casos.length,'estados,',resultado.recargas,'recargas,',resultado.rechazos,'rechazos.')
if(process.argv.includes('--guardar'))writeFileSync(rel('fila.json'),JSON.stringify(resultado,null,2)+'\n')
