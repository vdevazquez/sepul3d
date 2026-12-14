import {sitio,web,datos} from './variante.mjs'
import {resolve} from 'node:path'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const {superficie}=await import(resolve(web,'tramado.js'))
const {height,move}=await import(resolve(web,'geo.js'))
const {bordeFaces,bordeVertices}=await import(resolve(web,'borde.js'))
const es01=JSON.parse(readFileSync(resolve(web,'firme-subida.json'))).find(t=>t.id==='ES01')
const geo=superficie(es01)
const indice=geo.index.array,xyz=geo.getAttribute('position')
const d=[],activa=process.env.CAPA||'visible'
function prueba(verts,caras){
 const err=[]
 let area=0,cero=0,neg=0,vuelo=0,clavado=0
 for(let [a,b,c,m]of caras){
  const [x,y,z]=verts[a],[r,s,t]=verts[b],[u,v,w]=verts[c],q=(r-x)*(v-y)-(u-x)*(s-y)
  if(q<0)neg++
  if(q===0){cero++;continue}
  area+=q*.5
  for(const f of [.0,.333333333333]){
   const punto=[x+(r+u-2*x)*f,y+(s+v-2*y)*f]
   const dz=z+(t+w-2*z)*f-height(punto)
   vuelo=Math.max(vuelo,-dz);clavado=Math.max(clavado,dz)
   assert(Number.isFinite(dz))
   err.push(Math.abs(dz))
  }
 }
 err.sort((a,b)=>a-b)
 return {caras:caras.length,area,cero,neg,vuelo,clavado,q:[.5,.95,.99,1].map(f=>err[Math.floor(f*(err.length-1))])}
}
const ens=prueba(datos.vertices.map(q=>q.map(Math.fround)),datos.triangulos)
const v=Array.from({length:xyz.count},(_,i)=>[xyz.getX(i),-xyz.getZ(i),xyz.getY(i)])
const f=Array.from({length:indice.length/3},(_,i)=>indice.slice(i*3,i*3+3))
const recorte=prueba(v,f)
let errores=0,n=0,detenidas=0,maxDz=0
const poses=[]
for(const [a,b,c,t]of datos.triangulos){
 if(t!==1)continue
 const vs=[a,b,c].map(i=>datos.vertices[i].map(Math.fround))
 for(let i=0;i<3;i++){
  const u=vs[i],v=vs[(i+1)%3]
  if(u[0]!==v[0]||u[1]!==v[1]||v[2]<u[2])continue
  const salto=v[2]-u[2]
  if(salto<.09)continue
  n++
  const x=u[0],y=u[1],d=[-.90942,.41589]
  for(const signo of [1,-1]){
   const pos=t=>[x+signo*d[0]*t,y+signo*d[1]*t]
   const p=pos(-.012),q=pos(.012),r=move(p,q,.275,true,[])
   const dz=Math.abs(height(p)-height(q));maxDz=Math.max(maxDz,dz)
   if(Number.isNaN(dz))errores++
   if(Math.hypot(q[0]-r[0],q[1]-r[1])>.0001)detenidas++
   poses.push({x,y,signo,dz,meta:q,resultado:r})
  }
 }
}
const registro={modo:activa,globales:[bordeVertices.length,bordeFaces.length],ensayo:ens,firme:recorte,paso:{n,errores,detenidas,maxDz}}
console.log(registro)
writeFileSync(resolve(sitio,(process.env.INTEGRADO?'Superficie_H06_':'Superficie_')+activa+'.json'),JSON.stringify({...registro,poses},null,1)+'\n')
