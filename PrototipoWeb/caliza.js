// Muestra original de piedra partida y cal. No contiene píxeles de fotografías.
// Matriz en coordenadas UV de glTF. El color es un factor RGB lineal para COLOR_0.
export const periodo=3,escalaRelieve=.054
export function caliza(n=768,clara=false){
 let semilla=1300543
 const azar=()=> (semilla=semilla*16807%2147483647)/2147483647
 const sat=x=>Math.min(1,Math.max(0,x)),alisa=x=>{x=sat(x);return x*x*(3-2*x)}
 const color=new Uint8ClampedArray(n*n*4),relieve=new Uint8ClampedArray(n*n*4)
 const nx=clara?12:14,ny=clara?16:19
 // Un lecho irregular. Variar la altura de varias hiladas a la vez rompe la cuadrícula.
 const cambio=Array.from({length:ny},()=>azar()*.45)
 const sem=Array.from({length:nx*ny},(_,i)=>{
  const fila=i/nx|0
  const x=.08+azar()*.84,y=.08+azar()*.7+cambio[fila]
  const piedra=(x,y,w)=>[x,y,w,
      .76+azar()*.29, .52+azar()*.35,azar()-.5,azar()-.5,azar()-.5]
  const s=[piedra(x,y,(azar()-.5)*.34)]
  if(azar()<.47)s.push(piedra(x>.5?.14:.86,azar()*.78+.11,.035))
  if(azar()<.19)s.push(piedra(azar()*.8+.1,y>.58?.13:.85,.07))
  return s
 })
 const muestra=()=>Float32Array.from({length:256*256},()=>azar()-.5),campo=muestra()
 function ruido(u,v,m){
   const f=u*m,g=v*m,mask=m-1,a=Math.floor(f),b=Math.floor(g),tx=alisa(f-a),ty=alisa(g-b)
   const x=a&mask,l=(a+1)&mask,y=(b&mask)<<8,t=((b+1)&mask)<<8
   return (1-ty)*(campo[x+y]*(1-tx)+campo[l+y]*tx)+ty*(campo[x+t]*(1-tx)+campo[t+l]*tx)
 }
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
   const k=4*(j*n+i),u=(i+.5)/n,v=(j+.5)/n
   const veta=ruido(u,v,8)+.53*ruido(u,v,16),chico=ruido(u,v,128),fino=ruido(u,v,256)
   const x=u*nx+.23*ruido(u,v,16)+.14*ruido(u,v,32)+.064*ruido(u,v,64)+.041*chico+.028*fino
   const y=v*ny+.19*ruido(u+.5,v,16)+.12*ruido(u+.5,v,32)+.085*ruido(u+.5,v,64)+.058*ruido(u+.5,v,128)+.03*ruido(u+.5,v,256)
   const xx=Math.floor(x),yy=Math.floor(y)
   let d=99,d2=99,sx=0,sy=0,actual
   for(let b=yy-1;b<=yy+1;b++)for(let a=xx-1;a<=xx+1;a++){
     for(const v of sem[((b+ny)%ny)*nx+(a+nx)%nx]){
     const dx=x-a-v[0],dy=y-b-v[1]
     const q=dx*dx+dy*dy-.17*Math.abs(dx*dy)+v[2]
     if(q<d){d2=d;d=q;sx=dx;sy=dy;actual=v}
     else if(q<d2)d2=q
     }
   }
   const grano=(azar()-.5)*.53+fino*.74+chico*.62+ruido(u,v,64)*.42
   const margen=(d2-d)/(1+Math.sqrt(Math.max(0,d+d2)))+.062*grano
   const cara=alisa((margen-.014)/.085),limite=alisa((margen-.014)/.022)
   const picadura=alisa((-grano-.32)*2.8)
   const plano=actual[4]+actual[5]*sx*.43+actual[6]*sy*.4-.115*d
   const sup=.12+veta*.06+grano*.084+(plano-.15)*(.72*cara+.28*limite)-.116*picadura
   const co= .275+.13*veta+.20*grano+(.32+.68*cara)*limite*(actual[3]-.24)-.21*picadura
   const tono=actual[7]+veta*.66
   if(clara){
    // Paños de la Cárcel. La cal enrasada conserva la variación de tono
    // del árido y casi colmata las juntas. El relleno varía de una zona a otra.
    const cal=alisa(.78+.46*veta-.44*ruido(u,v,4)+.18*ruido(u,v,32))
    const fondo=.912+.068*grano+.053*veta+.037*ruido(u,v,4)-.025*picadura
    const mezcla=.245+.405*(1-cal)
    const o=fondo+mezcla*(co-.83)
    const avellana=tono*(.037+.06*(1-cal))
    color[k]=255*(o+avellana)
    color[k+1]=255*(o-.05*avellana)
    color[k+2]=255*(o-.91*avellana+.013)
    relieve[k]=relieve[k+1]=relieve[k+2]=255*(.49+(.61+.39*(1-cal))*(sup-.49)+.027*grano)
   }else{
    color[k]=255*(co+.02*tono)
    color[k+1]=255*(co-.025*tono)
    color[k+2]=255*(co-.075*tono+.025)
    relieve[k]=relieve[k+1]=relieve[k+2]=255*sup
   }
   color[k+3]=relieve[k+3]=255
 }
 return {n,color:new Uint8Array(color.buffer),relieve:new Uint8Array(relieve.buffer),periodo,escalaRelieve:clara?.008:escalaRelieve}
}
