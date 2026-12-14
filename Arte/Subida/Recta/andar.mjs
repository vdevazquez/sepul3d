// Marcha en la versión activa y rayos Three.js sobre las alternativas en memoria.
// Ninguna pieza de este archivo se registra en el catálogo, la cámara o la colisión del juego.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write,existsSync as existe}from'node:fs'
import {cpus,platform,release}from'node:os'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const WEB=resolve(S,'../../PrototipoWeb'),SAL=process.env.RECTA_OUT||D
const fuente=k=>existe(resolve(SAL,k))?resolve(SAL,k):resolve(D,k)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const T=await import(resolve(WEB,'node_modules/three/build/three.module.js'))
const {GLTFLoader}=await import(resolve(WEB,'node_modules/three/examples/jsm/loaders/GLTFLoader.js'))
const {World,C,spawn,bearing}=await import(resolve(WEB,'motor.js'))
const {height,wall,hill}=await import(resolve(WEB,'geo.js'))
const ref=leer(resolve(S,'medicion_desembarco.json'))
const taller=leer(fuente('Taller.json')),perfil=leer(fuente('Perfil_recta.json'))
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=ref
const xy=(s,e)=>o.map((q,i)=>q+(s-L)*u[i]+e*v[i])
const se=p=>[L+(p[0]-o[0])*u[0]+(p[1]-o[1])*u[1],(p[0]-o[0])*v[0]+(p[1]-o[1])*v[1]]
const te=p=>{let [s,e]=se(p);return [s-e*taller.k,e]}
const teXY=(t,e)=>xy(t+taller.k*e,e)
const w3=(p,z)=>new T.Vector3(p[0],z,-p[1])
const rot=(dx,dy)=>Math.atan2(dx,dy)
const red=x=>+x.toFixed(7),rms=x=>Math.sqrt(x.reduce((s,p)=>s+p*p,0)/x.length)
const pct=(x,p)=>x.length?x[Math.min(x.length-1,Math.floor(p*x.length))]:null
const cuant=x=>{if(!x.length)return null;x=x.slice().sort((a,b)=>a-b);return [0,.05,.5,.95,1].map(p=>red(pct(x,p)))}
const magnitud=x=>x.length?{n:x.length,cuantiles:cuant(x),rms:red(rms(x)),p95_abs:cuant(x.map(Math.abs))[3]}:{n:0}
const nombres=['motor.js','geo.js','borde.js','contornos.json','control.json','pisadas.js','figuras.js','sombraContacto.js']
const fuentes=()=>Object.fromEntries(nombres.map(k=>[k,sha(resolve(WEB,k))]))
const antes=fuentes()
async function grupo(clave){
 const m=taller.alternativas[clave]
 const ruta=fuente(m.modelo)
 assert.equal(sha(ruta),m.sha)
 const v=read(ruta)
 const obj=(await new GLTFLoader().parseAsync(v.buffer.slice(v.byteOffset,v.byteOffset+v.byteLength),'')).scene
 obj.updateMatrixWorld(true)
 let f=0;obj.traverse(x=>{if(x.isMesh){f+=x.geometry.index.count/3;x.material.side=T.DoubleSide;x.geometry.computeBoundingBox()}})
 assert.equal(m.triangulos,f)
 return obj
}
const rayo=new T.Raycaster(),abajo=new T.Vector3(0,-1,0)
function muestra(p,obj){
 rayo.set(w3(p,109),abajo);rayo.near=.0;rayo.far=5.1
 const qs=rayo.intersectObject(obj,true)
 if(!qs.length)return null
 return qs[0].point.y
}
function corta(a,b,obj){
 const d=b.clone().sub(a),len=d.length()
 if(len<.15)return false
 rayo.set(a,d.normalize());rayo.near=.005;rayo.far=len-.025
 return !!rayo.intersectObject(obj,true).length
}
const grupos=Object.fromEntries(await Promise.all(['n09','n10','n11','lateral'].map(async k=>[k,await grupo(k)])))
const alternativas=Object.keys(grupos).filter(x=>x.startsWith('n'))
const lateral=grupos.lateral
const tramo=(x,p)=>muestra(p,grupos[x])
function contraste(k){
 const m=perfil.modulos[String(+k.slice(1))],f=m.cota_frentes_de_arriba_abajo
 let n=0,error=0,distancia=0,maxdz=0
 const lecho=[]
 for(let i=0;i<f.length;i++)for(let d=-1.98;d<=2.70;d+=.17){
    let [t,z]=f[i]
    for(const delta of [-.03,.026,.097]){
       const p=teXY(t+delta,d),medida=tramo(k,p)
       assert.notEqual(medida,null)
       error=Math.max(error,Math.abs(medida-z+(delta<0?m.contrahuella:0)))
       lecho.push(medida-height(p))
       n++
    }
    const a=tramo(k,teXY(t-.003,d)),b=tramo(k,teXY(t+.012,d))
    maxdz=Math.max(maxdz,b-a)
 }
 assert(error<.00005)
 return {n,error_m:red(error),salto_m:red(maxdz),sesgo_m:magnitud(lecho)}
}
const geom=Object.fromEntries(alternativas.map(k=>[k,contraste(k)]))
const dt=1/C.simulacionHz
const entrada=(p,q)=>{
 const st=spawn();st.p=p;st.lab=true;st.entry=-1;st.a=st.yaw=bearing(p,q)
 const w=new World(st)
 assert(w.configure(false,true));w.updateNPCs()
 return w
}
const indice=[-1.6,-.87,0.,.77,1.52,2.1]
const muestras=[]
function marcha(e,dir,alta,primera,lenta){
 const inicio=dir===1?86.65:92.47,meta=dir===1?92.47:86.65,auto=e===null
 const p=auto?hill.at(inicio):xy(inicio,e)
 const q=auto?hill.at(meta):xy(meta,e)
 const w=entrada(p,q)
 if(auto)w.startWalk(hill,dir,1.65,meta)
 let prev=null,previo=null,stop=0
 const cambios=[],camara=[],serie=[],cartas={},tiempos=[]
 const a={e,dir,alta,primera,lenta,n:0,fin:false,cuerpo:0,pared:0,obstaculo:0,corte_lateral:0,mirada_baja:0}
 for(const k of alternativas)cartas[k]={errores:[],pasos:[],invasion:0,libre:[],cortes:0,anterior:null}
 for(let i=0;i<1100;i++){
   const tick=performance.now()
   w.step(dt,auto?{}:{y:1,run:alta})
   const c=w.camera(dt,primera,lenta)
   tiempos.push(performance.now()-tick)
   const p=w.data.p,[t,b]=te(p),[s]=se(p)
   const ojo=w3(c.position,c.z),base=height(p),cabeza=w3(p,base+1.40)
   const a0=height(c.position)
   if(primera)assert(c.shoulder&&Math.abs(c.z-base-C.ojo)<1.e-6)
   if(wall(p,C.radioElvira-.0005,true))a.cuerpo++
   if(wall(c.position,.12,true,c.z))a.pared++
   if(c.z<a0+.12)a.mirada_baja++
   if(prev!==null)cambios.push(Math.abs(base-prev))
   if(previo)camara.push(ojo.distanceTo(previo))
   prev=base;previo=ojo
   if(muestra(p,lateral)!==null)a.obstaculo++
   if(corta(ojo,cabeza,lateral))a.corte_lateral++
   for(const k of alternativas){
     const u=cartas[k]
     if(t>=88.12&&t<=91.20){
       const g=tramo(k,p)
       assert.notEqual(g,null)
       u.errores.push(g-base)
       if(u.anterior!==null)u.pasos.push(Math.abs(g-u.anterior))
       u.anterior=g
     }
     if(corta(ojo,cabeza,grupos[k]))u.cortes++
     const z=tramo(k,c.position)
     if(z!==null){u.libre.push(c.z-z);if(c.z<z+.12)u.invasion++}
   }
   a.n++
   if(!auto&&(meta-s)*dir<=0){a.fin=true;break}
   if(auto&&!w.follow){a.fin=w.info.startsWith('Fin');break}
   stop=w.speed<.0001?stop+1:0
   if(stop>24)break
 }
 a.final=se(w.data.p).map(red)
 muestras.push({...a,cartas,cambios,camara,tiempos})
}
const t0=performance.now(),u0=process.cpuUsage()
for(const dir of [1,-1])for(const primera of [false,true])for(const lenta of [false,true]){
 for(const e of indice)for(const alta of [false,true])marcha(e,dir,alta,primera,lenta)
 marcha(null,dir,false,primera,lenta)
}
const duracion=performance.now()-t0,cpu=process.cpuUsage(u0)
function resumen(lista){
 const suma=k=>lista.reduce((s,v)=>s+v[k],0)
 const r={trayectos:lista.length,acabados:lista.filter(v=>v.fin).length,pasos:suma('n'),
   contacto_cuerpo:suma('cuerpo'),contacto_camara:suma('pared'),camara_baja:suma('mirada_baja'),
   corte_pretil_derecho:suma('corte_lateral'),centro_sobre_pretil:suma('obstaculo'),
   paso_z_m:magnitud(lista.flatMap(v=>v.cambios)),paso_camara_m:magnitud(lista.flatMap(v=>v.camara)),
   tiempo_paso_y_camara_ms:magnitud(lista.flatMap(v=>v.tiempos)),versiones:{}}
 for(const k of alternativas){
    const y=lista.map(v=>v.cartas[k])
    const dif=y.flatMap(v=>v.errores)
    r.versiones[k]={apoyo_menos_marcha_m:magnitud(dif),cota_mayor_de_5_cm:dif.filter(v=>v>.05).length,
       cota_menor_de_5_cm:dif.filter(v=>v<-.05).length,incremento_visual_m:magnitud(y.flatMap(v=>v.pasos)),
       cosidos_a_ojo:y.reduce((s,t)=>s+t.cortes,0),camara_baja:y.reduce((s,t)=>s+t.invasion,0),
       margen_camara_m:magnitud(y.flatMap(v=>v.libre))}
 }
 return r
}
const totales=resumen(muestras)
console.log(JSON.stringify({geom,totales}))
const porTipo={primera:resumen(muestras.filter(v=>v.primera)),tercera:resumen(muestras.filter(v=>!v.primera)),
 subida:resumen(muestras.filter(v=>v.dir===1)),bajada:resumen(muestras.filter(v=>v.dir<0)),guiada:resumen(muestras.filter(v=>v.e===null))}
