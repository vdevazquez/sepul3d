// Guías completas y entrada/salida de la cámara especial de El Salvador en dos copias físicas.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write}from'node:fs'
import {createHash}from'node:crypto'
import {cpus}from'node:os'
import assert from'node:assert/strict'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..'),SAL=process.env.RECTA_OUT||D
const dirs=process.argv.slice(2).filter(s=>!s.startsWith('--')).map(d=>resolve(d))
assert.equal(dirs.length,2)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const motores=await Promise.all(dirs.map(async d=>{
 const web=resolve(d,'PrototipoWeb')
 const M=await import(resolve(web,'motor.js')),G=await import(resolve(web,'geo.js'))
 const archivos=Object.fromEntries(['motor.js','control.json','viraje.js','geo.js','borde.js','continuidad.js','contornos.json','distancia.js'].map(k=>[k,sha(resolve(web,k))]))
 return {M,G,archivos}
}))
const {resguardo}=await import(resolve(dirs[1],'Arte/Subida/Ladera/camara.js'))
for(const [k,v]of Object.entries(motores[0].archivos))if(k!=='motor.js')assert.equal(v,motores[1].archivos[k])
const {extremo:[x0,y0],longitud_eje_m:L,direccion_ascendente:[a,b],normal_positiva:[c,d]}=leer(resolve(S,'medicion_desembarco.json'))
const se=([x,y])=>[L+(x-x0)*a+(y-y0)*b,(x-x0)*c+(y-y0)*d]
const xy=(s,e)=>[x0+(s-L)*a+e*c,y0+(s-L)*b+e*d]
const guardar=process.argv.includes('--guardar'),corto=process.argv.includes('--breve')
const red=x=>+x.toFixed(7),dt=1/motores[0].M.C.simulacionHz
const inicio=performance.now(),u0=process.cpuUsage()
const caras=['origen','margen']
const {G}=motores[0]
const tabla=[],omisiones=[]
const id=x=>[...x.position,x.z,x.yaw,x.pitch,x.arm,x.shoulder,x.presencia]
const distancia=(q,v)=>Math.hypot(G.dist(q.position,v.position),q.z-v.z)
const partida=w=>[...w.data.p,w.data.a,w.data.yaw,w.speed,w.data.t,...w.data.m,w.data.ma,w.data.pitch,w.data.zoom]
function nueva(){
 return {n:0,oculta:0,cambios:0,fuerte:0,baja:0,pared:0,redibujo:0,peor:{},muestra:{},picos:[],perfil:[]}
}
function anotar(q,k,v,i,s,e){
 if(!(k in q.peor)||v>q.peor[k]){q.peor[k]=v;q.muestra[k]=[i,s,e].map(red)}
}
function resumen({picos,perfil,peor,...b}){
 const cuant=x=>{x.sort((a,b)=>a-b);return [0,.5,.95,.99,1].map(p=>red(x[Math.min(x.length-1,Math.floor(p*x.length))]))}
 return {...b,peor:Object.fromEntries(Object.entries(peor).map(([k,v])=>[k,red(v)])),salto:cuant(picos),brazo:cuant(perfil)}
}
function caso({dir,modo,e=0,s=0,primera=false,lenta=false,capas=1,lab=true}){
 const guia=modo==='guia',giro=modo==='giro',tramo=modo==='cruce'
 const r={dir,modo,e,s,primera,lenta,capas,lab}
 const mundo=motores.map(({M,G})=>{
   const origen=guia?(dir===1?G.arranqueSubida.slice():G.hill.at(G.hill.length-.3)):giro?xy(s,e):xy(dir===1?85.75:92.47,e)
   const meta=guia?G.hill.at(dir===1?G.hill.length:0):xy(dir===1?92.47:85.75,e)
   if(G.wall(origen,M.C.radioElvira-.0001,lab))return
   const st=M.spawn();st.p=origen;st.lab=lab;st.entry=-1
   st.a=st.yaw=guia?(dir===1?-1.145:M.bearing(origen,G.hill.at(G.hill.length-2))):M.bearing(origen,meta)
   const w=new M.World(st)
   if(!w.configure(false,true))return
   w.layers=capas;w.updateNPCs()
   if(guia)w.startWalk(G.hill,dir,1.65,dir===1?G.hill.length:0)
   return w
 })
 if(!mundo.every(Boolean)){assert(!mundo.some(Boolean));omisiones.push(r);return}
 const q={origen:nueva(),margen:nueva()}
 const huella=createHash('sha256')
 let prev,antes,cuadros=0,parada=0,fin=false,cambios=0,fuera=0,rango=[],externa=[]
 for(let i=0;i<6200;i++){
   const mando=guia?{}:giro?{turn:dir*Math.PI/2}:{y:1,run:true}
   for(const w of mundo){
     if(giro){
       // Un cuarto de vuelta hacia la pared, rueda al mínimo y recuperación del encuadre.
       w.data.zoom=i<28?4.1:i<90?1.15:i<175?5.9:3.64
       w.data.pitch=.11+.195*Math.sin(i*Math.PI/120)
     }
     w.step(dt,mando)
   }
   const datos=mundo.map(partida)
   if(!datos[0].every((v,k)=>v===datos[1][k]))throw Error('Diferencia en el movimiento '+JSON.stringify([r,i,datos]))
   const P=mundo[0].data.p,[l,b]=se(P)
   const conjunta=lab&&!primera&&!!resguardo.proximidad(P)
   const cambio=antes!==undefined&&antes!==conjunta
   huella.update(JSON.stringify(datos[0]))
   const vistas=mundo.map(w=>w.camera(dt,primera,lenta))
   if(cambio)externa.push([i,red(l),+conjunta])
   for(const [j,h]of vistas.entries()){
     const m=q[caras[j]]
     m.n++
     if(h.shoulder)m.oculta++
     if(h.z<G.height(h.position)+.12)m.baja++
     if(G.wall(h.position,.12,lab,h.z))m.pared++
     m.perfil.push(h.arm)
     if(prev){
        if(h.shoulder!==prev[j].shoulder)m.cambios++
        const salto=distancia(h,prev[j]),pitch=Math.abs(h.pitch-prev[j].pitch)
        if(salto>.27)m.fuerte++
        m.picos.push(salto)
        anotar(m,'paso',salto,i,l,b)
        anotar(m,'angulo',pitch,i,l,b)
        if(cambio){
           anotar(m,'umbral',salto,i,l,b)
           anotar(m,'entrada',pitch,i,l,b)
        }
     }
     if(i%13===0||cambio){
       const g=mundo[j].camera(0,primera,lenta)
       m.redibujo++
       anotar(m,'repetida',distancia(g,h),i,l,b)
     }
   }
   if(!id(vistas[0]).every((v,k)=>v===id(vistas[1])[k])){
      if(!conjunta)fuera++
      cambios++;rango.push(l)
   }
   cuadros++;prev=vistas;antes=conjunta
   if(guia&&!mundo[0].follow){fin=mundo[0].info.startsWith('Fin');break}
   if(giro&&i===239){fin=true;break}
   if(tramo&&(dir===1?l>=92.47:l<=85.75)){fin=true;break}
   parada=mundo[0].speed<=.0001?parada+1:0
   if(tramo&&parada>24)break
 }
 tabla.push({...r,fin,huella:huella.digest('hex'),cuadros,segundos:red(dt*cuadros),cambios,fuera,
          intervalo:cambios?[red(Math.min(...rango)),red(Math.max(...rango))]:null,externa,
          origen:resumen(q.origen),margen:resumen(q.margen)})
}
for(const dir of [1,-1]){
 if(!corto)caso({dir,modo:'guia'})
 for(const e of [-1.6,0,1.52]){
   for(const capas of [0,1])caso({dir,e,modo:'cruce',capas})
   if(e===0){
     caso({dir,e,modo:'cruce',primera:true})
     caso({dir,e,modo:'cruce',lab:false})
   }
   for(const s of corto?[88.35]:[86.7,88.36,89.35,90.23,91.12])caso({dir,e,modo:'giro',s,lenta:dir===-1})
 }
}
function totales(k,t){
 const a=t.map(r=>r[k])
 const sumar=k=>a.reduce((s,p)=>s+p[k],0)
 const maximo=k=>Math.max(...a.map(p=>p.peor[k]??0))
 return {pasos:sumar('n'),oculta:sumar('oculta'),cambios:sumar('cambios'),fuerte:sumar('fuerte'),
   pared:sumar('pared'),baja:sumar('baja'),redibujo:sumar('redibujo'),
   maximos:Object.fromEntries(['paso','angulo','umbral','entrada','repetida'].map(k=>[k,maximo(k)]))}
}
const series=Object.fromEntries([...new Set(tabla.map(r=>r.modo)),'total'].map(k=>{
 const t=k==='total'?tabla:tabla.filter(x=>x.modo===k)
 return [k,{casos:t.length,fin:t.filter(r=>r.fin).length,cambios:t.reduce((s,r)=>s+r.cambios,0),fuera:t.reduce((s,r)=>s+r.fuera,0),origen:totales('origen',t),margen:totales('margen',t)}]
}))
const uso=process.cpuUsage(u0)
const salida={fuentes:motores.map(b=>b.archivos),lente:sha(resolve(dirs[1],'Arte/Subida/Recta/lente.js')),
 protocolo:'Movimiento en dos mundos independientes. Picos de distancia en m y cabeceo en radianes. Exterior se refiere a la activación del controlador en la ladera. Cuantiles mínimo, mediana, p95, p99 y máximo. Giro con rueda de 1,15 a 5,90 m.',
 equipo:{node:process.version,cpu:cpus()[0].model,msPared:red(performance.now()-inicio),msCPU:red((uso.system+uso.user)*.001)},series,tabla,omisiones}
console.log(JSON.stringify(series))
if(guardar)write(resolve(SAL,'Salir.json'),JSON.stringify(salida,null,1)+'\n')
