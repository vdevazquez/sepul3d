// Compara exclusivamente en memoria dos hipótesis de colisión, nunca las publica.
import {readFileSync as file,writeFileSync as save} from 'node:fs'
import {registerHooks} from 'node:module'
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
const url=f=>new URL(f,import.meta.url),read=f=>JSON.parse(file(url(f))),web='../../../../PrototipoWeb/'
const vol=web+'../BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json',cont=web+'contornos.json'
const modo=process.argv.find(q=>q.startsWith('--caso='))?.slice(7)
if(!modo){
 const hijos=['actual','interior'].map(q=>{
  const r=spawnSync(process.execPath,[fileURLToPath(import.meta.url),'--caso='+q],{encoding:'utf8',maxBuffer:5e6})
  if(r.error||r.status!==0)throw Error(JSON.stringify({error:r.error,status:r.status,signal:r.signal,stderr:r.stderr}))
  return JSON.parse(r.stdout)
 })
 const [a,b]=hijos
 const resultado={prueba:'Giro manual con cámara al hombro. Posición estacionaria, dos segundos virtuales de reposo antes de leer el brazo. Se contrasta el estado final con el paso fijo en ocho posiciones. Maestro de partida intacto.',casos:[a.n,b.n],error_brazo_m:Math.max(...a.errores,...b.errores),vigente:{hombro:a.hombro,corto:a.corto,chocando:a.chocando},ensayo:{hombro:b.hombro,corto:b.corto,chocando:b.chocando},comparables:0,ganan_10cm:0,ceden_10cm:0,mas_1m:0,mayor_ganancia_m:0,peor_perdida_m:0,desplazamientos:[]}
 for(const [k,q]of Object.entries(a.datos)){
   if(!(k in b.datos))continue
   const nuevo=b.datos[k],mejora=+(nuevo[0]-q[0]).toFixed(4)
   resultado.comparables++
   if(mejora>=.1)resultado.ganan_10cm++
   if(mejora<=-.1)resultado.ceden_10cm++
   if(mejora>=1)resultado.mas_1m++
   if(mejora>resultado.mayor_ganancia_m){resultado.mayor_ganancia_m=mejora;resultado.ejemplo=[k,q,nuevo]}
   if(mejora<resultado.peor_perdida_m)resultado.peor_perdida_m=mejora
 }
 for(const [e,v]of Object.entries(a.desplazamientos)){
  const w=b.desplazamientos[e]
  resultado.desplazamientos.push({separacion_m:e,actual:v,interior:w})
 }
 console.log(JSON.stringify({...resultado,desplazamientos:undefined}))
 for(const r of resultado.desplazamientos)console.log(r.separacion_m,r.actual.completo,r.interior.completo)
 if(process.argv.includes('--guardar'))save(url('./Patio_camara.json'),JSON.stringify(resultado,null,1)+'\n')
 process.exit(0)
}
registerHooks({load(path,ctx,next){
 if(path===url(vol).href&&modo==='interior'){
   const p=read(vol)
   p[514][1]=[];p[515][1]=[]
   return {format:'json',source:JSON.stringify(p),shortCircuit:true}
 }
 if(path===url(cont).href){
  const dyn=read(cont).filter(m=>m.id!=='Patio')
  if(modo==='interior')dyn.push(...read('./prismas_patio.json').map(m=>({...m,id:'Patio'})))
  return {format:'json',source:JSON.stringify(dyn),shortCircuit:true}
 }
 return next(path,ctx)
}})
const {World,spawn,C,bearing,offset}=await import(web+'motor.js')
const {height,wall,hill,dist,path,closest,lerp,move}=await import(web+'geo.js')
const q={n:0,hombro:0,corto:0,chocando:0,datos:{},desplazamientos:{},errores:[]}
const dir=bearing(hill.at(0),hill.at(20)),pos=(m,e)=>offset(hill.at(m),dir-Math.PI/2,e)
for(const pk of [5,7,9,10,11,12,13,14,15,17,19,21])for(const extra of [0,.5,1.10]){
 const d=spawn();d.lab=true;d.entry=-1;d.p=pos(pk,extra);d.a=d.yaw=dir
 if(wall(d.p,C.radioElvira,true))continue
 const w=new World(d)
 if(!w.configure(false,true))continue
 w.updateNPCs()
 for(let az=0;az<360;az+=15){
   w.data.yaw=az*Math.PI/180
   w.camera(2,false,false)
   let c=w.camera(1/60,false,false)
   if(pk===11&&extra===.5&&az%45===0){
     let ref
     for(let j=0;j<120;j++)ref=w.camera(1/60,false,false)
     q.errores.push(Math.abs(ref.arm-c.arm))
   }
   q.n++
   if(c.shoulder)q.hombro++
   if(c.arm<2.8)q.corto++
   if(wall(c.position,.12,true,c.z)||c.z<height(c.position)+.12)q.chocando++
   q.datos[[pk,extra,az].join('_')]=[+c.arm.toFixed(5),...c.position.map(z=>+z.toFixed(3)),+c.z.toFixed(3)]
 }
}
for(const e of [0,.5,1,1.15,1.30,1.45,1.60,1.75,2.,2.25,2.50,2.75,3,3.2]){
 let p=pos(3,e),fallo
 for(let j=1;j<=600;j++){
   const destino=pos(3+j*.025,e),r=move(p,destino,C.radioElvira,true)
   if(dist(r,destino)>.001){fallo={pk:+(3+j*.025).toFixed(3),x:+r[0].toFixed(3),y:+r[1].toFixed(3),cuerpo:wall(r,C.radioElvira+.001,true)?.id};break}
   p=r
 }
 q.desplazamientos[e]={completo:!fallo,fallo}
}
console.log(JSON.stringify(q))
