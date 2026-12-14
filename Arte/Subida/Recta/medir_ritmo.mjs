// Compara tres copias físicas del motor a 60 Hz. La segunda y tercera solo difieren en la cámara.
import {fileURLToPath} from 'node:url'
import {resolve,dirname} from 'node:path'
import {readFileSync as read, writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import {cpus} from 'node:os'
import assert from 'node:assert/strict'
import {ritmoDeLlegada} from './ritmo.mjs'
const D=dirname(fileURLToPath(import.meta.url)),SAL=process.env.RECTA_OUT||D
const args=process.argv.slice(2).filter(v=>!v.startsWith('--'))
assert.equal(args.length,3,'Dar rutas de tres copias, base, paso y paso con cámara.')
const raices=args.map(p=>resolve(p))
const sha=p=>createHash('sha256').update(read(p)).digest('hex')
const leer=f=>JSON.parse(read(f))
const ref=leer(resolve(raices[0],'Arte/Subida/medicion_desembarco.json'))
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=ref
const xy=(s,e)=>o.map((q,i)=>q+(s-L)*u[i]+e*v[i])
const red=x=>+x.toFixed(7)
const cuant=x=>{if(!x.length)return null;x=x.slice().sort((a,b)=>a-b);return [0,.5,.95,.99,1].map(p=>red(x[Math.min(x.length-1,Math.floor(p*x.length))]))}
const variantes=['base','paso','camara']
const motores=await Promise.all(raices.map(async (d,i)=>{
 const p=resolve(d,'PrototipoWeb')
 const M=await import(resolve(p,'motor.js')),G=await import(resolve(p,'geo.js'))
 const archivos=Object.fromEntries(['motor.js','geo.js','borde.js','continuidad.js','contornos.json','control.json'].map(k=>[k,sha(resolve(p,k))]))
 return {M,G,archivos,montaje:i?leer(resolve(d,'Montaje.json')):null}
}))
for(const {montaje:c,archivos:f} of motores.slice(1)){
 assert.equal(c.motor_anterior,motores[0].archivos['motor.js'])
 assert.deepEqual(c.fuentes,f)
 for(const [k,h] of Object.entries(f))if(k!=='motor.js')assert.equal(h,motores[0].archivos[k])
 assert.deepEqual(c.tramo,motores[1].montaje.tramo)
 assert.deepEqual(c.paso,motores[1].montaje.paso)
}
const {tramo,montaje,paso}=motores[1].montaje
const {cuadro}=ritmoDeLlegada(ref,tramo,paso)
const {inferior,superior,izquierda,derecha}=tramo
const pruebas=[],omisiones=[],colecta=variantes.map(()=>({saltos:[],costes:[],medidas:[],movimiento:[],andar:[],correr:[],auto:[]}))
const perfil=leer(resolve(D,'Perfil_recta.json')).modulos['10']
function cotaSuperpuesta(c){
 const {t,e}=cuadro(c.position)
 if(e<derecha||e>izquierda||t<88.12||t>91.2)return -Infinity
 for(const [x,z]of perfil.cota_frentes_de_arriba_abajo)if(t>=x)return z
 return perfil.z_inferior
}
function simular(r,j){
 const {M,G}=motores[j],{e,sentido,accion}=r
 const auto=accion==='auto',corre=accion==='correr'
 const inicio=sentido===1?86.65:92.47,meta=sentido===1?92.47:86.65,dt=1/M.C.simulacionHz
 const p=auto?G.hill.at(inicio):xy(inicio,e),q=auto?G.hill.at(meta):xy(meta,e)
 if(G.wall(p,M.C.radioElvira-.0001,true))return null
 const st=M.spawn();st.p=p;st.lab=true;st.entry=-1;st.a=st.yaw=M.bearing(p,q)
 const w=new M.World(st)
 if(!w.configure(false,true))return null
 w.updateNPCs()
 if(auto)w.startWalk(G.hill,sentido,1.65,meta)
 const suma=createHash('sha256'),vel=[],datos=colecta[j],entrada=[]
 let prev=null,n=0,parado=0,fin=false,pared=0,camaraBaja=0,bajoN10=0,salto=0,fuertes=0,hombro=0,cambios=0,exceso=0,err=0,nLateral=0
 let finXY,peak,menorAltura=Infinity,velAnterior=0,acelMax=0
 for(let i=0;i<1300;i++){
   const tick=performance.now()
   w.step(dt,auto?{}:{y:1,run:corre})
   datos.movimiento.push((performance.now()-tick)*1000)
   const {t,e:l}=cuadro(w.data.p)
   const pos=t+tramo.k*l,z=G.height(w.data.p)
   suma.update(JSON.stringify([w.data.p,w.data.a,w.data.yaw,w.data.m,w.data.ma,w.vel,w.speed]))
   if(t>=inferior&&t<=superior&&l>=derecha&&l<=izquierda){
     vel.push(w.speed);datos[accion].push(w.speed)
     const limite=corre?(paso.rapida??.65):(paso.normal??.35)
     if(w.speed>limite+1e-5)exceso++
     if(!G.onStairs(w.data.p))nLateral++
   }
   acelMax=Math.max(acelMax,Math.abs(w.speed-velAnterior)/dt);velAnterior=w.speed
   const c0=performance.now(),c=w.camera(dt,false,false)
   datos.costes.push((performance.now()-c0)*1000)
   if(G.wall(c.position,.12,true,c.z))pared++
   menorAltura=Math.min(menorAltura,c.z-G.height(c.position))
   if(c.z<G.height(c.position)+.12)camaraBaja++
   if(c.z<cotaSuperpuesta(c)+.12)bajoN10++
   if(c.shoulder)hombro++
   if(prev){
      const d=Math.hypot(G.dist(c.position,prev.position),c.z-prev.z)
      datos.saltos.push(d)
      if(d>salto){salto=d;peak=[i,pos,l].map(red)}
      if(d>.27)fuertes++
      if(c.shoulder!==prev.shoulder)cambios++
   }
   datos.medidas.push(Math.hypot(G.dist(c.position,w.data.p),c.z-z-1.38))
   prev=c;n++;finXY=[pos,l].map(red)
   if(!auto&&(meta-pos)*sentido<=0){fin=true;break}
   if(auto&&!w.follow){fin=w.info.startsWith('Fin');break}
   parado=w.speed<.0001?parado+1:0
   if(parado>24)break
 }
 suma.update(JSON.stringify(w.data))
 return {fin,n,finXY,huella:suma.digest('hex'),duracion_s:red(n*dt),zona_s:red(vel.length*dt),velocidad_m_s:cuant(vel),exceso,nLateral,aceleracion_m_s2:red(acelMax),
   camara:{pared,camaraBaja,bajoN10,menorAltura:red(menorAltura),salto:red(salto),peak,fuertes,hombro,cambios}}
}
const t0=performance.now(),u0=process.cpuUsage()
for(const sentido of [1,-1])for(const e of [-1.88,-1.6,-1.24,-.87,0,.77,1.52,2.1,null])for(const accion of e===null?['auto']:['andar','correr']){
 const r={e,sentido,accion}
 const k=pruebas.length%3
 for(const j of [k,(k+1)%3,(k+2)%3])r[variantes[j]]=simular(r,j)
 if(!r.base){assert(!r.camara&&!r.paso);omisiones.push({e,sentido,accion});continue}
 assert.equal(r.paso.huella,r.camara.huella)
 pruebas.push(r)
}
const uso=process.cpuUsage(u0),resumen={}
for(const [j,k] of variantes.entries()){
 const grupo=pruebas.map(p=>p[k]),datos=colecta[j]
 const sumar=f=>grupo.reduce((a,v)=>a+f(v),0)
 const segundos=accion=>cuant(pruebas.filter(p=>p.accion===accion).map(p=>p[k].duracion_s))
 resumen[k]={trayectos:grupo.length,completos:sumar(x=>+x.fin),pasos:sumar(x=>x.n),enBanda:datos.andar.length+datos.correr.length+datos.auto.length,
  fueraCentro:sumar(x=>x.nLateral),exceso:sumar(x=>x.exceso),andar:cuant(datos.andar),correr:cuant(datos.correr),asistencia:cuant(datos.auto),
  segundosAndando:segundos('andar'),segundosCorriendo:segundos('correr'),segundosAsistido:segundos('auto'),
  salto:cuant(datos.saltos),distancia:cuant(datos.medidas),errores:sumar(x=>x.camara.pared+x.camara.camaraBaja),
  bajoN10:sumar(x=>x.camara.bajoN10),fuertes:sumar(x=>x.camara.fuertes),hombro:sumar(x=>x.camara.hombro),cambios:sumar(x=>x.camara.cambios),
  paso_us:cuant(datos.movimiento),camara_us:cuant(datos.costes)}
}
const salida={fuente:sha(resolve(D,'medir_ritmo.mjs')),origen:motores[0].archivos,versiones:motores.slice(1).map(m=>m.montaje),
 unidades:'Metros, segundos, velocidades en m/s y tiempos de cálculo en microsegundos. Cuantiles mínimo, mediana, p95, p99 y máximo. Exceso por superar el ritmo de ensayo dentro de la banda. Fuertes si se desplaza la cámara más de 27 cm entre dos lecturas a 60 Hz. Huella SHA-256 de movimiento y partida completa al final.',
 equipo:{node:process.version,cpu:cpus()[0].model,msPared:red(performance.now()-t0),msCPU:red((uso.system+uso.user)*.001)},
 resumen,omisiones,pruebas}
console.log(JSON.stringify(resumen))
if(process.argv.includes('--guardar'))write(resolve(SAL,'Ritmo.json'),JSON.stringify(salida,null,1)+'\n')
