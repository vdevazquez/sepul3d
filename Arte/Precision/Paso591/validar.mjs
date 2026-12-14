// Motor web a 60 Hz. Solo cambian datos del suelo en memoria. Nada se escribe fuera de esta carpeta.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import pie from './Pie0591.json' with {type:'json'}
import control from './Contraste.json' with {type:'json'}
const url=n=>new URL(n,import.meta.url),leer=n=>readFileSync(url(n)),sha=n=>createHash('sha256').update(leer(n)).digest('hex')
const guardar=process.argv.includes('--guardar')
const cargarJSON=r=>JSON.parse(leer(r))
const raiz='../../../PrototipoWeb/',borde='../../Nube/Borde.json'
const hoy=leer(raiz+'borde.js').toString().includes('Pie0591.json')
assert.equal(control.fuentes['Arte/Precision/Paso591/Pie0591.json'],sha('Pie0591.json'))
assert.equal(control.fuentes['Arte/Nube/suelo2025.json'],sha('../../Nube/suelo2025.json'))
const fuentes=['Pie0591.json','Contraste.json','A01.json','../../Geometria/azogue_pies.json','../../Geometria/azogue_pies_visuales.json','validar.mjs','../../../Pruebas/reproducir.js',borde,'../../Nube/suelo2025.json',...['geo.js','borde.js','transeuntes.js','turno.js','motor.js','mision.js','control.json','contornos.json'].map(n=>raiz+n)]
const huellas=Object.fromEntries(fuentes.map(n=>[n,sha(n)]))
async function cargar(con){
 const normal=hoy===con,sufijo=normal?'':'?perfil_0591'
 let veces=0
 const recibido=hoy?url('Pie0591.json').href:url(borde).href
 const original=cargarJSON(borde)
 const sustituto=hoy?{vertices:[],celdas:[],triangulos:[]}:{
  celdas:[...original.celdas,...pie.celdas],
  vertices:[...original.vertices,...pie.vertices],
  triangulos:[...original.triangulos,...pie.triangulos.map(f=>f.map((n,i)=>i===3?n:n+original.vertices.length))]
 }
 const hook=normal?null:registerHooks({
  resolve(nombre,ctx,siguiente){
   const r=siguiente(nombre,ctx)
   if(!ctx.parentURL?.endsWith(sufijo))return r
   if(r.url===recibido){veces++;return {...r,url:'data:application/json,'+encodeURIComponent(JSON.stringify(sustituto)),format:'json'}}
   return r.url.endsWith('.js')?{...r,url:r.url+sufijo}:r
  }
 })
 try{
  const [geo,motor,parches]=await Promise.all(['geo.js','motor.js','borde.js'].map(x=>import(raiz+x+sufijo)))
  assert.equal(veces,normal?0:1)
  for(const [i,j] of pie.celdas)assert.equal(parches.bordeCells.has(i*1000+j),con)
  return {...geo,...motor,...parches}
 }finally{hook?.deregister()}
}
const base=await cargar(false),nuevo=await cargar(true)
const r=n=>+n.toFixed(7),dt=1/60
const q=(p,ant,m)=>Math.abs(m.height(p)-m.height(ant))/Math.max(.0005,m.dist(p,ant))
const puntos=new Set(pie.celdas.map(([i,j])=>i*1000+j))
const zona=([x,y])=>puntos.has(Math.floor((152.5-y)*2)*1000+Math.floor((152.5+x)*2))
const informe={modo:'World.step y geo.move, 60 Hz. Proyección del juego web. Una pieza añadida o retirada solo en memoria.',integrado:hoy,huellas}
let nInterior=0,huecos=0,salto=0,desvio=0
for(const [i,j] of pie.celdas)for(let k=0;k<=25;k++)for(let l=0;l<=25;l++){
 const p=[j/2-152.5+k/50,152.5-i/2-l/50]
 if(zona(p)){
  nInterior++
  if(nuevo.bordeZ(...p)===undefined)huecos++
 }
}
for(const k of control.pieza.contorno){
 const v=pie.vertices[k],p=v.slice(0,2)
 salto=Math.max(salto,Math.abs(nuevo.height(p)-base.height(p)))
}
for(const [x,y,z] of pie.vertices)desvio=Math.max(desvio,Math.abs(nuevo.height([x,y])-z))
assert(!huecos&&salto<1e-5&&desvio<1e-5)
informe.juntas={nInterior,huecos,junta:control.pieza.contorno.length,salto_m:r(salto),error_vertices_m:r(desvio)}
const huellaRecorrido=m=>{
 const w=new m.World(),d=w.data,huella=createHash('sha256')
 d.lab=true;d.entry=8.24;d.m=m.main.at(d.entry);d.ma=1.28
 assert(w.configure(false,true));w.updateNPCs();w.startWalk(m.main)
 const especiales=[],actores={},actuar=[]
 for(let i=0;i<7200;i++){
  if([55,2820].includes(i)){
   const a=w.act('mula',i===55?'tomar':'soltar');assert(a.ok)
   actuar.push([i,a.ok])
  }
  w.step(dt,i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{})
  const v=w.camera(dt,false,false),medir=(id,p,radio)=>{
   if(!p||m.main.near(p).m<145)return
   const c=actores[id]??={muestras:0,solapes:0,en_pieza:0}
   c.muestras++
   if(m.wall(p,radio-.0006,true))c.solapes++
   if(zona(p))c.en_pieza++
  }
  medir('Elvira',d.p,.275);medir('Mula',d.m,.57);medir('Lope',w.pos.lope,.257)
  huella.update(JSON.stringify([d.p,m.height(d.p),d.m,m.height(d.m),w.pos.lope,m.height(w.pos.lope),v]))
  if([2700,5200].includes(i+1))especiales.push({paso:i+1,xy:d.p,pk:m.main.near(d.p).m,camara:v})
  if(!w.follow){
   assert.equal(w.info,'Fin del recorrido.')
   return{pasos:i+1,estado:w.info,actuar,actores,especiales,sha256_traza:huella.digest('hex')}
  }
 }
 throw Error('Se agotó el recorrido')
}
const pies=cargarJSON('../../Geometria/azogue_pies.json'),vis=cargarJSON('../../Geometria/azogue_pies_visuales.json')
const seg=(lado,visual=false)=>visual?[vis[0].slice(1,4),[vis[1][0],vis[1][5],vis[1][4]]][lado]:[[pies[0][3],pies[0][0]],[pies[1][4],pies[1][3]]][lado]
// Línea física constante a 2,10 m de anchura. En los dos extremos se conserva el
// quiebro del testero. Los puntos se obtienen por interpolación de ambas aristas.
function itinerario(m,lado,margen){
 const a=seg(lado),b=seg(1-lado)
 const p=a.map((v,i)=>m.lerp(v,b[i],margen/m.dist(v,b[i])))
 return m.path(p)
}
function prueba(m,lado,extra,sentido,radio,vel){
 const linea=itinerario(m,lado,radio+extra),reves=sentido<0
 const dato={lado,extra,sentido,vel,radio,distancia:linea.length,solapes:0,frenos:0,rechazos:0,pend_max:0,pasos:0}
 const huella=createHash('sha256')
 let ant=linea.at(reves?linea.length:0)
 const por=vel*dt
 for(let l=por;l<linea.length+por;l+=por){
  const ideal=linea.at(reves?linea.length-l:l)
  const p=m.move(ant,ideal,radio,true,[],radio>.50)
  if(m.wall(p,radio-.0006,true))dato.solapes++
  if(m.dist(p,ideal)>.0005)dato.rechazos++
  if(m.dist(p,ant)<.00001&&m.dist(ideal,ant)>.0002)dato.frenos++
  dato.pend_max=Math.max(dato.pend_max,r(q(p,ant,m)))
  huella.update(JSON.stringify([p,m.height(p)]))
  ant=p;dato.pasos++
 }
 dato.sha256=huella.digest('hex')
 return dato
}
function lateral(m,lado,extra,sentido,vel){
 const linea=itinerario(m,lado,.275+extra),data=m.spawn(),reves=sentido<0
 data.lab=true;data.entry=-1;data.p=linea.at(reves?linea.length:0)
 data.a=data.yaw=m.bearing(data.p,linea.at(reves?linea.length-.05:.05))
 const w=new m.World(data)
 assert(w.configure(false,true));w.startWalk(linea,sentido,vel)
 const dato={lado,extra,sentido,vel,vel_real:0,solapes:0,pend_max:0,sin_progreso:0}
 const huella=createHash('sha256')
 let ant=data.p
 for(let i=0;i<600;i++){
  w.step(dt);const v=w.camera(dt),p=data.p
  huella.update(JSON.stringify([p,m.height(p),v]))
  if(m.wall(p,.2745,true))dato.solapes++
  dato.pend_max=Math.max(dato.pend_max,r(q(p,ant,m)))
  dato.vel_real=r(Math.max(dato.vel_real,w.speed))
  if(w.speed<.015&&w.follow)dato.sin_progreso++
  ant=p
  if(!w.follow)return {...dato,pasos:i+1,fin:w.info,xy:p.map(r),sha256:huella.digest('hex')}
 }
 return {...dato,fin:'Agotado',xy:data.p.map(r)}
}
function contra(m,radio,lado){
 const out={radio,lado,muestras:0,solapes:0,contactos:0,detenciones_sin_llegar:0,distancia_min:1.9}
 const [a,b]=seg(lado),[c,d]=seg(1-lado),huella=createHash('sha256')
 for(let i=0;i<=105;i++){
  const t=(i+1)/107
  const p0=m.lerp(a,b,t),p1=m.lerp(c,d,t)
  let p=m.lerp(p0,p1,.50)
  const ang=m.bearing(p,p0)
  for(let k=0;k<57;k++){
   p=m.move(p,m.offset(p,ang,.028),radio,true,[],radio>.5)
   if(m.wall(p,radio-.0006,true))out.solapes++
   const t=m.wall(p,1.9,true)
   if(t)out.distancia_min=Math.min(out.distancia_min,t.d)
  }
  out.muestras++
  if(m.wall(p,radio+.004,true))out.contactos++
  else out.detenciones_sin_llegar++
  huella.update(JSON.stringify([p,m.height(p)]))
 }
 out.distancia_min=r(out.distancia_min);out.sha256=huella.digest('hex')
 return out
}
function barrido(p,q){
 const [a,b]=seg(0),[c,d]=seg(1)
 let n=0,alterados=0,max=0
 for(let i=0;i<=550;i++)for(let j=0;j<=210;j++){
  const x=p.lerp(p.lerp(a,b,i/550),p.lerp(c,d,i/550),j/210)
  const error=Math.abs(p.height(x)-q.height(x))
  n++;if(error>1e-5)alterados++;max=Math.max(error,max)
 }
 return{n,alterados,max}
}
informe.barrido=barrido(base,nuevo)
assert.equal(informe.barrido.alterados,0)
for(const [nombre,m]of [['referencia',base],['ensayo',nuevo]]){
 const caso=informe[nombre]={testigos:[],laterales:[],contra:[]}
 for(const lado of [0,1])for(const radio of [.275,.57]){
  caso.contra.push(contra(m,radio,lado))
  for(const extra of [.01,.06,.12,.20,.30,.45])for(const sentido of [-1,1]){
   const opciones=radio<.5?[1.65,4.2]:[1.48,1.9]
   for(const vel of opciones){
    caso.testigos.push(prueba(m,lado,extra,sentido,radio,vel))
    if(radio<.5)caso.laterales.push(lateral(m,lado,extra,sentido,vel))
   }
  }
 }
 caso.centro=huellaRecorrido(m)
 caso.pasos_completos=caso.laterales.filter(a=>a.fin==='Fin del recorrido.').length
 console.log(nombre,caso.centro.pasos,caso.pasos_completos,caso.contra,caso.centro.actores)
 console.log('errores',caso.testigos.filter(t=>t.solapes||t.frenos||t.rechazos).length,caso.laterales.filter(t=>t.solapes||t.sin_progreso||t.fin!=='Fin del recorrido.').length)
}
informe.diferencias={}
for(const t of ['testigos','laterales','contra'])informe.diferencias[t]=informe.ensayo[t].filter((v,k)=>v.sha256!==informe.referencia[t][k].sha256).length
informe.diferencias.eje=+(informe.referencia.centro.sha256_traza!==informe.ensayo.centro.sha256_traza)
console.log(informe.diferencias,informe.barrido,informe.juntas)
for(const n of fuentes)assert.equal(sha(n),huellas[n],'Ha cambiado '+n)
if(guardar)writeFileSync(url('Motor.json'),JSON.stringify(informe,null,1)+'\n')
