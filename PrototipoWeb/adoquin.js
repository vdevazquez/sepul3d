// Piedra oscura de la Plaza de España. F01 orienta P01 y F02 la franja P05.
// Los módulos son estimaciones, las juntas y las vetas se dibujan localmente.
import datos from '../Arte/Plaza/Modulos.json' with {type:'json'}
const {A,T,N,filas,columnas}=datos
export function uvPlaza(id,x,y){
 x-=A[0];y-=A[1]
 const p=datos[id]
 return [(x*T[0]+y*T[1])/(filas*p.ancho),1-(x*N[0]+y*N[1])/(columnas*p.fondo)]
}
export function superficiePlaza(n=1024){
 const color=new Uint8ClampedArray(n*n*4),relieve=new Uint8ClampedArray(n*n*4)
 let seed=18701998
 const azar=()=> (seed=seed*16807%2147483647)/2147483647
 const sat=x=>Math.max(0,Math.min(1,x))
 // Una sola tesela para los dos paños con dos escalas de UV diferentes.
 const ancho=datos.P01.ancho*filas,pixel=n/ancho,junta=datos.junta_m*pixel/2
 const ruido=Float32Array.from({length:256*256},()=>azar()*2-1)
 function campo(x,y,esc){
  const px=x*esc,py=y*esc,i=Math.floor(px),j=Math.floor(py)
  const tx=px-i,ty=py-j,p=tx*tx*(3-2*tx),q=ty*ty*(3-2*ty)
  const u=i&255,v=(i+1)&255,k=(j&255)<<8,l=((j+1)&255)<<8
  return ((1-p)*ruido[k+u]+p*ruido[k+v])*(1-q)+((1-p)*ruido[l+u]+p*ruido[l+v])*q
 }
 // Continuidad en los cuatro bordes. El corrimiento no altera el período.
 function traza(m,k=1){
  const arr=[0]
  for(let i=0;i<m;i++)arr.push(arr[i]+1+(azar()-.5)*k)
  return arr.map(x=>n*x/arr[m])
 }
 const anchos=traza(filas,.097),corrimiento=Array.from({length:filas},(_,i)=>
     (.31*(i%3)+.18*azar())*n/columnas)
 for(let i=0;i<n*n;i++){
   const k=i*4,t=azar()
   color[k]=56+t*36;color[k+1]=52+t*37;color[k+2]=49+t*36;color[k+3]=255
   relieve[k]=26+t*32;relieve[k+1]=221+22*azar();relieve[k+3]=255
 }
 for(let r=0;r<filas;r++){
  const izq=anchos[r],der=anchos[r+1],fondo=traza(columnas,.124)
  for(let c=0;c<columnas;c++){
   const arriba=fondo[c]+corrimiento[r],abajo=fondo[c+1]+corrimiento[r]
   const x0=Math.floor(izq-2),x1=Math.ceil(der+2),y0=Math.floor(arriba-2),y1=Math.ceil(abajo+2)
   const grano=azar()*1267,onda=azar()*233,tono=96+25*azar()+8*azar(),temp=azar()*10-5,cuarzo=azar()
   const bisel=1.6+azar()*2.9,oxido=azar()<.071?1:0,s=166+azar()*57,torcido=(azar()-.5)*.021
   const altura=arriba+(abajo-arriba)*.5
   for(let j=y0;j<y1;j++)for(let i=x0;i<x1;i++){
    const x=i+.5,y=j+.5,offset=torcido*(y-altura),ex=Math.min(x-izq-offset,der-x+offset)-junta,ey=Math.min(y-arriba,abajo-y)-junta
    const canto=Math.min(ex,ey),fino=campo(x+grano,y,.348)
    const fraccion=canto<7?Math.min(canto,(ex+ey-.62*bisel)*.707)+.48*campo(x+grano,y,.21)+.74*campo(x+grano,y,.074)+.5*fino:canto
    if(fraccion<-.61)continue
    const k=4*((i+n)%n+((j+n)%n)*n),peso=sat(fraccion+.5),inv=1-peso
    const juntaViva=1-sat(fraccion/bisel),mineral=campo(x+grano,y+onda,.062)
    const crudo=campo(x+grano,y,.016),mota=azar()+azar()-1
    const mica=(mota>.88-.095*cuarzo)?48*cuarzo:(mota<-.813?-33:0)
    const varColor=7*crudo+6*mineral+13*fino+34*mota+mica-22*juntaViva
    const gris=tono+varColor
    color[k]=color[k]*inv+(gris+temp+1+5*oxido)*peso
    color[k+1]=color[k+1]*inv+(gris+.58*temp-oxido)*peso
    color[k+2]=color[k+2]*inv+(gris+.5-.34*temp-8*oxido)*peso
    const relieveCanto=juntaViva*(76+27*mineral+28*fino)
    const alturaPunto=s+15*crudo+16*mineral+8*fino+12*mota-relieveCanto
    const asper=176+20*mineral-8*crudo+16*fino+41*juntaViva+14*mota
    relieve[k]=relieve[k]*inv+alturaPunto*peso
    relieve[k+1]=relieve[k+1]*inv+asper*peso
   }
  }
 }
 return {w:n,h:n,color:new Uint8Array(color.buffer),relieve:new Uint8Array(relieve.buffer),escala:datos.relieve_m}
}
