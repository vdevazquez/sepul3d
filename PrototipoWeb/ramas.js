import {decompress} from 'fzstd'
import carga from '../Arte/Villa/Vegetacion/Ramas.json' with {type:'json'}
// Ramas.json es una tabla a escala métrica. Los centros son proyecciones
// de ecos medidos. Los fustes y las orientaciones de hojas son de estudio.
export function abrirRamas(){
 const {datos,n,version}=carga
 const bytes=decompress(Uint8Array.fromBase64?Uint8Array.fromBase64(datos):Uint8Array.from(atob(datos),c=>c.charCodeAt(0)))
 if(version!==1||bytes.length!==n*14)throw Error('Tabla de vegetación incompleta')
 return bytes
}
export function copas(){
 const a=abrirRamas(),n=carga.n,q=(i,d)=>a[d*n+i]
 const s=(i,d)=>(q(i,d)<<16|q(i,d+1)<<24)>>16
 const leer=(i,k)=>((q(i,12+(k>>1))>>((k%2)*4))&15)/18
 const lista=[]
 for(let i=0;i<n;i++)lista.push({
    x:s(i,0)/32,y:s(i,2)/32,z:s(i,4)/32,
    a:q(i,6)/32,b:q(i,7)/32,giro:(q(i,8)-128)*Math.PI/256,
    base:q(i,9)/255,indice:q(i,10)/255,luz:q(i,11),
    bordes:[leer(i,0),leer(i,1),leer(i,2),leer(i,3)]
 })
 return lista
}
