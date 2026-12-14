// Despiece de la explanada junto a la Casa Consistorial. El dibujo se calcula
// desde juntas en coordenadas métricas, sin muestrear colores de la fotografía.
import datos from '../Arte/Trigo/Firme/Losas.json' with {type:'json'}
const {A,T,N}=datos
export function uvLosa(x,y){
 x-=A[0];y-=A[1]
 return [(x*T[0]+y*T[1]+1)/16,1-(x*N[0]+y*N[1]+.5)/8]
}
export function superficieLosa(){
 const w=2048,h=1024,unidad=w/16
 const color=new Uint8ClampedArray(w*h*4),relieve=new Uint8ClampedArray(w*h*4)
 let seed=1349551
 function alea(){return (seed=seed*16807%2147483647)/2147483647}
 const ruido=new Float32Array(512*512)
 for(let i=0;i<ruido.length;i++)ruido[i]=2*alea()-1
 function piedra(x,y,escala){
  const u=x*escala+224,v=y*escala+98,i=Math.floor(u),j=Math.floor(v)
  const l=u-i,b=v-j,dx=l*l*(3-2*l),dy=b*b*(3-2*b)
  const p=i&511,q=(i+1)&511,r=512*(j&511),s=512*((j+1)&511)
  return ((1-dx)*ruido[r+p]+dx*ruido[r+q])*(1-dy)+((1-dx)*ruido[s+p]+dx*ruido[s+q])*dy
 }
 // Lecho y mortero en las juntas de 12 mm. Se usa una única isla UV para T01.
 for(let k=0;k<color.length;k+=4){
  const n=alea(),u=(n+alea())*27
  color[k]=84+u;color[k+1]=77+u;color[k+2]=64+u;color[k+3]=255
  relieve[k]=11+32*n;relieve[k+1]=231;relieve[k+2]=0;relieve[k+3]=255
 }
 for(const [a,b,c,d,tono]of datos.piezas){
  const x0=(a+1)*unidad,x1=(b+1)*unidad,y0=(c+.5)*unidad,y1=(d+.5)*unidad
  const i0=Math.max(0,Math.floor(x0-1)),i1=Math.min(w,Math.ceil(x1+1))
  const j0=Math.max(0,Math.floor(y0-1)),j1=Math.min(h,Math.ceil(y1+1))
  const r=tono>>16,g=(tono>>8)&255,m=tono&255
  const origen=alea()*4000,base=188+alea()*35,alabeo=alea()*7-3.5
  const canto=1.1+alea()*3.2,frio=alea()*6-3
  for(let j=j0;j<j1;j++)for(let i=i0;i<i1;i++){
   const k=4*(i+j*w)
   const x=i+.5,y=j+.5
   const ex=Math.min(x-x0,x1-x),ey=Math.min(y-y0,y1-y)
   const fino=piedra(i+origen,j,.435)
   const a=Math.min(ex,ey)
   // Redondeo irregular de los cuatro cantos. No altera la superficie de colisión.
   const cerca=a<8
   const corte=cerca?Math.min(a,(ex+ey-.61*canto)*.707)+.49*fino+.87*piedra(i+origen,j,.113):a
   const peso=Math.max(0,Math.min(1,corte+.42))
   if(peso===0)continue
   const desgaste=cerca?1-Math.max(0,Math.min(1,corte/3.6)):0
   const ancho=piedra(i+origen,j,.029),mineral=piedra(i,j+origen,.139)
   const trama=alea()+alea()-1
   const variacion=8*ancho+11*mineral+6*fino+34*trama
   const picado=(trama<-.836||fino*ancho>.79)?44*alea():0
   const n=variacion-picado-21*desgaste
   const musgo=desgaste*desgaste*Math.max(0,ancho*.77+fino*.37-.35)*118
   const inv=1-peso
   color[k]=color[k]*inv+(r+n-musgo)*peso
   color[k+1]=color[k+1]*inv+(g+n-.48*musgo)*peso
   color[k+2]=color[k+2]*inv+(m+n+frio-musgo)*peso
   relieve[k]=relieve[k]*inv+(base+5*ancho+8*mineral+9*fino+13*trama-105*desgaste-picado+alabeo*(x-x0)/32)*peso
   relieve[k+1]=relieve[k+1]*inv+(189+17*mineral+12*trama-14*ancho+38*desgaste)*peso
  }
 }
 return {w,h,color:new Uint8Array(color.buffer),relieve:new Uint8Array(relieve.buffer)}
}
