// Posturas de Elvira en la zona con gradas. Variante solo para recta, sin cambios de ritmo ni giros en marcha.
import {fileURLToPath,pathToFileURL}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write,existsSync as existe}from'node:fs'
import {createHash}from'node:crypto'
import {registerHooks}from'node:module'
import {cpus}from'node:os'
import assert from'node:assert/strict'
import {superficie,compas}from'./compas.mjs'
import {adaptarAnclajes}from'./anclajes.mjs'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const WEB=resolve(S,'../../PrototipoWeb'),SAL=process.env.RECTA_OUT||D
const fuente=k=>existe(resolve(SAL,k))?resolve(SAL,k):resolve(D,k)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const T=await import(resolve(WEB,'node_modules/three/build/three.module.js'))
const original=resolve(WEB,'figuras.js'),url=pathToFileURL(original).href
const hook=registerHooks({load(u,c,next){
 if(u!==url)return next(u,c)
 return {format:'module',source:adaptarAnclajes(read(original,'utf8')),shortCircuit:true}
}})
const {persona}=await import(url)
const {height}=await import(resolve(WEB,'geo.js'))
const {situar}=await import(resolve(WEB,'pisadas.js'))
hook.deregister()
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=leer(resolve(S,'medicion_desembarco.json'))
const xy=(s,e)=>o.map((q,i)=>q+(s-L)*u[i]+e*v[i])
const se=p=>[L+(p[0]-o[0])*u[0]+(p[1]-o[1])*u[1],(p[0]-o[0])*v[0]+(p[1]-o[1])*v[1]]
const red=x=>+x.toFixed(7),rms=x=>Math.sqrt(x.reduce((s,p)=>s+p*p,0)/x.length)
const pct=(x,p)=>x.length?x[Math.min(x.length-1,Math.floor(p*x.length))]:null
const cuant=x=>{if(!x.length)return null;x=x.slice().sort((a,b)=>a-b);return [0,.5,.95,.99,1].map(p=>red(pct(x,p)))}
const datos=leer(fuente('Perfil_recta.json'))
const v3=new T.Vector3(),vPie=new T.Vector3(),n=new T.Vector3()
const a=persona('elvira')
const g=a.userData.apoyos[0].geometry.attributes.position
const muestras=[]
for(let i=0;i<12;i++){
 const a=new T.Vector3().fromBufferAttribute(g,i),b=new T.Vector3().fromBufferAttribute(g,(i+1)%12)
 assert(Math.abs(a.y)<1.e-6)
 for(let j=0;j<4;j++)for(let k=1;k<=4;k++)muestras.push(a.clone().lerp(b,j/4).lerp(new T.Vector3(0,0,-.046),1-.25*k))
}
const filas=[],tiempoInicial=performance.now(),u0=process.cpuUsage()
function ejecutar(m,e,dir,tipo,vel){
   const raiz=persona('elvira'),yaw=Math.atan2(u[0],u[1])+(dir===1?0:Math.PI),inicio=dir===1?m.s_inferior-.34:m.s_superior+.34
   const c=Math.cos(yaw),a=Math.sin(yaw)
   const alcances=[],alto=[],avance=[],apoyo=[],vuelo=[],calzado=[],inclinacion=[],suspension=[]
   const prev=[null,null],medidas={zapato:[],pierna:[],saya:[],tobillo:[],paso_cadera:[]}
   const elementos=[]
   raiz.traverse(v=>{if(v.isMesh&&['Zapato','Pierna y caña','Saya y bajos'].includes(v.name))elementos.push(v)})
   const inferiores=elementos.filter(v=>v.name==='Pierna y caña')
   const cadera=raiz.getObjectByName('Muslo cubierto')
   let origenPrevio=null
   assert.equal(elementos.length,5)
   let poses=0,maxArrastre=0,cambios=0
   for(let i=0;i<500;i++){
      const t=inicio+dir*vel/60*i
      if(dir===1?t>m.s_superior+.01:t<m.s_inferior-.01)break
      const p=xy(t+m.k*e,e)
      const activo=situar(raiz,p,yaw)
      const suelo=(x,z)=>superficie(m,t+dir*(m.k*x-z))-raiz.position.y
      if(tipo==='enlace')raiz.userData.lecturaRecta=(r,q)=>compas(m,r,dir,q,t)
      raiz.userData.animate(2+i/60,vel,0,false,tipo==='actual'?activo:suelo)
      raiz.updateMatrixWorld(true)
      if(t<m.s_inferior+.22||t>m.s_superior-.22)continue
      poses++
      if(tipo==='enlace'){
         const altoCadera=cadera.getWorldPosition(vPie).y
         if(origenPrevio!==null)medidas.paso_cadera.push(Math.abs(altoCadera-origenPrevio))
         origenPrevio=altoCadera
         for(const pieza of elementos){
           const A=pieza.geometry.attributes.position
           let min=Infinity
           for(let j=0;j<A.count;j++){
              v3.fromBufferAttribute(A,j).applyMatrix4(pieza.matrixWorld)
              const k=(v3.x-o[0])*(u[0]-m.k*v[0])+(-v3.z-o[1])*(u[1]-m.k*v[1])+L
              min=Math.min(min,v3.y-superficie(m,k))
           }
           medidas[pieza.name==='Zapato'?'zapato':pieza.name==='Pierna y caña'?'pierna':'saya'].push(min)
         }
         for(let j=0;j<2;j++){
            vPie.set(0,.087,0).applyMatrix4(raiz.userData.apoyos[j].matrixWorld)
            v3.set(0,-.401,0).applyMatrix4(inferiores[j].matrixWorld)
            medidas.tobillo.push(vPie.distanceTo(v3))
         }
      }
      let masCerca=Infinity,h=Infinity
      for(const [j,pie]of raiz.userData.apoyos.entries()){
         const sueloFijo=pie.userData.vuelo<=1.e-6
         const X=muestras.map(q=>{
             v3.copy(q).applyMatrix4(pie.matrixWorld)
             const k=(v3.x-o[0])*(u[0]-m.k*v[0])+(-v3.z-o[1])*(u[1]-m.k*v[1])+L
             return v3.y-superficie(m,k)
         })
         const min=Math.min(...X),max=Math.max(...X)
         let angulo=Math.acos(Math.max(-1,Math.min(1,n.set(0,1,0).transformDirection(pie.matrixWorld).y)))*180/Math.PI
         masCerca=Math.min(min,masCerca)
         pie.getWorldPosition(vPie)
         if(prev[j]){
             const delta=vPie.distanceTo(prev[j].p)
             avance.push(delta)
             if(sueloFijo&&prev[j].fijo){alcances.push(delta);maxArrastre=Math.max(maxArrastre,delta)}
             if(sueloFijo&&!prev[j].fijo)cambios++
         }
         prev[j]={p:vPie.clone(),fijo:sueloFijo}
         if(sueloFijo){apoyo.push(min);calzado.push(X.filter(q=>Math.abs(q)<.003).length/muestras.length);inclinacion.push(angulo)}
         else vuelo.push(min)
      }
      suspension.push(masCerca)
   }
   const datos={n:m.n,e,dir,tipo,vel,poses,cambios,...medidas,apoyo,vuelo,calzado,inclinacion,suspension,avance,alcances}
   filas.push(datos)
}
for(const v of Object.values(datos.modulos))for(const e of [0.,-.82,.92])for(const dir of [1,-1])for(const vel of [.76,dir===1?1.15:1.36]){
 for(const tipo of ['actual','directa','enlace'])ejecutar(v,e,dir,tipo,vel)
}
const us=process.cpuUsage(u0)
function evaluar(r){
 const f=k=>r.flatMap(x=>x[k])
 const a=f('apoyo'),b=f('vuelo'),v=f('suspension')
 return {series:r.length,poses:v.length,apoyos:a.length,sondas:(a.length+b.length)*muestras.length,perforacion_apoyo:a.filter(n=>n<-.001).length,
    perforacion_vuelo:b.filter(n=>n<-.001).length,aire:v.filter(n=>n>.01).length,altura_min_apoyo:cuant(a),min_vuelo:cuant(b),
    proporcion_de_suela_a_3mm:cuant(f('calzado')),inclinacion_grados:cuant(f('inclinacion')),cambio_pie_m:cuant(f('avance')),cambio_pie_fijo_m:cuant(f('alcances')),control_malla:r[0].tipo==='enlace'?Object.fromEntries(['zapato','pierna','saya','tobillo','paso_cadera'].map(k=>[k,{cuantiles:cuant(f(k)),n:f(k).length,conflictos_mm:f(k).filter(v=>k==='tobillo'?v>.001:v<-.001).length}])):null}
}
const prueba={}
for(const tipo of ['actual','directa','enlace']){
 const r=filas.filter(q=>q.tipo===tipo)
 prueba[tipo]={total:evaluar(r)}
 for(const n of [9,10,11])prueba[tipo][n]=evaluar(r.filter(x=>x.n===n))
 for(const dir of [1,-1])prueba[tipo][dir>0?'subida':'bajada']=evaluar(r.filter(x=>x.dir===dir))
 for(const paso of [true,false])prueba[tipo][paso?'lenta':'usual']=evaluar(r.filter(x=>(x.vel<1)===paso))
 console.log(tipo,prueba[tipo].total)
}
const out={entorno:{Node:process.version,Three:T.REVISION,cpu:cpus()[0].model,ms_pared:red(performance.now()-tiempoInicial),ms_cpu:red((us.user+us.system)*.001)},
 fuentes:{figuras:sha(original),perfil:sha(fuente('Perfil_recta.json')),compas:sha(resolve(D,'compas.mjs'))},
 metodo:'Elvira y sus dos articulaciones de pie actualizadas a 60 Hz en 3 líneas paralelas por modelo y sentido. Velocidades constantes 0,76 y 1,15 m/s en subida y 0,76 y 1,36 m/s al bajar. Se evalúa solo el tramo regular, al menos 22 cm por dentro de los dos frentes extremos. Sondas de toda la planta del zapato contra la superficie de estudio. Perforación superior a 1 mm. Aire cuando todos los puntos muestreados quedan a más de 1 cm. Cuantiles mínimo, mediana, p95, p99 y máximo.',
 alcance:'Actual anima en el suelo del juego y mide conflictos ante las gradas externas. Directa entrega las gradas al solucionador actual. Enlace coordina apoyos por módulo en el tramo estrictamente recto. Sin automatizar parada, giro, entrada, salida, carga ni ramal. Es un banco de prueba. Los GLB y el juego no se alteran.',prueba}
if(process.argv.includes('--guardar'))write(resolve(SAL,'Botas.json'),JSON.stringify(out,null,1)+'\n')
