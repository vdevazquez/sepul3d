// Caso aislado. Mismo generador de celdas y baricéntricas que el prototipo geográfico.
import pie from './Pie0571.json' with {type:'json'}
export const usarNube=true
const piezas=[pie]
export const bordeCells=new Set(usarNube?piezas.flatMap(p=>p.celdas.map(([i,j])=>i*1000+j)):[])
if(usarNube&&bordeCells.size!==piezas.reduce((n,z)=>n+z.celdas.length,0))throw Error('Se solapan dos superficies de suelo')
export const bordeFaces=[],bordeVertices=[]
for(const zona of piezas){
 const first=bordeVertices.length
 bordeFaces.push(...zona.triangulos.map(([a,b,c,t])=>[a+first,b+first,c+first,t]))
 bordeVertices.push(...zona.vertices.map(p=>p.map(Math.fround)))
}
const xmin=Math.min(...bordeVertices.map(v=>v[0])),xmax=Math.max(...bordeVertices.map(v=>v[0]))
const ymin=Math.min(...bordeVertices.map(v=>v[1])),ymax=Math.max(...bordeVertices.map(v=>v[1]))
const buckets=new Map()
const address=(x,y)=>(Math.floor((152.5-y)*2)*1000+Math.floor((152.5+x)*2))
if(usarNube)for(const [i,j,k] of bordeFaces){
 const [a,b,c]=[bordeVertices[i],bordeVertices[j],bordeVertices[k]]
 const [x,y,z]=a,u=b[0]-x,v=b[1]-y,w=c[0]-x,r=c[1]-y,D=u*r-v*w
 const entry=[x,y,z,b[2]-z,c[2]-z,r/D,-w/D,-v/D,u/D]
 let lo=address(Math.min(x,b[0],c[0]),Math.max(y,b[1],c[1]))
 let hi=address(Math.max(x,b[0],c[0]),Math.min(y,b[1],c[1]))
 for(let m=Math.floor(lo/1000);m<=Math.floor(hi/1000);m++)for(let n=lo%1000;n<=hi%1000;n++){
   const h=m*1000+n
   if(!bordeCells.has(h))continue
   if(!buckets.has(h))buckets.set(h,[])
   buckets.get(h).push(entry)
 }
}
export function bordeZ(x,y){
 if(!usarNube||x<xmin||x>xmax||y<ymin||y>ymax)return
 const bin=buckets.get(address(x,y))
 if(!bin)return
 for(const [x0,y0,z0,bz,cz,ux,uy,vx,vy] of bin){
   const dx=x-x0,dy=y-y0,u=ux*dx+uy*dy,v=vx*dx+vy*dy
   if(u>=-1e-8&&v>=-1e-8&&u+v<=1.00000001)return z0+u*bz+v*cz
 }
}

export function ensayoFG(x,y,z){return bordeZ(x,y)??z}