const fallos=muestras.filter(v=>!v.fin||v.cuerpo||v.pared||v.mirada_baja).map(({e,dir,alta,primera,lenta,n,fin,final})=>({e,dir,alta,primera,lenta,n,fin,final}))
const datos={entorno:{Node:process.version,Three:T.REVISION,sistema:platform()+' '+release(),equipo:cpus()[0].model,
  ms_pared:red(duracion),ms_cpu:red((cpu.user+cpu.system)*.001),simulacion_Hz:C.simulacionHz},hashes:antes,
  taller:sha(fuente('Taller.json')),criterio:'World.step real sobre la malla activa. Primer y tercer punto de vista, cámara ordinaria y de movimiento reducido, con y sin solicitar carrera. Dos sentidos, posiciones transversales indicadas y ayuda de subida. Los tiempos por paso solo miden simulación y cámara en un equipo compartido. El total incluye sonda y GLB. Sin dibujar fotogramas.',
  guia:'Se disparan rayos Three.js a las tres escaleras independientes antes de cambiar nada en el mundo. Cuantiles en orden mínimo, p5, p50, p95 y máximo. Las diferencias respecto al centro de marcha se toman en T 88,12 a 91,20 m. La lectura positiva es piedra por encima del centro de apoyo continuo. cosidos_a_ojo es el número de rayos entre lente y altura de 1,40 m sobre Elvira interceptados por el tramo.',
  ejes:indice,tramos:geom,totales,porTipo,fallos}
assert.deepEqual(antes,fuentes())
if(process.argv.includes('--guardar'))write(resolve(SAL,'Marcha_recta.json'),JSON.stringify(datos,null,1)+'\n')
