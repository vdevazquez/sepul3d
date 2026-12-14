// Comprobación cinemática de los dos resaltes de PV37. Sin alterar el mapa.
import {readFileSync as file,writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import {registerHooks} from 'node:module'
const url=f=>new URL(f,import.meta.url),red=n=>+n.toFixed(5),round=p=>p.map(red)
const web='../../../../PrototipoWeb/'
const referencia=JSON.parse(file(url(web+'contornos.json'))).filter(p=>!['Cierre','Patio'].includes(p.id))
registerHooks({load(path,ctx,next){
 if(path!==url(web+'contornos.json').href)return next(path,ctx)
 return {format:'json',source:JSON.stringify(referencia),shortCircuit:true}
}})
const {World,spawn,C,bearing}=await import(web+'motor.js')
const {hill,height,wall,dist,closest}=await import(web+'geo.js')
const puntos=JSON.parse(file(url('./Puntos.json')))
const dt=1/C.simulacionHz,desde=[-29.26,23.90],hasta=[-36.32,25.31],L=dist(desde,hasta)
const t=hasta.map((x,i)=>(x-desde[i])/L),n=[t[1],-t[0]]
const se=p=>[t,n].map(d=>d[0]*(p[0]-desde[0])+d[1]*(p[1]-desde[1]))
const xy=(s,e)=>desde.map((x,i)=>x+t[i]*s+n[i]*e)
function medir(nombre,ini,fin,run,modo='radial',fraccion=1){
 const d=spawn();d.lab=true;d.entry=-1;d.p=ini.slice();d.a=d.yaw=bearing(ini,fin)
 const w=new World(d)
 if(!w.configure(false,true))throw Error('Inicio en obstáculo '+nombre)
 w.updateNPCs()
 let anterior=ini,altura=height(ini),zmax=altura,pend=0,maxdz=0,ticks=0,idle=0,toques=0,vis=0
 const rumbo=bearing(ini,fin)
 const traza=[]
 let menor=dist(ini,fin),proximo=ini.slice(),bloqueo,mayor=0
 while(++ticks<=950){
   w.step(dt,{x:0,y:fraccion,run})
   const p=w.data.p,cam=w.camera(dt,false,false),h=height(p),r=dist(p,anterior),d=dist(p,fin)
   if(d<menor){menor=d;proximo=p.slice()}
   mayor=Math.max(mayor,w.speed)
   if(wall(p,C.radioElvira-.0005,true))toques++
   if(wall(cam.position,.12,true,cam.z)||cam.z<height(cam.position)+.12)vis++
   if(ticks%8===1||ticks===1)traza.push(round([...p,h]))
   if(r>1.e-5)pend=Math.max(pend,Math.abs(h-altura)/r)
   maxdz=Math.max(maxdz,Math.abs(h-altura));zmax=Math.max(zmax,h)
   if(r<.00005)idle++;else idle=0
   if(idle>20){
     const propuesto=p.map((q,i)=>q+dt*w.vel[i]),d=dist(p,propuesto),dz=height(propuesto)-h
     bloqueo={intento:round([...propuesto,height(propuesto)]),avance_m:red(d),salto_m:red(dz),velocidad_ms:red(d/dt),
       excede_salto:Math.abs(dz)>Math.max(.09,d*1.15),entra_pared:!!wall(propuesto,C.radioElvira,true)}
   }
   anterior=p;altura=h
   if(d<.039||idle>20||(p[0]-fin[0])*Math.sin(rumbo)+(p[1]-fin[1])*Math.cos(rumbo)>=0)break
 }
 const p=w.data.p
 return {nombre,modo,run,inicio:round(ini),fin:round(fin),pk_inicial:red(hill.near(ini).m),meta_alcanzada:dist(p,fin)<.045,
   punto_mas_cercano:round([...proximo,height(proximo)]),minimo_a_meta_m:red(menor),max_ms:red(mayor),bloqueo,ultimo:round([...p,altura]),ultimo_s_e:round(se(p)),a_meta_m:red(dist(p,fin)),al_muro_m:red(dist(closest(p,desde,hasta),p)),
   zmax:red(zmax),salto_m:red(maxdz),pendiente_max:red(pend),pasos:ticks,contactos:toques,camaras:vis,traza}
}
const resultados=[]
for(const punto of puntos.filter(q=>['A','B','C','D'].includes(q.id))){
 const [x,y,z]=punto.xyz,s=se([x,y])[0]
 for(const d of [null,.295,.58,.96,1.46]){
   const fin=d===null?[x,y]:xy(s,d),inicio=hill.near(fin).q
   for(const run of [false,true])resultados.push(medir(punto.id+(d===null?'_cresta':'_'+d),inicio,fin,run))
 }
}
for(const e of [.295,.58,.96,1.46]){
 const a=xy(.05,e),b=xy(7.10,e)
 for(const run of [false,true]){
   resultados.push(medir('subida_'+e,a,b,run,'paralela'))
   resultados.push(medir('bajada_'+e,b,a,run,'paralela'))
 }
}
const comparacion=[]
for(const e of [.295,.58,.96,1.46]){
 for(const velocidad of [1.65,2.1,2.5,2.9,3.3,3.7,4.2]){
   let log=[]
   for(const base of [6.82,6.91,7,7.045,7.10]){
     const {traza,meta_alcanzada,bloqueo,pasos,contactos,camaras,ultimo_s_e}=medir('bajada_'+e,xy(base,e),xy(.05,e),true,'velocidad',velocidad/C.correr)
     log.push([base,meta_alcanzada,pasos,contactos,camaras,ultimo_s_e[0],bloqueo?.salto_m??0])
   }
   comparacion.push({e,velocidad,metas:log.filter(r=>r[1]).length,maximo_intento_m:red(Math.max(...log.map(r=>Math.abs(r[6])))),contactos:log.reduce((a,b)=>a+b[3]+b[4],0)})
 }
}
const fuentes=['motor.js','geo.js','borde.js','contornos.json','control.json'].map(f=>[f,createHash('sha256').update(file(url('../../../../PrototipoWeb/'+f))).digest('hex')])
console.log('Casos',resultados.length,'metas',resultados.filter(r=>r.meta_alcanzada).length,'contactos',resultados.reduce((a,b)=>a+b.contactos+b.camaras,0))
for(const q of resultados.filter(r=>!r.meta_alcanzada))console.log(q.nombre,q.run,q.al_muro_m,q.a_meta_m,q.salto_m)
if(process.argv.includes('--verificar')){
 const previo=JSON.parse(file(url('./Marcha.json')))
 if(JSON.stringify(previo.resultados)!==JSON.stringify(resultados)||JSON.stringify(previo.comparacion)!==JSON.stringify(comparacion))throw Error('Cambió la marcha de referencia')
 console.log('Coinciden 56 ensayos y 140 velocidades')
}
if(process.argv.includes('--guardar'))write(url('./Marcha.json'),JSON.stringify({fuentes,radio_m:C.radioElvira,desde,hasta,pasos:resultados.reduce((a,b)=>a+b.pasos,0),resultados,comparacion})+'\n')
