// Detección reproducible de cambios de cámara al cruzar el último desnivel.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write,existsSync as existe}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const WEB=resolve(S,'../../PrototipoWeb'),SAL=process.env.RECTA_OUT||D
const fuente=k=>existe(resolve(SAL,k))?resolve(SAL,k):resolve(D,k)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
import {registerHooks} from 'node:module'
import {pathToFileURL}from 'node:url'
import {reservar}from'./enfoque.mjs'
const modificada=!!process.env.ENFOQUE
const variante=modificada?JSON.parse(process.env.ENFOQUE):{}
const opt=reservar(leer(resolve(S,'Ladera/Techo.json')),leer(resolve(S,'medicion_desembarco.json')),variante,leer(resolve(S,'mobiliario_pretil.json')))
const actual=pathToFileURL(resolve(WEB,'motor.js')).href
globalThis.anticipacionRecta=opt.anticipar
const hook=registerHooks({load(u,c,next){
 if(!modificada||u!==actual)return next(u,c)
 const fuente=read(resolve(WEB,'motor.js'),'utf8')
 const clave='if(ladera)fraction=resguardo.retirar(d.p,eye,target,endY,fraction,ramaje,pitch)'
 assert(fuente.includes(clave))
 return {format:'module',source:fuente.replace(clave,clave+'\n  if(ladera)fraction=globalThis.anticipacionRecta(d.p,eye,target,endY,fraction,ramaje,height,dt,this.rectaLocal??={},resguardo,pitch,this.arm,length)'),shortCircuit:true}
}})
const {World,C,spawn,bearing}=await import(resolve(WEB,'motor.js'))
const {height,wall,hill,dist,cameraRay,offset}=await import(resolve(WEB,'geo.js'))
hook.deregister()
const ref=leer(resolve(S,'medicion_desembarco.json'))
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=ref
const xy=(s,e)=>o.map((q,i)=>q+(s-L)*u[i]+e*v[i])
const se=p=>[L+(p[0]-o[0])*u[0]+(p[1]-o[1])*u[1],(p[0]-o[0])*v[0]+(p[1]-o[1])*v[1]]
const red=x=>+x.toFixed(7),rms=x=>Math.sqrt(x.reduce((s,p)=>s+p*p,0)/x.length)
const dt=1/C.simulacionHz
const entrada=(p,q)=>{
 const st=spawn();st.p=p;st.lab=true;st.entry=-1;st.a=st.yaw=bearing(p,q)
 const w=new World(st)
 assert(w.configure(false,true));w.updateNPCs()
 return w
}
const indice=[-1.6,-.87,0.,.77,1.52,2.1],muestras=[],picos=[]
function marcha(e,dir,alta,lenta){
 const inicio=dir===1?86.65:92.47,meta=dir===1?92.47:86.65,auto=e===null
 const p=auto?hill.at(inicio):xy(inicio,e)
 const q=auto?hill.at(meta):xy(meta,e)
 const w=entrada(p,q)
 if(auto)w.startWalk(hill,dir,1.65,meta)
 let prev=null,stop=0
 const serie=[]
 const a={e,dir,alta,lenta,n:0,fin:false,max:0,j:0}
 for(let i=0;i<1100;i++){
   w.step(dt,auto?{}:{y:1,run:alta})
   const c=w.camera(dt,false,lenta)
   const p=w.data.p,[s,l]=se(p)
   const lectura={i,p:p.map(red),altura:red(height(p)),s:red(s),e:red(l),brazo:red(w.arm),lateral:red(w.side),foco:red(c.arm),hombro:c.shoulder,
     cam:[...c.position.map(red),red(c.z)],pk:se(c.position).map(red),yaw:red(c.yaw),pitch:red(c.pitch),margen:red(c.z-height(c.position))}
   if(prev){
      const salto=Math.hypot(...lectura.cam.map((v,k)=>v-prev.cam[k]))
      lectura.delta=red(salto)
      if(salto>a.max){a.max=red(salto);a.j=i}
      if(salto>.27)picos.push({e,dir,alta,lenta,i,prev,lectura})
   }
   prev=lectura;serie.push(lectura)
   a.n++
   if(!auto&&(meta-s)*dir<=0){a.fin=true;break}
   if(auto&&!w.follow){a.fin=w.info.startsWith('Fin');break}
   stop=w.speed<.0001?stop+1:0
   if(stop>24)break
 }
 if(a.max>.45)a.datos=serie.slice(Math.max(0,a.j-4),a.j+4)
 muestras.push(a)
}
for(const dir of [1,-1])for(const lenta of [false,true]){
 for(const e of indice)for(const alta of [false,true])marcha(e,dir,alta,lenta)
 marcha(null,dir,false,lenta)
}
const orden=muestras.sort((a,b)=>b.max-a.max)
console.log(orden.map(({datos,...a})=>a).slice(0,8),orden[0].datos)
const salida={variante,puntos:opt.puntos()??[],modificada,fuente:sha(resolve(WEB,'motor.js')),pasadas:orden.length,suma:orden.reduce((q,a)=>q+a.n,0),muestras:orden,picos}
if(process.argv.includes('--guardar'))write(resolve(SAL,modificada?'Impulsos_alternativa.json':'Impulsos.json'),JSON.stringify(salida,null,1)+'\n')
