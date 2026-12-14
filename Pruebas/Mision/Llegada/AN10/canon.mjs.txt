/** Desde la curva hasta las tres soluciones. Ningún salto al recorrer los ejes. */
import assert from 'node:assert/strict'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {main,hill,access,path,dist,height,onStairs} from '../../../PrototipoWeb/geo.js'
import {World,comienzo,restore,C} from '../../../PrototipoWeb/motor.js'
import {validar,ficha,atribucion,diario} from '../../../PrototipoWeb/mision.js'
const H=C.simulacionHz,dt=1/H
const url=p=>new URL(p,import.meta.url)
const sha=data=>createHash('sha256').update(data).digest('hex')
const json=data=>JSON.stringify(data)
const guarda=(nombre,datos)=>{if(process.argv.includes('--guardar'))writeFileSync(url(nombre),JSON.stringify(datos,null,2)+'\n')}
const salida={metodo:'comienzo, World, 60 Hz. La espera es tiempo simulado sin pulsar teclas. Las conversaciones no consumen tiempo de mundo.',hz:H,archivos:{},casos:[]}
for(const k of ['motor.js','mision.js','mision.json','geo.js','llegada.js','borde.js','transeuntes.js']){
 salida.archivos[k]=sha(readFileSync(url('../../../PrototipoWeb/'+k)))
}
salida.archivos['canon.mjs']=sha(readFileSync(url('canon.mjs')))
if(process.argv.includes('--guardar'))mkdirSync(url('./Estados/'),{recursive:true})
let w,registro
const abre=datos=>{
 w=new World(datos);assert(w.configure(false,true));assert(!w.ajustePlano)
}
const t=()=>Math.round(w.data.t*H)
const red=x=>+x.toFixed(4)
const z=()=>height(w.data.p)
const estado=()=>{
 const {s,p,m,entry,trail}=w.data
 return {paso:t(),dia:s.dia,minuto:red(s.minuto),p:[...p,z()].map(red),m:m.map(red),ramal:s.ramal,
  grupos:trail.length,entry,revision:s.revision,resolucion:s.resolucion,trabajo:s.trabajo,adelanto:s.adelanto,
  sacos:{...s.sacos},deuda:{...s.deuda},cola:w.state.cola,pan:w.state.pan,horario:w.state.horario,activos:w.state.activos}
}
const paso=()=>{
 const d=w.data,p=d.p,m=d.m
 w.step(dt);w.camera(dt,false,false)
 const l=dist(p,d.p)
 assert(l<.09 && dist(m,d.m)<.06)
 registro.distancia+=l
 if(w.state.carga)registro.conCarga+=l
 if(d.s.ramal)assert(!onStairs(d.m))
}
const recarga=()=>{
 const cadena=json(w.data),parcial=estado()
 const copia=restore(JSON.parse(cadena));abre(copia)
 assert.deepEqual(parcial,estado());assert.deepEqual(JSON.parse(json(w.data)),JSON.parse(cadena))
 registro.recargas.push({paso:t(),rev:copia.s.revision,sha256:sha(cadena)})
}
const cerca=id=>w.nearby().includes(id)
const espera=(hasta,id)=>{
 const inicio=t()
 while(t()<hasta && (!id||!cerca(id)))paso()
 if(id)assert(cerca(id),'Sin acceso a '+id+' en '+json(estado()))
 if(t()>inicio)registro.tramos.push({tipo:'espera',id,inicio,fin:t()})
}
const viaje=(eje,fin)=>{
 const m=eje.near(w.data.p).m
 if(Math.abs(m-fin)<.11)return
 const inicio=t(),desde=registro.distancia
 w.startWalk(eje,Math.sign(fin-m),C.andar,fin)
 while(w.follow&&t()-inicio<H*360)paso()
 const error=dist(w.data.p,eje.at(fin))
 assert(!w.follow&&error<.8,'Marcha hasta '+json(eje.at(fin))+' en '+json(estado())+' · '+w.info)
 registro.tramos.push({tipo:eje===main?'tronco':eje===access?'acceso':eje===hill?'subida':'aproximación',inicio,fin:t(),distancia:red(registro.distancia-desde),hasta:red(fin),error:red(error)})
}
const andar=m=>viaje(main,m)
const ir=(...pts)=>{const linea=path([w.data.p,...pts]);viaje(linea,linea.length)}
const actuar=entrada=>{
 const [id,n]=entrada.split('.')
 const opciones=ficha(w.data.s,id,w.context(id)).opciones.map(o=>o.id)
 assert(opciones.includes(n),'Falta '+entrada+' entre '+opciones+' · '+json(estado()))
 const antes=estado(),r=w.act(id,n)
 assert(r.ok,entrada+' · '+r.texto+' · cerca '+w.nearby()+' · '+json(antes))
 assert(validar(w.data.s))
 const despues=estado()
 registro.acciones.push({entrada,paso:t(),opciones,rev:despues.revision,dia:despues.dia,minuto:despues.minuto,
  ...(despues.dia!==antes.dia?{elipsis_minutos:red((despues.dia-antes.dia)*1440+despues.minuto-antes.minuto)}:{}),
  ...(dist(antes.m,despues.m)>.01?{reunionMula_m:red(dist(antes.m,despues.m))}:{})})
}
const secuencia=(...claves)=>claves.forEach(actuar)
const linea=()=>({distancia:0,conCarga:0,recargas:[],acciones:[],tramos:[]})
function investigar(ramal){
 registro=linea()
 const d=comienzo();d.lab=true;abre(d)
 assert(d.hilo);assert.deepEqual(d.p,[13.25,-45.59])
 registro.origen=estado()
 espera(3*H);recarga()
 espera(8*H)
 if(ramal){actuar('mula.tomar');recarga()}
 else espera(47*H)
 actuar('grano.rastro')
 registro.curva=estado()
 assert.equal(w.data.trail.length,ramal?12:34)
 andar(21)
 if(ramal)actuar('mula.soltar')
 ir([27,-38.5])
 secuencia('ines.horno','escena.ocho','escena.volver')
 ir(main.at(21));andar(48);actuar('huellas.seguir')
 andar(53.8);ir([54.5,-18.5]);actuar('martin.permiso');ir(main.at(53.8))
 andar(158);actuar('corral.marca');andar(183)
 secuencia('cuenta.seis','cuenta.comparar')
 ir([-11.75,86.42]);secuencia('domingo.molino','escena.aro','escena.volver','domingo.admitir')
 andar(160);espera(t()+40*H,'lope');actuar('lope.acusar')
 andar(54);ir([56.5,-15.6]);actuar('yusuf.reparacion');ir(main.at(54))
 andar(0);viaje(access,access.length-1.6);actuar('sancha.ayuda')
 for(const [i,m] of [6.4,12.3,20].entries()){viaje(hill,m);actuar('oveja'+(i+1)+'.reunir')}
 viaje(hill,1.3);actuar('sancha.testigo');viaje(access,0)
 andar(53.8);ir([54.5,-18.5]);actuar('martin.confesion')
 ir([58.6,-18]);actuar('sol.trato')
 ir([54.5,-18.5],main.at(53.8))
 assert(atribucion(w.data.s)&&w.data.s.hechos.Confesion)
 registro.pruebas=estado();registro.diario=diario(w.data.s)
 console.log('Investigado',ramal,red(w.data.t),red(registro.distancia),w.data.s.hechos)
}
function resolver(copia,final){
 abre(restore(JSON.parse(copia)))
 registro=linea()
 registro.origen=estado()
 recarga()
 if(final!=='silencio'&&w.data.s.minuto>=1140)actuar('descanso.amanecer')
 if(final==='publica'){
  andar(160);espera(t()+40*H,'lope');actuar('lope.queja')
  andar(21);ir([27,-38.5]);actuar('ines.aceptar')
 }else if(final==='privada'){
  ir([54.5,-18.5],[58.6,-18]);actuar('sol.pacto')
  ir([54.5,-18.5],main.at(53.8))
  andar(158);secuencia('descanso.pedirAyuda','corral.cargarS1','corral.cargarS2')
  recarga()
  andar(21);ir([27,-38.5]);actuar('ines.descargarS1');recarga();actuar('ines.descargarS2')
 }else actuar('descanso.callar')
 recarga();const s=w.data.s
 assert.equal(s.resolucion,final)
 assert.deepEqual([w.state.pan,w.state.cola,s.deuda.elvira],{silencio:[3,7,0],publica:[14,1,0],privada:[12,2,1]}[final])
 registro.final=estado();registro.diario=diario(s)
 return registro
}
for(const ramal of [true,false]){
 investigar(ramal)
 const caso={inicio:ramal?'ramal':'libre',investigacion:registro,controles:[]};salida.casos.push(caso)
 for(const min of [15,20,25]){
  registro=linea()
  espera(min*60*H)
  recarga()
  assert.equal(t(),min*60*H)
  const copia=json(w.data)
  const nombre=caso.inicio+'_'+min+'.json'
  const datos={min,estado:estado(),archivo:nombre,sha256:sha(copia),espera:registro,finales:{}}
  caso.controles.push(datos)
  guarda('Estados/'+nombre,w.data)
  console.log('Control',nombre,datos.estado.minuto,datos.estado.activos)
 }
}
for(const caso of salida.casos)for(const punto of caso.controles){
 const copia=readFileSync(url('Estados/'+punto.archivo),'utf8')
 assert.equal(sha(json(JSON.parse(copia))),punto.sha256)
 for(const final of ['silencio','publica','privada']){
  punto.finales[final]=resolver(copia,final)
  console.log(punto.archivo,final,punto.finales[final].final.dia)
 }
}
guarda('Controles.json',salida)
