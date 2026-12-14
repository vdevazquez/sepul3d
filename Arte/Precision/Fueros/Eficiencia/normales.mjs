// Control independiente en vértices originales de la malla de 50 cm.
// Se excluyen las cuatro celdas de los recortes y los nodos de borde.
import {piezas,montar,liberar,height} from './mallas.mjs'
import {bordeCells} from '../../../../PrototipoWeb/borde.js'
import {writeFileSync} from 'node:fs'
const red=x=>+x.toFixed(7)
const stats=a=>a.length?{n:a.length,p95:red(a.slice().sort((a,b)=>a-b)[Math.floor(.95*a.length)]),max:red(Math.max(...a)),media:red(a.reduce((n,v)=>n+v,0)/a.length)}:null
function lejos(t,x,y,limite){
 for(let i=0,j=t.puntos.length-1;i<t.puntos.length;j=i++){
  const [u,v]=t.puntos[i],[a,b]=t.puntos[j],dx=a-u,dy=b-v
  const s=Math.max(0,Math.min(1,((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy||1)))
  if((x-u-s*dx)**2+(y-v-s*dy)**2<=limite**2)return false
 }
 return true
}
function normal(x,y){
 const i=(152.5-y)*2,j=(152.5+x)*2
 const base=Math.fround(height([x,y]))
 for(const a of [i-1,i])for(const b of [j-1,j])if(bordeCells.has(a*1000+b))return null
 const ring=[[.5,0],[.5,.5],[0,.5],[-.5,0],[-.5,-.5],[0,-.5]]
 let o=[0,0,0]
 const pasos=ring.map(([dx,dy])=>[dx,Math.fround(height([x+dx,y+dy]))-base,-dy])
 for(let i=0;i<6;i++){
  const u=pasos[i],v=pasos[(i+1)%6]
  for(let k=0;k<3;k++){const j=(k+1)%3,l=(k+2)%3;o[k]+=u[j]*v[l]-u[l]*v[j]}
 }
 return o
}
function giro(a,b){
 return Math.acos(Math.max(-1,Math.min(1,(a[0]*b[0]+a[1]*b[1]+a[2]*b[2])/(Math.hypot(...a)*Math.hypot(...b)))))*180/Math.PI
}
const datos=[]
for(const t of piezas){
 const res={id:t.id}
 for(const i of [0,1]){
  const g=montar(t,i,false),{position:p,normal:n}=g.attributes
  const ang=[]
  for(let k=0;k<p.count;k++){
   const x=p.getX(k),y=-p.getZ(k)
   if(!Number.isInteger(x*2)||!Number.isInteger(y*2)||!lejos(t,x,y,.708))continue
   const directa=normal(x,y)
   if(!directa)continue
   ang.push(giro(directa,[n.getX(k),n.getY(k),n.getZ(k)]))
  }
  res[i===0?'referencia':'ensayo']=stats(ang)
  liberar(g)
 }
 datos.push(res)
}
if(process.argv.includes('--guardar'))writeFileSync(new URL('Normales.json',import.meta.url),JSON.stringify(datos,null,2)+'\n')
console.table(datos.filter(v=>v.ensayo).map(v=>[v.id,v.ensayo.n,v.referencia.p95,v.ensayo.p95,v.ensayo.max]))
