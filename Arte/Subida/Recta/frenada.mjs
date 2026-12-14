// Misma partida, mismos controles y dos motores físicos. Prueba separada de ejes y laterales.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write}from'node:fs'
import {createHash}from'node:crypto'
import {escaleraAlta}from'./recta.mjs'
import assert from'node:assert/strict'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..'),SAL=process.env.RECTA_OUT||D
const carpetas=process.argv.slice(2).filter(s=>!s.startsWith('--')).map(d=>resolve(d))
assert.equal(carpetas.length,2)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const motores=await Promise.all(carpetas.map(async d=>{
 const web=resolve(d,'PrototipoWeb')
 const M=await import(resolve(web,'motor.js')),G=await import(resolve(web,'geo.js'))
 const archivos=Object.fromEntries(['motor.js','control.json','viraje.js','geo.js','borde.js','continuidad.js','contornos.json','figuras.js','locomocion.js'].map(k=>[k,sha(resolve(web,k))]))
 return {M,G,archivos}
}))
const proyecto=leer(resolve(carpetas[1],'Pendiente.json'))
const limite=resolve(carpetas[1],'Arte/Subida/Recta/pendiente.js')
const {carreraAlta}=await import(limite)
assert.equal(proyecto.antes,motores[0].archivos['motor.js'])
assert.equal(proyecto.despues,motores[1].archivos['motor.js'])
assert.equal(proyecto.codigo,sha(limite))
for(const [k,v]of Object.entries(motores[0].archivos))if(k!=='motor.js')assert.equal(v,motores[1].archivos[k])
const eje=leer(resolve(S,'medicion_desembarco.json')),taller=leer(resolve(D,'Taller.json'))
const m=leer(resolve(D,'Perfil_recta.json')).modulos['10'],tramo=escaleraAlta(eje,m,taller)
const guardar=process.argv.includes('--guardar'),corto=process.argv.includes('--breve')
const red=x=>+x.toFixed(7),dt=1/motores[0].M.C.simulacionHz
const inicio=performance.now(),u0=process.cpuUsage()
function cuant(x){
 if(!x.length)return null
 x=x.slice().sort((a,b)=>a-b)
 return [0,.5,.95,.99,1].map(p=>red(x[Math.min(x.length-1,Math.floor(p*x.length))]))
}
function mover(modelo,r){
 const {M,G}=modelo
 const {origen,meta,dir,e,accion,lab=true}=r
 const auto=accion==='guiado',transversal=accion==='cruce'
 const p=auto&&!corto?(dir===1?G.arranqueSubida.slice():G.hill.at(G.hill.length-.3)):auto?G.hill.at(origen):transversal?tramo.mundo(e,origen):tramo.mundo(origen,e)
 const q=auto?G.hill.at(meta):transversal?tramo.mundo(e,meta):tramo.mundo(meta,e)
 if(G.wall(p,M.C.radioElvira-.0001,lab))return null
 const st=M.spawn();st.p=p;st.lab=lab;st.entry=-1;st.a=st.yaw=auto&&!corto?(dir===1?-1.145:M.bearing(p,G.hill.at(G.hill.length-2))):M.bearing(p,q)
 const w=new M.World(st)
 if(!w.configure(false,true))return null
 if(auto)w.startWalk(G.hill,dir,1.65,meta)
 const hash=createHash('sha256'),vel=[],frenada=[],banda=[],antes=[],despues=[],local=[],limpio=[],posterior=[],aceleracion=[]
 let fin=false,stop=0,n=0,prev=0,zeta,estacion,anterior
 const correr=accion==='correr'||transversal
 for(let i=0;i<6200;i++){
   const antiguo=w.data.p
   w.step(dt,auto?{}:{y:1,run:correr})
   const {t,s,e:lat}=tramo.proyectar(w.data.p)
   const avance=auto?s:transversal?lat:t,dv=(w.speed-prev)/dt
   const cl=G.onStairs(antiguo)
   hash.update(JSON.stringify([w.data.p,w.data.a,w.data.yaw,w.speed,w.data.t,w.data.m]))
   if(t>=88.198749&&t<=91.120293)banda.push(w.speed)
   else if(t<88.198749)antes.push(w.speed)
   else despues.push(w.speed)
   if(!cl&&Math.abs(lat)>1.12&&t>=85.15&&t<=93.8){
      if(dv<0){
          local.push(-dv);if(!G.wall(antiguo,.339,lab)&&!G.wall(w.data.p,.339,lab))limpio.push(-dv)
          if(zeta===undefined||-dv>zeta){zeta=-dv;estacion=[t,lat,w.speed].map(red)}
      }
      if(anterior!==undefined)aceleracion.push(Math.abs(dv-anterior))
      anterior=dv
   }
   if(dv<0)frenada.push(-dv)
   if((dir>0&&t>91.70||dir<0&&t<87.60)&&!cl)posterior.push(w.speed)
   vel.push(w.speed);prev=w.speed;n++
   if(auto&&!w.follow){fin=w.info.startsWith('Fin');break}
   if(!auto&&(meta-avance)*dir<=0){fin=true;break}
   stop=w.speed<.0001?stop+1:0
   if(stop>24)break
 }
 return {n,fin,segundos:red(n*dt),firma:hash.digest('hex'),finPos:w.data.p.map(red),velocidad:cuant(vel),enTramo:cuant(banda),antes:cuant(antes),despues:cuant(despues),
  tras:cuant(posterior),frenada:cuant(frenada),frenadaLateral:cuant(local),fueraDeMuros:cuant(limpio),variacionLateral:cuant(aceleracion),estacion}
}
const registros=[],omitidas=[]
function comparar(caso,dir,e,accion,pie,alto,lab=true){
 const origen=dir===1?pie:alto,meta=dir===1?alto:pie,r={caso,dir,e,accion,origen,meta,lab}
 const [anterior,propuesto]=motores.map(m=>mover(m,r))
 if(!anterior){assert(!propuesto);omitidas.push(r);return}
 const identico=anterior.firma===propuesto.firma
 if(['guiado','centro','base'].includes(caso))assert(identico)
 registros.push({...r,identico,anterior,propuesto})
}
for(const dir of [1,-1]){
 comparar('guiado',dir,null,'guiado',corto?86.65:0,corto?92.47:motores[0].G.hill.length)
 for(const e of [-.88,0,.88])for(const accion of ['andar','correr'])comparar('centro',dir,e,accion,86.65,92.47)
 for(const e of [-1.60,1.52])comparar('base',dir,e,'correr',86.65,92.47,false)
 for(const e of corto?[-1.60,-1.13,1.13,1.52]:[-2.35,-2.16,-1.92,-1.60,-1.33,-1.13,1.13,1.31,1.52,1.88,2.1,2.36,2.59,2.78,2.94]){
   for(const accion of ['andar','correr'])comparar('lateral',dir,e,accion,86.65,92.47)
   if(!corto)comparar('lanzada',dir,e,'correr',84.15,94.82)
 }
 for(const t of corto?[87.92,91.44]:[86.91,87.82,87.92,88.20,88.35,89.41,90.88,91.12,91.44,91.61,92.23])comparar('transversal',dir,t,'cruce',-1.6,1.92)
}
const controles={}
const {G,M}=motores[0]
const rutas={principal:G.main,paso:G.pasoLab,acceso:G.access,subida:G.hill}
for(const [id,linea]of Object.entries(rutas)){
 const c=controles[id]={estaciones:0,afectadas:0,planas:0,extremos:[]}
 for(let i=.125;i<linea.length;i+=.25){
    const p=linea.at(i)
    for(let j=0;j<8;j++){
       const dir=j*Math.PI/4
       const aplicar=h=>carreraAlta(eje,h,p,dir,M.C.correr,M.C.andar,M.C.correr,proyecto.opciones)
       c.estaciones++
       if(aplicar(G.height)<M.C.correr-.00001){
          c.afectadas++
          if(!c.extremos.length)c.extremos.push(i,i)
          c.extremos[1]=i
       }
       if(aplicar(()=>105)!==M.C.correr)c.planas++
    }
 }
 assert(!c.planas)
}
const grupos={}
for(const r of registros){
 const g=grupos[r.caso]??={n:0,antes:0,ahora:0,cambian:0,pierden:0,ganan:0}
 g.n++;g.antes+=+r.anterior.fin;g.ahora+=+r.propuesto.fin;g.cambian+=+!r.identico
 if(r.anterior.fin&&!r.propuesto.fin)g.pierden++
 if(!r.anterior.fin&&r.propuesto.fin)g.ganan++
}
const uso=process.cpuUsage(u0)
const salida={proyecto,fuentes:motores.map(k=>k.archivos),ensayo:sha(resolve(D,'frenada.mjs')),
 nota:'Metros, segundos y velocidades horizontales en m/s. La frenada lateral es el módulo de la pérdida de velocidad en m/s² sobre el movimiento admitido, fuera del eje de 1,12 m. El frenazo contra un límite físico también queda registrado. Cuantiles mínimo, mediana, p95, p99 y máximo. Estación de pico como [T,E,velocidad].',
 uso:{node:process.version,msPared:red(performance.now()-inicio),msCPU:red((uso.system+uso.user)*.001)},grupos,controles,registros,omitidas}
console.log(JSON.stringify({grupos,controles}))
if(guardar)write(resolve(SAL,'Frenada.json'),JSON.stringify(salida,null,1)+'\n')
