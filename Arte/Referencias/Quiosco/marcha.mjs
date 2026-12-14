// Ejecutar con node marcha.mjs en el árbol de trabajo. Prueba sin pantalla del motor real.
import crypto from 'node:crypto'
import fs from 'node:fs'
import assert from 'node:assert/strict'
import A from './Ajuste.json' with {type:'json'}
import {World,spawn,bearing,C} from '../../../PrototipoWeb/motor.js'
import {dist,lerp,height,invadido,main,move,onStairs,stairs,usarNube,wall} from '../../../PrototipoWeb/geo.js'
const archivo=name=>new URL(name,import.meta.url)
const hash=name=>crypto.createHash('sha256').update(fs.readFileSync(archivo(name))).digest('hex')
const r=a=>+a.toFixed(6)
const rango=af=>[Math.min(...af),Math.max(...af)].map(r)
const xy=(u,v)=>A.origen_xy_m.map((x,i)=>x+A.t[i]*u+A.n[i]*v)
const z=(u,v)=>height(xy(u,v))
const dt=1/C.simulacionHz
assert(usarNube)
assert.equal(hash('../../Nube/suelo2025.json'),A.sha256.suelo2025)
assert.equal(hash('../mobiliario_soportales.json'),A.sha256.muebles)
// El ensayo en seco hace bascular el suelo en la vertical del pie de cada canto.
// No modifica el desplazamiento del jugador. Diagnostica la regla de paso de geo.move.
const geo=fs.readFileSync(archivo('../../../PrototipoWeb/geo.js'),'utf8')
assert(geo.includes('Math.abs(height(p)-height(c))>Math.max(.09,dist(p,c)*1.15)'))
const avance=C.andar*dt
const maximo=Math.max(.09,avance*1.15)
const caminata=(a,b,lab=true,carrera=false)=>{
 const data=spawn()
 data.p=a.slice()
 data.yaw=data.a=bearing(a,b)
 data.lab=lab
 const w=new World(data)
 assert.equal(w.layers,lab?5:1)
 assert(dist(data.p,a)<.00001)
 const tope=dist(a,b)
 const ini=wall(a,C.radioElvira,lab)
 assert(!ini)
 let n=0,saltos=0,escalera=0,invade=0,recogida=0,colision=0,golpes=0
 let altMin=10,pasoMax=0,brazoMin=10,desfase=0,retorno=0,lineaMin=100
 const directo=[(b[0]-a[0])/tope,(b[1]-a[1])/tope]
 while(n*dt<6){
  const previo=data.p
  const avanceAntes=(previo[0]-a[0])*directo[0]+(previo[1]-a[1])*directo[1]
  w.step(dt,{y:1,run:carrera})
  const cam=w.camera(dt)
  const p=data.p
  const avance=(p[0]-a[0])*directo[0]+(p[1]-a[1])*directo[1]
  n++
  if(onStairs(p))escalera++
  if(wall(p,C.radioElvira-.0005,lab)||lab&&invadido(p,C.radioElvira-.0005))invade++
  if(wall(cam.position,.19,lab,cam.z))colision++
  if(cam.shoulder)recogida++
  if(dist(previo,p)<.000001)golpes++
  if(avance<avanceAntes-.001)retorno++
  altMin=Math.min(altMin,cam.z-height(cam.position))
  brazoMin=Math.min(brazoMin,cam.arm)
  pasoMax=Math.max(pasoMax,Math.abs(height(p)-height(previo)))
  desfase=Math.max(desfase,dist(lerp(a,b,avance/tope),p))
  lineaMin=Math.min(lineaMin,main.near(p).d)
  if(avance>=tope-1e-5)break
 }
 return {lab,carrera,pasos:n,segundos:r(n*dt),objetivo:dist(data.p,b)<.075,desfase_m:r(desfase),
         sin_avance:golpes,invasiones:invade,modo_escalera:escalera,retrocesos:retorno,
         max_dz_m:r(pasoMax),cuadros_hombro:recogida,choques_camara:colision,
         brazo_min_m:r(brazoMin),altura_camara_min_m:r(altMin),ruta_min_m:r(lineaMin)}
}
// Prueba del volumen de la mula aislado. No simula el ramal, el animal ni las decisiones.
function volumen(a,b){
 if(wall(a,C.radioMula,true))return 'origen con obstáculo'
 const N=Math.ceil(dist(a,b)/avance)
 let p=a
 for(let i=1;i<=N;i++){
  const q=[p[0]+(b[0]-a[0])/N,p[1]+(b[1]-a[1])/N]
  p=move(p,q,C.radioMula,true,[],true)
 }
 return dist(p,b)<.01?'pasa':'desvío o límite'
}
const pruebas=[],perfiles=[],radio=[],fuera=[]
let error=0, distEsc=Infinity
for(const s of A.secciones){
 const {u,v,z:alt}=s
 error=Math.max(error,Math.abs(s.z_juego_arriba-z(u,v[0])),Math.abs(s.z_juego_abajo-z(u,v[3])))
 const superior=xy(u,5.55)
 const inferior=xy(u,2.88)
 const id='u'+u.toFixed(1)
 for(const opuesto of [false,true]){
  const salida=opuesto?inferior:superior,fin=opuesto?superior:inferior
  pruebas.push({id,sentido:opuesto?'subida':'bajada',...caminata(salida,fin)})
  radio.push(volumen(salida,fin))
 }
 for(const v0 of v){
  const p=xy(u,v0)
  distEsc=Math.min(distEsc,...stairs.map(trazo=>trazo.near(p).d))
 }
 const P=Array.from({length:161},(_,i)=>r(z(u,2+i*.025)))
 perfiles.push(P)
}
assert(error<.000005,'La altura efectiva se aparta de suelo2025 en esta revisión')
for(const lab of [true,false]){
 for(const correr of [false,true]){
  for(const [id,p,q] of [
    ['inferior',xy(1.2,2.88),xy(6.2,2.88)],
    ['superior',xy(1.2,4.87),xy(6.2,4.87)],
    ['transversal',xy(5,5.55),xy(5,2.88)]]){
    for(const inversa of [false,true])fuera.push({id,inversa,...caminata(inversa?q:p,inversa?p:q,lab,correr)})
  }
 }
}
function resumen(lista){
 const suma=k=>lista.reduce((s,p)=>s+Number(p[k]),0)
 return {pruebas:lista.length,objetivos:suma('objetivo'),pasos:suma('pasos'),
    retrocesos:suma('retrocesos'),invasiones:suma('invasiones'),escalera:suma('modo_escalera'),
    choques_camara:suma('choques_camara'),hombro:suma('cuadros_hombro'),
    sin_avance:suma('sin_avance'),desfase_m:rango(lista.map(p=>p.desfase_m)),
    distancia_ruta_m:rango(lista.map(p=>p.ruta_min_m)),altura_camara_m:rango(lista.map(p=>p.altura_camara_min_m)),
    dz_max_m:rango(lista.map(p=>p.max_dz_m))}
}
// En una superficie vertical discreta, cruce a velocidad constante a ambos lados de cada canto.
// Cálculo independiente. No se interpola como superficie de colisión del juego.
const analisis=[]
for(const s of A.secciones){
 const medir=v=>s.z[s.v.filter(b=>b>v).length]
 for(const velocidad of [C.andar,C.correr]){
  for(const sentido of [-1,1]){
    const paso=velocidad*dt
    const v0=sentido>0?2.88:5.55
    let saltos=0,frenos=0
    for(let i=1;i*paso<=5.55-2.88;i++){
     const v=v0+sentido*paso*i
     const salto=Math.abs(medir(v)-medir(v-sentido*paso))
     if(salto>.001)saltos++
     if(salto>Math.max(.09,paso*1.15))frenos++
    }
    assert.equal(saltos,4)
    analisis.push({saltos,frenos})
  }
 }
}
const codigos=Object.fromEntries(['motor.js','geo.js','borde.js','contornos.json','control.json'].map(k=>[k,hash('../../../PrototipoWeb/'+k)]))
const prueba={node:process.version,datos_sha256:hash('Ajuste.json'),prototipo_sha256:codigos,
  entorno:'Node, World.step y World.camera. Por defecto laboratorio sin coches, con árboles. Sin render.',
  paso_m:r(avance),frecuencia_hz:C.simulacionHz,limite_por_paso_m:r(maximo),radio_elvira_m:C.radioElvira,radio_mula_m:C.radioMula,
  distancia_minima_a_eje_steps_m:r(distEsc),error_lectura_terreno_m:error,
  verticales_hipoteticas:{ensayos_analiticos:analisis.length,saltos:analisis.reduce((a,b)=>a+b.saltos,0),
    superiores_al_umbral:analisis.reduce((a,b)=>a+b.frenos,0),aviso:'Aplicación numérica del umbral vigente. Sin acciones de motor ni incorporación de geometría.'},
  transversal:resumen(pruebas),volumen_aislado:Object.fromEntries([...new Set(radio)].map(q=>[q,radio.filter(i=>i===q).length])),
  longitudinal_y_cruce:resumen(fuera),cruces:pruebas,otros_recorridos:fuera}
const web={...A,prueba,perfiles,extremos_v:[2,6],paso_v:.025}
fs.writeFileSync(archivo('Marcha.json'),JSON.stringify(prueba,null,2)+'\n')
fs.writeFileSync(archivo('secciones.js'),'window.lectura='+JSON.stringify(web)+'\n')
console.log(prueba.transversal,prueba.longitudinal_y_cruce,prueba.volumen_aislado,prueba.distancia_minima_a_eje_steps_m)
