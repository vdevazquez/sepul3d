// Motor web a 60 Hz. Solo cambian datos del suelo en memoria. Nada se escribe fuera de esta carpeta.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import pie from './Pie0817.json' with {type:'json'}
import control from './Control.json' with {type:'json'}
const url=n=>new URL(n,import.meta.url),leer=n=>readFileSync(url(n)),sha=n=>createHash('sha256').update(leer(n)).digest('hex')
const guardar=process.argv.includes('--guardar')
const cargarJSON=r=>JSON.parse(leer(r))
const raiz='../../../PrototipoWeb/',borde='../../Nube/Borde.json'
const hoy=leer(raiz+'borde.js').toString().includes('Pie0817.json')
assert.equal(control.sha256_malla,sha('Pie0817.json'))
assert.equal(control.datos['../../Nube/suelo2025.json'],sha('../../Nube/suelo2025.json'))
const fuentes=['Antecedente.json','Traza_anterior.csv','Pie0817.json','Control.json','validar.mjs','../../../Pruebas/convivencia.mjs',borde,'../../Nube/suelo2025.json',...['geo.js','borde.js','transeuntes.js','turno.js','motor.js','mision.js','control.json','contornos.json'].map(n=>raiz+n)]
const huellas=Object.fromEntries(fuentes.map(n=>[n,sha(n)]))
async function cargar(con){
 const normal=hoy===con,sufijo=normal?'':'?perfil_0817'
 let veces=0
 const recibido=hoy?url('Pie0817.json').href:url(borde).href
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
const informe={modo:'World.step y geo.move, 60 Hz, sin imagen. Mismo motor a ambos lados. Diferencia limitada al archivo de suelo.',integrado:hoy,huellas}
let interior=0,contorno=0,faltas=0,residuo=0,delta=0
for(const [i,j] of pie.celdas)for(let k=0;k<=25;k++)for(let l=0;l<=25;l++){
 const p=[j/2-152.5+k/50,152.5-i/2-l/50]
 if(zona(p)){
  interior++
  if(nuevo.bordeZ(...p)===undefined)faltas++
 }
}
for(const k of control.contorno){
 const v=pie.vertices[k],p=v.slice(0,2)
 contorno++;delta=Math.max(delta,Math.abs(nuevo.height(p)-base.height(p)))
}
for(const [x,y,z] of control.ecos_clase2)residuo=Math.max(residuo,Math.abs(nuevo.height([x,y])-z))
assert(!faltas&&residuo<.00001&&delta<.00001)
informe.verificacion={interior_con_repeticion:interior,faltas,contorno,maximo_salto_junta_m:r(delta),maximo_residuo_clase2_m:r(residuo)}
const antecedente=cargarJSON('Antecedente.json')
assert.equal(antecedente.sha256_traza,sha('Traza_anterior.csv'))
const traza=leer('Traza_anterior.csv').toString().trim().split(/\r?\n/).slice(1).map(row=>row.split(';').map(Number))
const lista=[['variante','actor','paso','x','y','pk','z','v','pendiente','d_muro','en_recorte']]
function observar(k,p,ant,m,id,t,rotulo){
 if(!ant||!p||p[0]<47.8||p[0]>53||p[1]<-3||p[1]>4.2)return
 const pk=m.main.near(p).m
 const v=m.dist(p,ant)/dt,pend=q(p,ant,m),d=m.wall(p,1.4,true)?.d??null
 if(rotulo)lista.push([rotulo,id,t,...p.map(r),r(pk),r(m.height(p)),r(v),r(pend),d===null?'':r(d),+zona(p)])
 if(!zona(p))return
 const a=k[id]??={muestras:0,pendiente_maxima:0,v_maxima:0,detenciones:0,solapes:0}
 a.muestras++
 if(v>.0001&&pend>a.pendiente_maxima)Object.assign(a,{pendiente_maxima:r(pend),xy:p.map(r),pk:r(pk),velocidad:r(v),distancia_muro:d&&r(d)})
 if(v<.04)a.detenciones++
 if(m.wall(p,.2565,true))a.solapes++
 a.v_maxima=Math.max(a.v_maxima,r(v))
}
function ronda(m,rotulo,pk=78,cars=false){
 const ruta=pk===null,data=m.spawn()
 data.lab=true
 if(ruta){data.entry=8.24;data.m=m.main.at(data.entry);data.ma=1.28}
 else {data.entry=-1;data.p=m.pasoLab.at(pk);data.s.minuto=563.6}
 const w=new m.World(data),d=w.data,caso={pk,coches:cars,actores:{},ticks:0}
 assert(w.configure(cars,true))
 if(ruta)w.startWalk(m.main)
 const ant={}
 for(let j=0;j<(ruta?6700:60*225);j++){
  if(ruta&&[55,2820].includes(j))assert(w.act('mula',j===55?'tomar':'soltar').ok)
  w.step(dt,ruta&&j>=2880&&j<3000?{turn:j<2940?.73:-.73,look:true}:{})
  caso.ticks++
  for(const [id,p] of [['peaton0',w.vecinos.gente[0]?.p],['peaton1',w.vecinos.gente[1]?.p],['lope',w.vecinos.lope?.p],['elvira',ruta?d.p:null],['mula',ruta?d.m:null]]){
   observar(caso.actores,p,ant[id],m,id,j,pk===78&&id==='peaton0'?rotulo:null)
   ant[id]=p
  }
  if(ruta&&!w.follow){assert.equal(w.info,'Fin del recorrido.');caso.final=w.info;break}
 }
 if(ruta)assert(caso.final)
 return caso
}
// Rectas de control de los pies, sin desviar los vecinos ni cambiar sus algoritmos.
function oeste(m,rotulo){
 const controles=[]
 for(const x of [50.025,50.105,50.185,50.265,50.305])for(const sentido of [-1,1]){
  const pos=y=>[x-.068*y,y]
  const y0=sentido===1?-2.45:3.85,h=sentido*dt*1.42/Math.hypot(1,.068)
  let a=pos(y0)
  const k={}
  for(let i=1;i<=Math.floor(6.3/Math.abs(h));i++){
   const objetivo=pos(y0+i*h),p=m.move(a,objetivo,.257,true)
   assert(m.dist(p,objetivo)<1.e-6)
   observar(k,p,a,m,'oeste',i,x===50.305&&sentido===-1?rotulo:null)
   a=p
  }
  controles.push({x,sentido,...k.oeste})
 }
 return controles
}
function repetir(m,label){
 const k={}
 for(let i=1;i<traza.length;i++){
  const [t,...p]=traza[i],[t0,...ant]=traza[i-1]
  assert.equal(t,t0+1)
  observar(k,p,ant,m,'traza',t,label)
 }
 const ref=antecedente.pruebas_con_paseo_anterior[label][0].actores.peaton0
 assert(Math.abs(k.traza.pendiente_maxima-ref.pendiente_maxima)<1.e-5)
 return k.traza
}
// Cuadrícula de control de los lugares alcanzables horizontalmente por un centro de radio 0,257.
function libre(m){
 const medir=(p,h=.0001)=>Math.hypot(m.height([p[0]+h,p[1]])-m.height([p[0]-h,p[1]]),m.height([p[0],p[1]+h])-m.height([p[0],p[1]-h]))/(2*h)
 const ret={libre:{n:0,max:0},calle:{n:0,max:0},todos:{n:0,max:0}}
 for(const [i,j] of pie.celdas)for(let k=0;k<25;k++)for(let l=0;l<25;l++){
  const p=[j/2-152.49+k/50,152.49-i/2-l/50],pend=medir(p)
  const anotar=a=>{a.n++;if(pend>a.max){a.max=r(pend);a.xy=p.map(r)}}
  anotar(ret.todos)
  if(m.wall(p,.257,true)||m.invadido(p,.257))continue
  anotar(ret.libre)
  if(p[0]<=50.305-.068*p[1])anotar(ret.calle)
 }
 return ret
}
function eje(m){
 const pasos=[]
 for(const lab of [false,true])for(const sentido of [-1,1])for(const vel of [1.42,4.2]){
  const m0=sentido>0?66:76,d=vel*dt*sentido
  let a=m.main.at(m0),max=0,paradas=0
  for(let i=1;i<=Math.floor(10/Math.abs(d));i++){
    const objetivo=m.main.at(m0+i*d),p=m.move(a,objetivo,.275,lab)
    if(m.dist(p,objetivo)>.0001)paradas++
    max=Math.max(max,q(p,a,m));a=p
  }
  assert.equal(paradas,0)
  pasos.push({lab,sentido,vel,paradas,pendiente_maxima:r(max)})
 }
 return pasos
}
for(const [label,m] of [['antes',base],['ensayo',nuevo]]){
 const k=informe[label]={repeticion_anterior:repetir(m,label),gradientes:libre(m),eje:eje(m),controles_oeste:oeste(m,label),casos:[]}
 for(const pk of [78,51,94,null])k.casos.push(ronda(m,label,pk))
 k.casos.push(ronda(m,label,null,true))
 console.log(label,JSON.stringify(k.casos[0].actores),'oeste',k.controles_oeste.map(c=>c.pendiente_maxima.toFixed(3)))
}
const ref=[50.27,.33]
informe.punto_inicial={xy:ref,pk:r(base.main.near(ref).m),distancia:r(base.wall(ref,.7,true).d),z_anterior:r(base.height(ref)),z_ensayo:r(nuevo.height(ref))}
informe.alturas_contornos=cargarJSON(raiz+'contornos.json').filter(p=>p.id==='Terraza').map((p,i)=>{
 const previo=control.anclajes[i]
 return {xy:p.puntos[0],alto:p.alto,techo_necesario:r(previo.anterior+previo.alto_anterior),techo_calculado:r(nuevo.height(p.puntos[0])+p.alto)}
})
for(const n of fuentes)assert.equal(sha(n),huellas[n],'Cambió la fuente '+n)
if(guardar){
 writeFileSync(url('Motor.json'),JSON.stringify(informe,null,2)+'\n')
 writeFileSync(url('Paso.csv'),lista.map(f=>f.join(';')).join('\n')+'\n')
}
console.log(informe.verificacion,informe.punto_inicial)
