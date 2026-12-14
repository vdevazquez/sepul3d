// Medida independiente del apoyo. Interseca cada cara del suelo con la
// suela usando recorte de polígonos, sin recurrir a la función del animador.
import {bordeCells,bordeFaces,bordeVertices} from '../../../PrototipoWeb/borde.js'
import {height} from '../../../PrototipoWeb/geo.js'
const cruz=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
function clip(p,a,b){
 const s=[]
 let prev=p.at(-1),d=cruz(a,b,prev)
 for(const h of p){
   const f=cruz(a,b,h)
   if((d<0)!==(f<0)){
     const t=d/(d-f)
     s.push([prev[0]+t*(h[0]-prev[0]),prev[1]+t*(h[1]-prev[1]),prev[2]+t*(h[2]-prev[2])])
   }
   if(f>=0)s.push(h)
   d=f;prev=h
 }
 return s
}
const celdas=new Map()
const fila=y=>Math.floor(305-2*y),columna=x=>Math.floor(305+2*x)
for(const [a,b,c]of bordeFaces){
 const V=[bordeVertices[a],bordeVertices[b],bordeVertices[c]]
 if(V[0][0]<19||V[0][0]>48||V[0][1]>-31||V[0][1]<-52)continue
 for(let i=fila(Math.max(...V.map(v=>v[1])));i<=fila(Math.min(...V.map(v=>v[1])));i++)
  for(let j=columna(Math.min(...V.map(v=>v[0])));j<=columna(Math.max(...V.map(v=>v[0])));j++){
   const k=i*1000+j
   if(!bordeCells.has(k))continue
   if(!celdas.has(k))celdas.set(k,[])
   celdas.get(k).push(V)
  }
}
function terreno(i,j){
 const id=i*1000+j
 if(celdas.has(id))return celdas.get(id)
 if(bordeCells.has(id))throw Error('Falta el recorte '+id)
 const p=(u,v)=>[u,v,Math.fround(height([u,v]))]
 const x=(j-305)*.5,y=(305-i)*.5
 const a=p(x,y),b=p(x,y-.5),c=p(x+.5,y),d=p(x+.5,y-.5)
 const caras=[[a,b,c],[b,d,c]]
 celdas.set(id,caras)
 return caras
}
export function distanciaMinima(huella){
 // Cada cara define z(x,y). La distancia vertical a la cara superior del
 // terreno alcanza su mínimo en algún vértice del polígono común.
 let menor=Infinity
 for(let i=fila(Math.max(...huella.map(v=>v[1])));i<=fila(Math.min(...huella.map(v=>v[1])));i++)
 for(let j=columna(Math.min(...huella.map(v=>v[0])));j<=columna(Math.max(...huella.map(v=>v[0])));j++)
 for(const [a,b,c] of terreno(i,j)){
   let s=clip(huella,a,b)
   if(!s.length)continue
   s=clip(s,b,c)
   if(!s.length)continue
   s=clip(s,c,a)
   const area=cruz(a,b,c)
   for(const p of s)menor=Math.min(menor,p[2]-(cruz(b,c,p)*a[2]+cruz(c,a,p)*b[2]+cruz(a,b,p)*c[2])/area)
 }
 if(!Number.isFinite(menor))throw Error('Punto de la suela sin terreno')
 return menor
}
