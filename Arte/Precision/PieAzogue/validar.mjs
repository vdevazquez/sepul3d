// Motor web a 60 Hz. Solo cambian datos del suelo en memoria. Nada se escribe fuera de esta carpeta.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import pie from './Pie0583.json' with {type:'json'}
import control from './Control.json' with {type:'json'}
const url=n=>new URL(n,import.meta.url),leer=n=>readFileSync(url(n)),sha=n=>createHash('sha256').update(leer(n)).digest('hex')
const guardar=process.argv.includes('--guardar')
const cargarJSON=r=>JSON.parse(leer(r))
const raiz='../../../PrototipoWeb/',borde='../../Nube/Borde.json'
const hoy=leer(raiz+'borde.js').toString().includes('Pie0583.json')
assert.equal(control.sha256['Pie0583.json'],sha('Pie0583.json'))
assert.equal(control.sha256['../../Nube/suelo2025.json'],sha('../../Nube/suelo2025.json'))
const fuentes=['Pie0583.json','Control.json','validar.mjs','../../../Pruebas/reproducir.js',borde,'../../Nube/suelo2025.json',...['geo.js','borde.js','transeuntes.js','turno.js','motor.js','mision.js','control.json','contornos.json'].map(n=>raiz+n)]
const huellas=Object.fromEntries(fuentes.map(n=>[n,sha(n)]))
async function cargar(con){
 const normal=hoy===con,sufijo=normal?'':'?perfil_0583'
 let veces=0
 const recibido=hoy?url('Pie0583.json').href:url(borde).href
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
const esquina=[3.07,66.87],bocas=[[9.32,55.09],esquina,[3.48,68.01],[4.37,70.69]]
function paralela(m,separacion){
 // Recortar las tres paralelas en su intersección. Unir sus extremos sin
 // prolongarlas o recortarlas crearía un pequeño bucle en la esquina.
 const lineas=[]
 for(let j=0;j<bocas.length-1;j++){
  const a=bocas[j],b=bocas[j+1],d=m.dist(a,b),dx=(b[0]-a[0])/d,dy=(b[1]-a[1])/d
  const calcular=t=>[a[0]+t*dx+dy*separacion,a[1]+t*dy-dx*separacion]
  const inicio=j===0?d-3.1:0,fin=j===2?1.50:d
  lineas.push([calcular(inicio),calcular(fin)])
 }
 const interseccion=([a,b],[c,d])=>{
  const x=b[0]-a[0],y=b[1]-a[1],u=d[0]-c[0],v=d[1]-c[1]
  const k=((c[0]-a[0])*v-(c[1]-a[1])*u)/(x*v-y*u)
  return [a[0]+k*x,a[1]+k*y]
 }
 const p=[lineas[0][0],interseccion(lineas[0],lineas[1]),interseccion(lineas[1],lineas[2]),lineas[2][1]]
 assert(p.every((q,i)=>!i||q[1]>p[i-1][1]))
 return m.path(p)
}
function testigo(m,radio,extra,sentido,vel){
 // Cruces desde calle hasta el contacto con la cápsula. Se parte del propio trazado desplazado.
 const e=paralela(m,radio+extra),rango=Math.floor(e.length/(vel*dt)),reves=sentido<0
 let anterior=e.at(reves?e.length:0)
 const out={radio,extra,sentido,vel,iteraciones:rango,bloqueos:0,interferencias:0,rechazos:0,pend_max:0}
 for(let i=1;i<=rango;i++){
   const objetivo=e.at((reves?e.length:0)+sentido*i*vel*dt)
   const p=m.move(anterior,objetivo,radio,true,[],radio>.5)
   const pend=q(objetivo,anterior,m)
   if(pend>out.pend_max){out.pend_max=r(pend);out.xy=objetivo.map(r)}
   if(m.dist(p,objetivo)>.0005)out.rechazos++
   if(m.wall(p,radio-.0006,true))out.interferencias++
   if(m.dist(p,anterior)<.00001&&m.dist(objetivo,anterior)>.0002)out.bloqueos++
   // Cada segmento se ensaya desde su posición geométrica original, sin saltarse un obstáculo previo.
   anterior=objetivo
 }
 return out
}
function lateral(m,diferencia,sentido,vel){
 const linea=paralela(m,.275+diferencia),data=m.spawn(),reves=sentido<0
 data.lab=true;data.entry=-1;data.p=linea.at(reves?linea.length:0)
 data.a=data.yaw=m.bearing(data.p,linea.at(reves?linea.length-.05:.05))
 const w=new m.World(data)
 assert(w.configure(false,true));w.startWalk(linea,sentido,vel)
 const out={diferencia,sentido,vel,vel_real:0,solapes:0,pend_max:0,sin_progreso:0}
 let ant=data.p
 for(let i=0;i<600;i++){
   w.step(dt);const v=w.camera(dt),p=data.p
   if(m.wall(p,.2745,true))out.solapes++
   const pend=q(p,ant,m)
   if(pend>out.pend_max){out.pend_max=r(pend);out.xy=p.map(r)}
   out.vel_real=r(Math.max(out.vel_real,w.speed))
   if(w.speed<.015&&w.follow)out.sin_progreso++
   ant=p
   if(!w.follow){out.pasos=i+1;out.resultado=w.info;out.final=p.map(r);return out}
 }
 return {...out,resultado:'Agotado',final:data.p.map(r)}
}
function contra(m,radio){
 const out={radio,muestras:0,solapes:0,contactos:0,detenciones_sin_llegar:0,distancia_min:1.9}
 for(let i=0;i<=136;i++){
  const y=65+i*.025
  const j=y<66.87?0:y<68.01?1:2
  const a=bocas[j],b=bocas[j+1]
  const x=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
  let p=[x+1.6,y]
  for(let k=0;k<110;k++){
   p=m.move(p,[p[0]-.028,p[1]],radio,true,[],radio>.5)
   if(m.wall(p,radio-.0006,true))out.solapes++
   const t=m.wall(p,1.9,true)
   if(t)out.distancia_min=Math.min(out.distancia_min,t.d)
  }
  out.muestras++
  if(m.wall(p,radio+.004,true))out.contactos++
  else out.detenciones_sin_llegar++
 }
 out.distancia_min=r(out.distancia_min)
 return out
}
function rayos(m,titulo){
 const lista=[['pk','lado','d_maximo','x','y','z','pendiente','d_muro','muro','cota_eje','en_pieza','recorte']]
 const fila={n:0,pendientes_60:0,pendientes_115:0,pendientes_60_en_pieza:0,pendiente_max_en_pieza:0}
 for(let t=573;t<=1870;t++){
  const pk=t/10
  const a=m.main.at(pk)
  const b=m.main.at(pk+.02)
  const ang=m.bearing(a,b)
  for(const lado of [-1,1]){
   let z=m.height(a),max=0,datos
   for(let j=1;j<=160;j++){
    const d=j*.05,p=m.offset(a,ang+lado*Math.PI/2,d)
    if(m.wall(p,.0251,true))break
    const h=m.height(p),g=Math.abs(h-z)/.05
    if(zona(p))fila.pendiente_max_en_pieza=Math.max(fila.pendiente_max_en_pieza,r(g))
    if(g>max){max=g;datos=[d,...p,h,g]}
    z=h
   }
   if(!datos)continue
   fila.n++
   if(max<=.60)continue
   fila.pendientes_60++
   if(max>1.15)fila.pendientes_115++
   const [d,x,y,h,g]=datos
   const p=[x,y],muro=m.wall(p,3,true),en=zona(p)
   if(en)fila.pendientes_60_en_pieza++
   lista.push([pk,lado,...datos.map(r),muro?r(muro.d):'',muro?.id??'',r(m.height(a)),+en,+!!m.bordeZ(x,y)])
  }
 }
 if(guardar)writeFileSync(url('Transversales_'+titulo+'.csv'),lista.map(q=>q.join(';')).join('\n')+'\n')
 return fila
}
for(const [nombre,m]of [['actual',base],['ensayo',nuevo]]){
 const caso=informe[nombre]={testigos:[],laterales:[],transversales:rayos(m,nombre),contra:[contra(m,.275),contra(m,.57)]}
 for(const radio of [.275,.57])for(const extra of [.01,.06,.12,.20,.30,.45,.60,.90])for(const sentido of [-1,1]){
  const opciones=radio<.5?[1.65,4.2]:[1.48,1.9]
  for(const vel of opciones){
   caso.testigos.push(testigo(m,radio,extra,sentido,vel))
   if(radio<.5)caso.laterales.push(lateral(m,extra,sentido,vel))
  }
 }
 caso.centro=huellaRecorrido(m)
 caso.pasos_completos=caso.laterales.filter(a=>a.resultado==='Fin del recorrido.').length
 console.log(nombre,caso.centro.pasos,caso.pasos_completos,caso.transversales,caso.contra,caso.centro.actores)
}
assert.equal(informe.actual.centro.sha256_traza,informe.ensayo.centro.sha256_traza)
console.log('no terminados',informe.ensayo.laterales.filter(a=>a.resultado!=='Fin del recorrido.'))
for(const n of fuentes)assert.equal(sha(n),huellas[n],'Ha cambiado '+n)
if(guardar)writeFileSync(url('Motor.json'),JSON.stringify(informe,null,1)+'\n')
