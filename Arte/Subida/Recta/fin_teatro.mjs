// Fin de la guía de bajada. El movimiento se calcula en ambas copias del motor.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const D=dirname(fileURLToPath(import.meta.url)),SAL=process.env.RECTA_OUT||D
const dirs=process.argv.slice(2).filter(s=>!s.startsWith('--')).map(d=>resolve(d))
assert.equal(dirs.length,2)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const motores=await Promise.all(dirs.map(async d=>{
 const web=resolve(d,'PrototipoWeb')
 const M=await import(resolve(web,'motor.js')),G=await import(resolve(web,'geo.js'))
 const archivos=Object.fromEntries(['motor.js','control.json','viraje.js','geo.js','borde.js','continuidad.js','contornos.json','distancia.js'].map(k=>[k,sha(resolve(web,k))]))
 return {M,G,archivos}
}))
for(const [k,v]of Object.entries(motores[0].archivos))if(k!=='motor.js')assert.equal(v,motores[1].archivos[k])
const dt=1/motores[0].M.C.simulacionHz,guardar=process.argv.includes('--guardar'),corto=process.argv.includes('--breve')
const inicio=performance.now(),u0=process.cpuUsage()
const red=x=>+x.toFixed(7)
const distancia=(q,v)=>Math.hypot(motores[0].G.dist(q.position,v.position),q.z-v.z)
const partida=w=>[...w.data.p,w.data.a,w.data.yaw,w.speed,w.data.t,...w.data.m,w.data.ma,w.data.pitch,w.data.zoom]
const tabla=[]
function nueva(){return {n:0,oculta:0,cambios:0,fuerte:0,baja:0,pared:0,max:0,angular:0,salida:null,final:null}}
function caso(r){
 const {zoom,pitch,lenta,primera=false,lab=true}=r
 const mundo=motores.map(({M,G})=>{
   const origen=G.hill.at(6.9),meta=G.hill.at(6.2)
   assert(!G.wall(origen,M.C.radioElvira-.0001,lab))
   const st=M.spawn();st.p=origen;st.lab=lab;st.entry=-1
   st.a=st.yaw=M.bearing(origen,meta);st.zoom=zoom;st.pitch=pitch
   const w=new M.World(st)
   assert(w.configure(false,true));w.updateNPCs()
   w.startWalk(G.hill,-1,1.65,0)
   return w
 })
 const medida=[nueva(),nueva()],huella=createHash('sha256')
 let prev,fin,cambios=0
 for(let i=0;i<900;i++){
   for(const w of mundo)w.step(dt,{})
   const datos=mundo.map(partida)
   if(!datos[0].every((v,k)=>v===datos[1][k]))throw Error('Diferencia en el movimiento '+JSON.stringify([r,i,datos]))
   const P=mundo[0].data.p,{m}=motores[0].G.hill.near(P)
   huella.update(JSON.stringify(datos[0]))
   const vistas=mundo.map(w=>w.camera(dt,primera,lenta))
   if(fin===undefined&&!mundo[0].follow){assert(mundo[0].info.startsWith('Fin'));fin=i}
   if(distancia(...vistas)>1.e-8)cambios++
   for(const [j,h]of vistas.entries()){
     const {G}=motores[j],q=medida[j]
     q.n++;q.oculta+=+h.shoulder
     if(h.z<G.height(h.position)+.12)q.baja++
     if(G.wall(h.position,.12,lab,h.z))q.pared++
     if(prev){
        if(h.shoulder!==prev[j].shoulder)q.cambios++
        const salto=distancia(h,prev[j]),angulo=Math.abs(h.pitch-prev[j].pitch)
        if(salto>.27)q.fuerte++
        if(i===fin)q.salida=red(salto)
        if(salto>q.max){q.max=salto;q.pico=[i,red(m)]}
        if(angulo>q.angular)q.angular=angulo
     }
     if(i===fin+48)q.final=[...h.position,h.z,h.pitch,h.yaw].map(red)
   }
   prev=vistas
   if(i===fin+48)break
 }
 assert(Number.isInteger(fin))
 for(const m of medida){m.max=red(m.max);m.angular=red(m.angular)}
 tabla.push({...r,fin,cambios,huella:huella.digest('hex'),origen:medida[0],margen:medida[1]})
}
for(const lenta of [false,true]){
 for(const [zoom,pitch]of corto?[[3.65,.225],[5.9,-.08]]:[[1.15,.225],[2.45,.16],[3.65,.225],[3.65,-.08],[3.65,.46],[4.90,.225],[5.9,.225],[5.9,-.08],[5.9,.46]])caso({zoom,pitch,lenta})
 caso({zoom:3.65,pitch:.225,lenta,primera:true})
 caso({zoom:3.65,pitch:.225,lenta,lab:false})
}
function totales(k,t){
 const a=t.map(r=>r[k]),sumar=k=>a.reduce((s,p)=>s+p[k],0)
 const maximo=k=>Math.max(...a.map(p=>p[k]??0))
 return {pasos:sumar('n'),oculta:sumar('oculta'),cambios:sumar('cambios'),fuerte:sumar('fuerte'),
   pared:sumar('pared'),baja:sumar('baja'),paso:maximo('max'),angular:maximo('angular'),salida:maximo('salida')}
}
const series=Object.fromEntries(['exterior','ocular','base','total'].map(k=>{
 const t=k==='total'?tabla:tabla.filter(x=>x.primera?k==='ocular':x.lab===false?k==='base':k==='exterior')
 return [k,{casos:t.length,cambios:t.reduce((s,r)=>s+r.cambios,0),origen:totales('origen',t),margen:totales('margen',t)}]
}))
const uso=process.cpuUsage(u0)
const salida={fuentes:motores.map(b=>b.archivos),protocolo:'Desde m 6,9 de la guía de bajada hasta 48 cuadros tras la devolución del control, a 60 Hz. Metros y radianes. La salida mide el cuadro en que termina la guía.',
 equipo:{node:process.version,msPared:red(performance.now()-inicio),msCPU:red((uso.system+uso.user)*.001)},series,tabla}
console.log(JSON.stringify(series))
if(guardar)write(resolve(SAL,'Teatro.json'),JSON.stringify(salida,null,1)+'\n')
