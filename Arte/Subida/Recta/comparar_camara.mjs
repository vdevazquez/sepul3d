// Contraste en memoria, cámara activa y propuesta sobre cada estado de simulación.
import {fileURLToPath,pathToFileURL}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write,existsSync as existe}from'node:fs'
import {createHash}from'node:crypto'
import {registerHooks}from'node:module'
import {cpus}from'node:os'
import {gzipSync}from'node:zlib'
import assert from'node:assert/strict'
import {reservar}from'./enfoque.mjs'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const WEB=resolve(S,'../../PrototipoWeb'),SAL=process.env.RECTA_OUT||D
const fuente=k=>existe(resolve(SAL,k))?resolve(SAL,k):resolve(D,k)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const ref=leer(resolve(S,'medicion_desembarco.json'))
const opt=reservar(leer(resolve(S,'Ladera/Techo.json')),ref,JSON.parse(process.env.ENFOQUE||'{}'),leer(resolve(S,'mobiliario_pretil.json')))
const motor=resolve(WEB,'motor.js'),actual=pathToFileURL(motor).href
const base=await import(actual)
globalThis.anticipacionRecta=opt.anticipar
const fisica=process.env.MOTOR_LENTE?resolve(process.env.MOTOR_LENTE):null
const hook=fisica?null:registerHooks({load(u,c,next){
 if(u!==actual+'?estudioRecta')return next(u,c)
 const fuente=read(motor,'utf8')
 const clave='if(ladera)fraction=resguardo.retirar(d.p,eye,target,endY,fraction,ramaje,pitch)'
 assert(fuente.includes(clave))
 return {format:'module',source:fuente.replace(clave,clave+'\n  if(ladera)fraction=globalThis.anticipacionRecta(d.p,eye,target,endY,fraction,ramaje,height,dt,this.rectaLocal??={},resguardo,pitch,this.arm,length)'),shortCircuit:true}
}})
const cambio=await import(fisica?resolve(fisica,'PrototipoWeb/motor.js'):actual+'?estudioRecta')
const {height,wall,hill,dist}=await import(resolve(WEB,'geo.js'))
hook?.deregister()
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=ref
const xy=(s,e)=>o.map((q,i)=>q+(s-L)*u[i]+e*v[i])
const se=p=>[L+(p[0]-o[0])*u[0]+(p[1]-o[1])*u[1],(p[0]-o[0])*v[0]+(p[1]-o[1])*v[1]]
const red=x=>+x.toFixed(7),rms=x=>Math.sqrt(x.reduce((s,p)=>s+p*p,0)/x.length)
const pct=(x,p)=>x.length?x[Math.min(x.length-1,Math.floor(p*x.length))]:null
const cuant=x=>{if(!x.length)return null;x=x.slice().sort((a,b)=>a-b);return [0,.5,.95,.99,.999,1].map(p=>red(pct(x,p)))}
const dt=1/base.C.simulacionHz
const perfil=leer(fuente('Perfil_recta.json'))
const version=perfil.modulos['10'],fk=version.k
function cotaSuperpuesta(c){
 const [s,e]=se(c.position),t=s-fk*e
 if(e< -2.165||e>2.866||t<88.12||t>91.2)return -Infinity
 for(const [x,z]of version.cota_frentes_de_arriba_abajo)if(t>=x)return z
 return version.z_inferior
}
const extra=process.argv.includes('--adicional'),largo=process.argv.includes('--completo'),archivar=process.argv.includes('--detalle')
const pruebas=[],muestras=[],perfiles=['anterior','ensayo'],detalle=[],omisiones=[]
const tiempoInicial=performance.now(),u0=process.cpuUsage()
function registrar(r){
 const {e,dir,alta,lenta,caso,s,pitch,zoom,primera=false}=r
 const giro=caso==='giro'
 const inicio=giro?s:dir===1?86.65:92.47,meta=dir===1?92.47:86.65,auto=e===null
 const p=auto?hill.at(inicio):xy(inicio,e)
 const q=auto?hill.at(meta):xy(meta,e+(r.oblicua??0))
 if(wall(p,base.C.radioElvira-.0001,true)){omisiones.push(r);return}
 const st=base.spawn();st.p=p;st.lab=true;st.entry=-1;st.a=st.yaw=base.bearing(p,q)
 if(pitch!==undefined)st.pitch=pitch
 if(zoom!==undefined)st.zoom=zoom
 const w=new base.World(st)
 if(!w.configure(false,true)){omisiones.push(r);return}
 w.updateNPCs()
 if(auto)w.startWalk(hill,dir,1.65,meta)
 // Cada controlador posee su propia temporización, su brazo y su inclinación.
 // Ambos reciben la misma simulación, sin cambiar el orden del movimiento.
 const otro=Object.assign(Object.create(cambio.World.prototype),w)
 const medir=()=>({prev:null,n:0,choques:0,cerca:0,baja:0,hombro:0,cambios:0,bajoN10:0,pico:0,posicion:null,fuertes:0,datos:[],tiempo:[],distancia:[]})
 const anterior=medir(),ensayo=medir(),dos=[anterior,ensayo]
 let n=0,fin=false,stop=0,diferencias=0
 const idx=pruebas.length
 for(let i=0;i<1100;i++){
   w.step(dt,giro?{turn:dir*Math.PI/2}:auto?{}:{y:1,run:alta})
   const libre=se(w.data.p)
   otro.follow=w.follow;otro.panTarget=w.panTarget;otro.speed=w.speed;otro.ms=w.ms;otro.data=w.data
   const vistas=[]
   for(const j of [i&1,1-(i&1)]){
      const o=j?otro:w,v=dos[j]
      const tick=performance.now()
      const c=o.camera(dt,primera,lenta)
      v.tiempo.push((performance.now()-tick)*1000)
      vistas[j]=c
      const z=height(c.position),bajo=cotaSuperpuesta(c)
      if(wall(c.position,.12,true,c.z))v.choques++
      if(c.z<z+.12)v.baja++
      if(c.z<bajo+.12)v.bajoN10++
      if(c.shoulder)v.hombro++
      if(v.prev){
         if(c.shoulder!==v.prev.shoulder)v.cambios++
         const salto=Math.hypot(dist(c.position,v.prev.position),c.z-v.prev.z)
         v.datos.push(salto)
         if(salto>.27)v.fuertes++
         if(salto>v.pico){v.pico=salto;v.posicion=[i,...libre,...se(c.position),c.z,c.yaw,c.pitch].map(red)}
      }
      v.distancia.push(Math.hypot(dist(c.position,w.data.p),c.z-height(w.data.p)-1.38))
      v.prev=c;v.n++
   }
   const [a,b]=vistas
   if(a.position[0]!==b.position[0]||a.position[1]!==b.position[1]||a.z!==b.z||a.yaw!==b.yaw||a.pitch!==b.pitch||a.shoulder!==b.shoulder)diferencias++
   if(archivar)detalle.push([idx,n,...w.data.p,height(w.data.p),...b.position,b.z,b.yaw,b.pitch,+b.shoulder].map(red))
   n++
   if(giro&&i>=239){fin=true;break}
   if(!giro&&!auto&&(meta-libre[0])*dir<=0){fin=true;break}
   if(auto&&!w.follow){fin=w.info.startsWith('Fin');break}
   stop=w.speed<.0001?stop+1:0
   if(!giro&&stop>24)break
 }
 const fila={...r,fin,n,diferencias}
 for(let j=0;j<2;j++){
    const {prev,datos,tiempo,distancia,...v}=dos[j]
    fila[perfiles[j]]={...v,pico:red(v.pico),p95:cuant(datos)[2],mediana_brazo:cuant(distancia)[1]}
 }
 pruebas.push(fila)
 muestras.push({caso,anterior,ensayo})
}
if(extra){
 // Serie de confirmación fuera de los desplazamientos y focales del ajuste.
 // Hacia la banda de copas se concentran los casos de presión rápida.
 let semilla=4765
 function azar(){
   semilla=(Math.imul(1664525,semilla)+1013904223)>>>0
   return semilla/4294967296
 }
 for(const dir of [1,-1])for(let n=0;n<128;n++){
    const e=red(n%4===0?-1.05+3*azar():-1.91+.87*azar())
    const oblicua=red((azar()-.5)*.24)
    const pitch=red(-.16+.59*azar()),zoom=red(2.42+2.42*azar())
    registrar({e,dir,alta:n%11!==1,lenta:azar()<.47,caso:'adicional',pitch,zoom,oblicua})
 }
}else{
for(const dir of [1,-1])for(const lenta of [false,true]){
 for(const e of [-1.6,-.87,0.,.77,1.52,2.1])for(const alta of [false,true])registrar({e,dir,alta,lenta,caso:'referencia'})
 registrar({e:null,dir,alta:false,lenta,caso:'asistencia'})
}
if(largo){
 for(const dir of [1,-1]){
   for(const e of [-1.88,-1.69,-1.45,-1.24,-1.08,-.75,-.53,-.23,.27,1.35,1.91]){
      registrar({e,dir,alta:true,lenta:false,caso:'intercalada'})
      for(const [pitch,zoom]of [[.08,2.45],[.36,4.90],[-.11,4.1]])registrar({e,dir,alta:true,lenta:pitch<.1,caso:'zoom',pitch,zoom})
   }
   for(const s of [86.35,87.24,88.36,89.35,90.23,91.12])for(const e of [-1.7,-1.31,-.88,0.,1.4]){
      registrar({e,dir,s,alta:false,lenta:dir===-1,caso:'giro'})
   }
   for(const e of [-1.6,0.,1.52,null])registrar({e,dir,alta:false,lenta:false,caso:'ocular',primera:true})
 }
}
}
const elapsed=performance.now()-tiempoInicial,uso=process.cpuUsage(u0)
function agrupar(f){
 const datos=muestras.filter(f),pasos=pruebas.filter(f)
 const r={n:pasos.length,fin:pasos.filter(x=>x.fin).length,pasos:pasos.reduce((s,p)=>s+p.n,0),diferencias:pasos.reduce((s,p)=>s+p.diferencias,0)}
 for(const k of perfiles){
    const suma=key=>datos.reduce((s,p)=>s+p[k][key],0)
    const saltos=datos.flatMap(p=>p[k].datos)
    r[k]={choques:suma('choques'),baja:suma('baja'),bajoN10:suma('bajoN10'),hombro:suma('hombro'),cambios:suma('cambios'),fuertes:suma('fuertes'),
      saltos_m:cuant(saltos),rms_m:red(rms(saltos)),distancia_m:cuant(datos.flatMap(p=>p[k].distancia)),
      coste_us:cuant(datos.flatMap(p=>p[k].tiempo))}
 }
 return r
}
const series=Object.fromEntries([...new Set(pruebas.map(p=>p.caso))].map(k=>[k,agrupar(x=>x.caso===k)]))
series.total=agrupar(()=>true)
console.log(JSON.stringify(series))
const datos={motor:sha(motor),codigo:sha(resolve(D,'enfoque.mjs')),capas:sha(resolve(S,'Ladera/Techo.json')),controles:sha(resolve(WEB,'control.json')),opciones:process.env.ENFOQUE||'{}',
 unidades:'Metros, segundos y coste de llamada de cámara en microsegundos. Cuantiles mínimo, mediana, p95, p99, p99,9 y máximo. Fuerte es un desplazamiento mayor que 27 cm entre dos lecturas a 60 Hz. Posición de pico como [paso,S,E,S cámara,E cámara,Z local,rumbo,inclinación]. Bajo N10 compara la cota con los planos de huellas sin redondear cantos, dentro de T 88,12 a 91,20. El juego permanece en la rasante activa.',
 equipo:{node:process.version,cpu:cpus()[0].model,ms_de_pared:red(elapsed),ms_cpu:red((uso.system+uso.user)*.001)},nodos:opt.puntos()?.length,
 series,omisiones,pruebas}
if(fisica){
 datos.montaje=sha(resolve(fisica,'PrototipoWeb/motor.js'))
 datos.codigo=sha(resolve(fisica,'Arte/Subida/Recta/lente.js'))
 datos.nodos=undefined
 datos.opciones='Dos copias físicas con y sin reservarLente. Mismas entradas de movimiento.'
 datos.fuentes=Object.fromEntries(['viraje.js','distancia.js','geo.js','borde.js','control.json'].map(f=>{
   const origen=sha(resolve(WEB,f))
   assert.equal(origen,sha(resolve(fisica,'PrototipoWeb',f)))
   return [f,origen]
 }))
}
if(process.argv.includes('--guardar'))write(resolve(SAL,extra?'Giros_adicionales.json':largo?'Giros_recta.json':'Giros_cortos.json'),JSON.stringify(datos,null,1)+'\n')
if(archivar)write(resolve(SAL,extra?'Giros_adicionales.json.gz':'Giros_recta.json.gz'),gzipSync(JSON.stringify(detalle),{level:6}))
