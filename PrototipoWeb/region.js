import {local} from './parches.js'
import {dentroDelTramo,alturaTramo} from './niveles.js'
// Datos derivados de cuatro teselas de la tercera cobertura LiDAR del PNOA.
// Las mismas columnas y diagonales se usan en Three, en Node y al entrar a pie.
import {decompress} from 'fzstd'
import capas from '../Arte/Villa/Exterior/Capas.json' with {type:'json'}
const abrir=d=>decompress(Uint8Array.fromBase64?Uint8Array.fromBase64(d):Uint8Array.from(atob(d),c=>c.charCodeAt(0)))
export const lado=1197,paso=1.25,radio=747.5
function componer(){
 const n=lado*lado,p=new Int16Array(n)
 const bytes=abrir(capas.Terreno)
 if(bytes.length!==n*2)throw Error('Superficie exterior incompleta')
 for(let j=0,k=0;j<lado;j++)for(let i=0;i<lado;i++,k++){
    p[k]=(bytes[k]|bytes[k+n]<<8)+(i?p[k-1]:0)+(j?p[k-lado]:0)-(i&&j?p[k-lado-1]:0)
 }
 return p
}
export const alturasVilla=componer()
export function alturaVilla(x,y){
 if(dentroDelTramo(x,y))return alturaTramo(x,y)
 const z=local(x,y)
 if(z!==undefined)return z
 const i=Math.max(0,Math.min(lado-1,(x+radio)*.8)),j=Math.max(0,Math.min(lado-1,(radio-y)*.8))
 const a=Math.min(lado-2,i|0),b=Math.min(lado-2,j|0)
 const u=i-a,v=j-b,k=b*lado+a,g=alturasVilla
 return .01*(u+v<=1?g[k]*(1-u-v)+g[k+1]*u+g[k+lado]*v:g[k+lado+1]*(u+v-1)+g[k+1]*(1-v)+g[k+lado]*(1-u))
}
function reconstruir(){
 const s=abrir(capas.Cubiertas),view=new DataView(s.buffer,s.byteOffset,s.byteLength)
 const i=(p,n=2)=>n===2?view.getUint16(p,true):view.getUint32(p,true)
 const total=i(2),n=i(4,4),m=i(8,4)
 let k=12,vertice=0,cara=0
 const v0=k+total*23,z0=v0+8*n,t0=z0+2*n
 if(i(0)!==2||s.length!==t0+6*m)throw Error('Registro de cubiertas incompleto')
 const i32=(k,o)=>s[k+o*n]|s[k+(o+1)*n]<<8|s[k+(o+2)*n]<<16|s[k+(o+3)*n]<<24
 const c=(k,o)=>s[t0+k+o*m]|s[t0+k+(o+1)*m]<<8
 const piezas=new Map()
 for(let j=0;j<total;j++,k+=23){
   const id=i(k),nv=i(k+2),nt=i(k+4),nl=i(k+6)
   let x=view.getInt32(k+8,true),y=view.getInt32(k+12,true)
   const z=view.getInt16(k+18,true)
   const suelo=view.getInt16(k+16,true)*.01,color=[s[k+20],s[k+21],s[k+22]]
   const v=[],t=[],l=[]
   for(let h=0;h<nv;h++,vertice++){
     x+=i32(vertice+v0,0);y+=i32(vertice+v0,4)
     const delta=(s[z0+vertice]|s[z0+n+vertice]<<8)<<16>>16
     v.push([x/25600,y/25600,(z+delta)*.01])
   }
   for(let h=0;h<nt+nl;h++,cara++){
     const a=c(cara,0),b=c(cara,2),d=c(cara,4)
     if(a>=nv||b>=nv||(h<nt?d>=nv:d!==65535))throw Error('Arista fuera de su huella')
     if(h<nt)t.push([a,b,d])
     else l.push([a,b])
   }
   piezas.set(id,{id,v,t,l,suelo,color,cima:Math.max(...v.map(q=>q[2]))})
 }
 if(vertice!==n||cara!==m||piezas.size!==total)throw Error('Recuento de cubiertas incoherente')
 return piezas
}
export const ampliacion=reconstruir()
