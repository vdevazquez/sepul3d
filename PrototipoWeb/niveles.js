// Secciones LiDAR en la calle de San Bartolomé. En cada rectángulo
// paramétrico la diagonal va desde el sudoeste hacia el nordeste.
import perfil from '../Arte/Villa/SanBartolome/Bartolome.json' with {type:'json'}
const {x0,y0,x1,y1,paso,col}=perfil
export const dentroDelTramo=(x,y)=>x>=x0&&x<=x1&&y>=y0&&y<=y1
export const recorte=perfil
export function alturaTramo(x,y){
 const i=Math.min(col.length-2,Math.max(0,Math.floor((x-x0)/paso)))
 const u=(x-x0)/paso-i
 const a=col[i],b=col[i+1]
 let j=0
 for(;j<a.length-2;j++)if(y<=a[j+1][1]*(1-u)+b[j+1][1]*u)break
 const d=y-a[j][1]*(1-u)-b[j][1]*u
 if(d<=(b[j+1][1]-b[j][1])*u){
   return a[j][2]*(1-u)+b[j][2]*u+(b[j+1][2]-b[j][2])*d/Math.max(.00001,b[j+1][1]-b[j][1])
 }
 const resto=Math.min(0,y-a[j+1][1]*(1-u)-b[j+1][1]*u)
 return a[j+1][2]*(1-u)+b[j+1][2]*u+(a[j+1][2]-a[j][2])*resto/Math.max(.00001,a[j+1][1]-a[j][1])
}
export const cortes=[]
export const caras=[]
for(let i=1;i<col.length;i++){
 const a=col[i-1],b=col[i]
 if(Math.max(a[3][2]-a[4][2],b[3][2]-b[4][2])>.25){
   cortes.push([a,b].map(r=>[r[3][0],(r[3][1]+r[4][1])*.5]))
 }
 for(let j=0;j<a.length-1;j++){
  if(b[j][1]!==b[j+1][1])caras.push([a[j],b[j],b[j+1]])
  if(a[j][1]!==a[j+1][1])caras.push([a[j],b[j+1],a[j+1]])
 }
}
