import {decompress} from 'fzstd'

// Las cotas del origen se expresan como enteros o centésimas.
// Se recupera cada celda sumando al residuo la pendiente de la fila anterior.
function leer(s){
 return decompress(Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),x=>x.charCodeAt(0)))
}
export function recuperarCotas({s,f,c,k}){
 const datos=leer(s),a=Array.from({length:f},()=>Array(c).fill(0)),n=f*c
 if(datos.length!==n*2)throw Error('Cuadrícula de terreno incompleta')
 for(let j=0,i=0;j<f;j++)for(let x=0;x<c;x++,i++){
  const q=datos[i]|(datos[n+i]<<8)
  a[j][x]=((q>>>1)^-(q&1))+(x?a[j][x-1]:0)+(j?a[j-1][x]:0)-(j&&x?a[j-1][x-1]:0)
 }
 if(k!==1)for(const fila of a)for(let x=0;x<c;x++)fila[x]/=k
 return a
}
export function recuperarOclusion({s,indices}){
 const grupos=(Array.isArray(s)?s:[s]).map(leer),a={}
 const pos=grupos.map(()=>0)
 for(const [clave,cuenta,i=0] of indices){
   const b=grupos[i].subarray(pos[i],pos[i]+cuenta)
   let txt=''
   for(let j=0;j<b.length;j+=8192)txt+=String.fromCharCode(...b.subarray(j,j+8192))
   a[clave]=btoa(txt);pos[i]+=cuenta
 }
 if(grupos.some((q,i)=>q.length!==pos[i]))throw Error('Número incorrecto de vértices iluminados')
 return a
}
