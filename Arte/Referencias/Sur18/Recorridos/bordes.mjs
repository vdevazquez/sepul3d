// Delimita los tramos físicamente cruzables del rectángulo de influencia, con la rasante vigente.
import {readFileSync as f,writeFileSync as w}from'node:fs'
import {resolve,join}from'node:path'
import {pathToFileURL}from'node:url'
import {fileURLToPath}from'node:url'
const proyecto=fileURLToPath(new URL('../../../../',import.meta.url))
const destino='Pasos.json'
const load=file=>import(pathToFileURL(resolve(proyecto,file)))
const {C,bearing}=await load('PrototipoWeb/motor.js')
const {height,wall,invadido,parts}=await load('PrototipoWeb/geo.js')
const {enGaleria}=await load('Arte/Referencias/Sur18/techo.js')
const e=JSON.parse(f(join(proyecto,'Arte/Referencias/Sur18/Escaparate.json')))
const punto=(u,v)=>e.origen.map((a,i)=>a+e.eje[i]*u+e.exterior[i]*v)
const dentro=(p,ring)=>{
 let dentro=false
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
   const a=ring[i],b=ring[j]
   if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])dentro=!dentro
 }
 return dentro
}
const cerca=parts.map(([id,rings])=>rings).filter(([ring])=>ring.some(([x,y])=>x>60&&x<99&&y> -65&&y< -25))
const interior=p=>cerca.some(([ring,...huecos])=>dentro(p,ring)&&!huecos.some(h=>dentro(p,h)))
const ua=-2.52,ub=22.20,va=-2.295,vb=7.07
const limites=[
 ['plaza',ua,ub,(u,d)=>[u,vb+d]],
 ['pared',ua,ub,(u,d)=>[u,va-d]],
 ['esquina17',va,vb,(v,d)=>[ua-d,v]],
 ['hacia20',va,vb,(v,d)=>[ub+d,v]]]
const n=x=>Math.round(x*1e5)/1e5
const out=[]
for(const[tramo,a,b,uv]of limites){
 const N=Math.ceil((b-a)/.1)
 const avances=[]
 for(let i=0;i<=N;i++){
  const m=a+(b-a)*i/N
  let l=-.42,h=.42
  for(let j=0;j<20;j++){
   const k=(l+h)/2,g=enGaleria(punto(...uv(m,k)))
   if(g>0)l=k
   else h=k
  }
  const cero=(l+h)*.5
  const p=q=>punto(...uv(m,q+cero))
  const paso=d=>{
   const z=p(d)
   return !interior(z)&&!wall(z,C.radioElvira+.003,true)&&!invadido(z,C.radioElvira+.003)
  }
  if(Math.abs(cero)>.415||!paso(0))continue
  let r=0,s=0
  for(let k=1;k<=30;k++){
    if(!paso(-k*.1))break
    r=k/10
  }
  for(let k=1;k<=30;k++){
    if(!paso(k*.1))break
    s=k/10
  }
  avances.push({i,m:n(m),uv:uv(m,cero).map(n),despeje:[r,s],z:n(height(p(0))),rumbo:bearing(p(-.05),p(.05))})
 }
 const series=[]
 let previo=-2
 for(const valor of avances){
  if(valor.i!==previo+1)series.push([])
  series.at(-1).push(valor)
  previo=valor.i
 }
 console.log(tramo,avances.length,N+1)
 let code=0
 for(const datos of series){
  const seleccion=datos.filter(p=>Math.min(...p.despeje)>=1.25)
  console.log(tramo,code,datos[0].m,datos.at(-1).m,datos.length,'anchos',seleccion[0]?.m,seleccion.at(-1)?.m,seleccion.length)
  out.push({tramo,code,datos})
  code++
 }
}
w(destino,JSON.stringify(out,null,1))
