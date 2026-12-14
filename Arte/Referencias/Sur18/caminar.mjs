// Se ejecuta en proceso separado. La rasante y la cámara de cada ensayo se cargan en memoria.
import {readFileSync,writeFileSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import zona from './Pie0762.json' with {type:'json'}
import e from './Escaparate.json' with {type:'json'}
import {sueloDePrueba} from './suelo.mjs'
import {ajustarCamara} from './camara.mjs'
const leer=f=>readFileSync(new URL(f,import.meta.url))
const sha=f=>createHash('sha256').update(leer(f)).digest('hex')
const [modo,salida,temp,rapido]=process.argv.slice(2)
assert.ok(['ensayo','anterior','publicado','camara','camaraBase'].includes(modo)&&salida)
const corregir=['camara','camaraBase','publicado'].includes(modo)
const efectivo=ajustarCamara(corregir)
const usarPie=['ensayo','camara','publicado'].includes(modo)
const borde=sueloDePrueba(usarPie)
const {World,spawn,bearing,C,offset}=await import('../../../PrototipoWeb/motor.js')
const {height,wall,dist,invadido,clear,wallTramo,cameraRay}=await import('../../../PrototipoWeb/geo.js')
const {cuello,despeje}=await import('../../../PrototipoWeb/contactoMula.js')
const {bordeCells}=await import('../../../PrototipoWeb/borde.js')
const presente=zona.celdas.filter(([i,j])=>bordeCells.has(i*1000+j)).length
assert.equal(presente,(modo==='anterior'||modo==='camaraBase')?0:zona.celdas.length)
const origen=e.origen,punto=([u,v])=>origen.map((f,i)=>f+e.eje[i]*u+e.exterior[i]*v)
const n=x=>Math.round(x*1e6)/1e6
const trayectoria=[],registros=[],poses=[]
function marcha(a,b,hz,primera,carrera,mula){
 const d=mula?JSON.parse(leer('../../../Pruebas/Porte/Maniobras/cargarS1.json')):spawn()
 const distanciaInicial=dist(d.p,d.m)
 d.p=a.slice();d.yaw=d.a=bearing(a,b);d.lab=true;d.entry=-1
 if(mula){
  d.m=offset(a,d.a,-distanciaInicial);d.ma=d.a;d.trail=[]
  assert.ok(d.s.ramal)
  const inicial=cuello(d.m,d.ma)
  assert.ok(despeje(d.p,inicial)>=0,'Posición inicial con solape de arriera y mula')
  for(const [p,r,,v]of [inicial,inicial[3].grupa,inicial[3].flanco]){
   assert.ok(!wallTramo(p,v.extremo,r,true),'Posición inicial de la mula ocupada '+JSON.stringify([a,b,d.m]))
  }
 }
 const w=new World(d),dt=1/hz
 let lecturas=0,viaje=0,pico=0,estrecho=0,falloAnimal=0,roces=0,menor=Infinity,alcanzado=false
 let hocico=0,grupa=0,flanco=0,pareja=0,paredBrazo=0
 let traza=createHash('sha256'),h0=height(a),ultimo=dist(a,b),saltoM=0,zM=height(d.m),maxRamal=0,paro=0
 const inv=(p,r)=>wall(p,r-.0005,true)||invadido(p,r-.0005)
 if(inv(a,C.radioElvira)||(mula&&inv(d.m,C.radioMula)))throw Error('Inicio ocupado '+JSON.stringify([a,b,d.m]))
 for(let i=0;i<hz*11;i++){
  const p=d.p.slice()
  w.step(dt,{y:1,run:carrera})
  const z=height(d.p),cam=w.camera(dt,primera,false)
  menor=Math.min(menor,cam.z-height(cam.position))
  if(wall(cam.position,.19,true,cam.z)||cam.z<height(cam.position)+.126)roces++
  if(inv(d.p,C.radioElvira))estrecho++
  if(mula){
   maxRamal=Math.max(maxRamal,dist(d.p,d.m))
   if(inv(d.m,C.radioMula)||maxRamal>3.15001||!clear(d.p,d.m,.06,true))falloAnimal++
   saltoM=Math.max(saltoM,Math.abs(height(d.m)-zM));zM=height(d.m)
   const perfil=cuello(d.m,d.ma)
   const golpe=([p,r,,v])=>!!wallTramo(p,v.extremo,r-.0005,true)
   if(golpe(perfil))hocico++
   if(golpe(perfil[3].grupa))grupa++
   if(golpe(perfil[3].flanco))flanco++
   if(despeje(d.p,perfil)<-.0005)pareja++
   if(!primera&&!cam.shoulder&&cameraRay(d.p,z+1.38,cam.position,cam.z,true,w.fixed,true)<.999999)paredBrazo++
  }
  const avance=dist(d.p,p)
  viaje+=avance;pico=Math.max(pico,Math.abs(z-h0));h0=z
  lecturas++
  const fila=[...d.p,z,...cam.position,cam.z,...(mula?[...d.m,zM]:[])].map(n)
  traza.update(JSON.stringify(fila))
  if(temp)trayectoria.push([registros.length,...fila.slice(0,6),primera?C.ojo:1.38,...fila.slice(6),n(cam.yaw),n(cam.pitch),n(d.a),n(d.ma),n((i+1)*dt)])
  if(mula&&hz===60&&(i===0||i%24===0))poses.push({registro:registros.length,cuadro:i+1,segundos:n((i+1)*dt),
   primera,elvira:[...d.p,z].map(n),rumbo:n(d.a),mula:[...d.m,zM].map(n),rumbo_mula:n(d.ma),
   lente:[...cam.position,cam.z].map(n),orientacion:[n(cam.yaw),n(cam.pitch)],carga:w.state.carga})
  ultimo=Math.min(ultimo,dist(d.p,b))
  if(ultimo<.076){alcanzado=true;break}
  paro=avance<1e-6?paro+1:0
  if(paro>.4*hz)break
 }
 return {hz,primera,carrera,mula,alcanzado,lecturas,distancia_m:n(viaje),restante_m:n(ultimo),
  incremento_m:n(pico),incremento_mula_m:n(saltoM),ramal_max_m:n(maxRamal),menor_cota_ojo_m:n(menor),
  roces,estrecho,falloAnimal,hocico,grupa,flanco,pareja,paredBrazo,sha256:traza.digest('hex')}
}
const tramos=[
 ['Pared',[4.8,.38],[9.14,.38],false],
 ['Sombra',[4.8,.84],[9.14,.84],false],
 ['Pilares',[4.8,1.24],[9.14,1.24],false],
 ['Este',[5.34,.38],[5.34,3.98],false],
 ['Hoja',[6.65,.38],[6.65,4.27],false],
 ['Reja',[7.89,.38],[7.89,4.27],false],
 ['Medianera',[8.37,.38],[8.37,4.27],false],
 ['Ramal',[3.54,.99],[9.18,.99],true],
 ['Entrada',[7.06,4.32],[7.06,.87],true,false],
 ['Salida',[7.06,3.67],[7.06,5.06],true,false]]
for(const [nombre,a,b,mula,doble=true]of tramos)for(const vuelta of (doble?[false,true]:[false])){
 const [inicio,fin]=(vuelta?[b,a]:[a,b]).map(punto)
 for(const hz of (rapido?[60]:[30,60,120]))for(const primera of (rapido?[false]:[false,true]))for(const carrera of (mula||rapido?[false]:[false,true])){
  const z=marcha(inicio,fin,hz,primera,carrera,mula)
  registros.push({nombre,vuelta,...z})
 }
}
const errores=registros.filter(q=>!q.alcanzado||q.roces||q.estrecho||q.falloAnimal||q.hocico||q.grupa||q.flanco||q.pareja||q.paredBrazo)
const datos={
 metodo:'Movimiento y cámara del prototipo. En las cuatro pasadas con ramal por frecuencia y cámara se sitúa la pareja en los ejes indicados a partir de cargarS1. Se controlan cuerpo, cápsulas de testera, grupa, flanco, radio de cámara y ramal. Con la mula en tercera persona se repite el barrido del motor para el brazo final.',
 modo,huellas:Object.fromEntries(['motor','geo','borde','continuidad','viraje','distancia'].map(k=>[k,sha('../../../PrototipoWeb/'+k+'.js')])),pie:sha('Pie0762.json'),
 suelo_efectivo:createHash('sha256').update(borde).digest('hex'),motor_efectivo:createHash('sha256').update(efectivo).digest('hex'),
 techo:corregir?{algoritmo:sha('techo.js'),bandas:sha('Techos.json'),reja:sha('../mobiliario_sur19.json'),apoyos:sha('../mobiliario_sur24.json')}:null,
 recorridos_uv:tramos,pasadas:registros.length,errores:errores.length,lecturas:registros.reduce((s,o)=>s+o.lecturas,0),
 max_incremento_m:Math.max(...registros.map(o=>o.incremento_m)),min_ojo_m:Math.min(...registros.map(o=>o.menor_cota_ojo_m)),registros}
writeFileSync(salida,JSON.stringify(datos,null,1)+'\n')
if(temp)writeFileSync(temp,gzipSync(JSON.stringify(trayectoria),{level:3}))
if(temp&&modo==='camara')writeFileSync(salida.replace(/\.json$/,'_poses.json'),JSON.stringify({
 sistema:'Sumar [437250,4572050,900] m para EPSG 25830. Ejes locales Este, Norte, arriba. Ángulos en radianes desde el norte hacia el este. Cámara en orientación [yaw,pitch] con inclinación positiva hacia abajo. Frecuencia 60 Hz. Ensayo de galería con el ramal de cargarS1.',
 poses:poses.map(p=>({eje:registros[p.registro].nombre,vuelta:registros[p.registro].vuelta,...p}))
},null,1)+'\n')
console.log(modo,datos.pasadas,datos.lecturas,datos.errores,datos.max_incremento_m,datos.min_ojo_m)
if(errores.length)console.log(errores.slice(0,3))
