// Plaza del Trigo, delante de la Cárcel. La posición de los paños se calcula en metros.
// Constan en Mediciones.json la lectura fotográfica y la variación de las dos cámaras.
// Ninguna imagen de consulta entra en el material. La rugosidad y el desgaste se sintetizan.
import mod from './Modulo.json' with {type:'json'}
const {A,T,N,u0,v0,ancho_m:ancho,fondo_m:fondo,cenefa,campo}=mod
export const matrizCarcel=[
 [T[0]/ancho,T[1]/ancho,-(A[0]*T[0]+A[1]*T[1]+u0)/ancho],
 [-N[0]/fondo,-N[1]/fondo,1+(A[0]*N[0]+A[1]*N[1]+v0)/fondo]]
export function uvCarcel(x,y){
 x-=A[0];y-=A[1]
 return [(x*T[0]+y*T[1]-u0)/ancho,1-(x*N[0]+y*N[1]-v0)/fondo]
}
const clip=x=>x<0?0:x>1?1:x
const rads=campo.giro_grados*Math.PI/180,cs=Math.cos(rads),sn=Math.sin(rads)
const [ox,oy]=campo.centro_uv_girado_m,paso=campo.paso_m,faja=campo.faja_m,cuadro=paso-faja
const orilla=cenefa.orilla,bandas=cenefa.juntas_d_m
const fin=cenefa.ancho_m,marcas=cenefa.juntas_s_m.slice()
// Fuera del tramo con seis lecturas se varía el largo nominal alrededor de 1,20 m.
while(marcas[marcas.length-1]<25){
 const t=marcas.length
 marcas.push(marcas[t-1]+1.11+.18*(semilla(t,751)&255)/255)
}
// La curva usa bisectrices en los cambios de dirección. Cada sección transversal
// conserva una progresiva única aunque la losa se estreche al girar.
const perfiles=(()=>{
 let acum=0
 const tramos=orilla.slice(1).map(([x,y],i)=>{
  const [a,b]=orilla[i],u=x-a,v=y-b,w=Math.hypot(u,v)
  const p={a,b,u:u/w,v:v/w,w,inicio:acum}
  acum+=w
  return p
 })
 for(let j=0;j<tramos.length;j++){
  const p=tramos[j],k=tramos[j-1],s=tramos[j+1]
  function sesgo(q){return (p.u*q.v-p.v*q.u)/(1+p.u*q.u+p.v*q.v)}
  p.e=k?sesgo(k):0
  p.f=s?sesgo(s):0
  p.g=k?p.u+k.u:0
  p.h=k?p.v+k.v:0
 }
 return tramos
})()
function orla(x,y){
 let i=perfiles.length-1
 while(i>0){
  const p=perfiles[i]
  if((x-p.a)*p.g+(y-p.b)*p.h>=0)break
  i--
 }
 return perfiles[i]
}
function punto(x,y){
 const p=orla(x,y),u=x-p.a,v=y-p.b
 const d=u*p.v-v*p.u
 return [p.inicio+(u*p.u+v*p.v-d*p.e)*p.w/(p.w+d*(p.f-p.e)),d]
}
export function patronCarcel(x,y){
 const a=x-A[0],b=y-A[1],u=a*T[0]+b*T[1],v=a*N[0]+b*N[1]
 const [s,d]=punto(u,v)
 const c=u*cs+v*sn-ox,g=-u*sn+v*cs-oy
 const X=c-Math.round(c/paso)*paso,Y=g-Math.round(g/paso)*paso
 return {u,v,s,d,X,Y,tipo:d<=fin?'cenefa':Math.abs(X)<=faja*.5||Math.abs(Y)<=faja*.5?'faja':'piedra'}
}
function recorte(w,h){
 // Se conserva una orla exterior del mismo material para las huellas de filtrado.
 const a=new Int32Array(h).fill(w),b=new Int32Array(h),esc=w/ancho
 const pol=mod.contorno_uv_m.map(([x,y])=>[(x-u0)*esc,(y-v0)*esc])
 const margen=Math.ceil(.39*esc)
 for(let j=0;j<h;j++){
  const y=j+.5
  let izq=w,der=0
  for(let m=0,n=pol.length-1;m<pol.length;n=m++){
   const [u,v]=pol[m],[s,t]=pol[n]
   if((v>y)===(t>y))continue
   const x=u+(s-u)*(y-v)/(t-v)
   izq=Math.min(izq,x);der=Math.max(der,x)
  }
  if(der<=izq)continue
  for(let k=Math.max(0,j-margen),l=Math.min(h,j+margen+1);k<l;k++){
   a[k]=Math.max(0,Math.min(a[k],Math.floor(izq)-margen))
   b[k]=Math.min(w,Math.max(b[k],Math.ceil(der)+margen))
  }
 }
 return [a,b]
}
function semilla(i,j){
 let t=Math.imul(i,0x4349bb63)^Math.imul(j,0xb7d2ab5d)^mod.semilla
 t=Math.imul(t^(t>>>16),0x7feb352d)
 t=Math.imul(t^(t>>>15),0x846ca68b)
 return (t^(t>>>16))>>>0
}
function interpolar(a,x,y){
 const i=Math.floor(x),j=Math.floor(y),p=i&255,q=(i+1)&255,r=(j&255)<<8,s=((j+1)&255)<<8
 const m=x-i,n=y-j,h=m*m*(3-2*m),g=n*n*(3-2*n)
 return ((1-h)*a[r+p]+h*a[r+q])*(1-g)+((1-h)*a[s+p]+h*a[s+q])*g
}
export function superficieCarcel(w=2048){
 if(w!==2048&&w!==1024)throw RangeError('Resolución T02 · 2048 o 1024')
 const h=w>>1,delta=ancho/w,escala=mod.altura_m
 const color=new Uint8ClampedArray(w*h*4),relieve=new Uint8ClampedArray(w*h*4)
 const [left,right]=recorte(w,h)
 const ruido=new Float32Array(65536)
 const cx=new Float32Array(65536),cy=new Float32Array(65536),tinte=new Uint32Array(65536)
 let seed=mod.semilla
 function azar(){return (seed=seed*16807%2147483647)/2147483647}
 for(let i=0;i<65536;i++){
  ruido[i]=2*azar()-1
  cx[i]=.08+.84*azar()
  cy[i]=.08+.84*azar()
  tinte[i]=semilla(i,83)
 }
 for(let k=0;k<color.length;k+=4){
  color[k]=178;color[k+1]=163;color[k+2]=146;color[k+3]=255
  relieve[k]=170;relieve[k+1]=200;relieve[k+3]=255
 }
 for(let j=0;j<h;j++){
  const v=(j+.5)*delta+v0
  for(let i=left[j],k=4*(i+j*w);i<right[j];i++,k+=4){
   const u=(i+.5)*delta+u0
   const p=orla(u,v),dx=u-p.a,dy=v-p.b
   const d=dx*p.v-dy*p.u
   const amplia=interpolar(ruido,u*1.41+4,v*1.72+20)
   const veta=interpolar(ruido,u*4.85-v*.74+441,v*8.46+27)
   const mancha=interpolar(ruido,u*19.2+56,v*21.85-u*3.3+107)
   const fino=interpolar(ruido,u*48.3+12,v*52.4+89)
   const polvo=azar()+azar()-1
   let borde,esquina,celda,arido=false
   if(d<=fin){
    const row=d<bandas[1]?0:d<bandas[2]?1:2
    const s=p.inicio+(dx*p.u+dy*p.v-d*p.e)*p.w/(p.w+d*(p.f-p.e))+(.026*row*amplia+.013*veta)
    let l,r,t
    if(s<marcas[0]){
     t=Math.floor((s-marcas[0])/1.2);l=marcas[0]+t*1.2;r=l+1.2
    }else if(s<marcas[marcas.length-1]){
     t=0
     while(s>marcas[t+1])t++
     l=marcas[t];r=marcas[t+1];t++
    }else{
     t=Math.floor((s-marcas[marcas.length-1])/1.2)
     l=marcas[marcas.length-1]+t*1.2;r=l+1.2;t+=marcas.length
    }
    const a=Math.min(s-l,r-s),b=Math.min(row?d-bandas[row]:.82,bandas[row+1]-d)
    borde=Math.min(a,b);esquina=a+b
    celda=semilla(t,row+331)
   }else{
    const x=u*cs+v*sn-ox+.5*faja,y=-u*sn+v*cs-oy+.5*faja
    const ix=Math.floor(x/paso),iy=Math.floor(y/paso),f=x-ix*paso,g=y-iy*paso
    if(g<faja||f<faja){
     let a,b,grupo
     if(g<faja){
      const linea=g<faja*.5?0:1
      const corto=faja+cuadro*.5+.115*((semilla(ix,iy*2+linea)&255)/255-.5)
      const parte=f<faja?0:f<corto?1:2
      b=Math.min(g,faja-g,Math.abs(g-faja*.5))
      a=f<faja?Math.min(f,faja-f):Math.min(f-faja,paso-f,Math.abs(f-corto))
      grupo=linea*3+parte
     }else{
      const linea=f<faja*.5?0:1
      a=Math.min(f,faja-f,Math.abs(f-faja*.5))
      const corto=faja+cuadro*.5+.124*((semilla(ix*2+linea,iy)&255)/255-.5)
      b=Math.min(g-faja,paso-g,Math.abs(g-corto))
      grupo=6+linea*2+(g<corto?0:1)
     }
     borde=Math.min(a,b,d-fin);esquina=a+b
     celda=semilla(ix*19+grupo,iy-29)
    }else{
     // Campo de piedras individuales. El paso medio es una hipótesis visual.
     // La deformación suave y el desplazamiento del centro evitan una retícula regular.
     arido=true
     const X=9.4*u+1.3*v+.19*veta+.075*mancha,Y=10.6*v-1.56*u+.17*mancha-.046*fino
     const I=Math.floor(X),J=Math.floor(Y)
     let a=8,b=8,id=0
     for(let jj=J-1;jj<=J+1;jj++){
      const n=(jj&255)<<8
      for(let ii=I-1;ii<=I+1;ii++){
       const z=n+(ii&255),dx=X-ii-cx[z],dy=Y-jj-cy[z]
       const d0=dx*dx+dy*dy
       if(d0<a){b=a;a=d0;id=z}else if(d0<b)b=d0
      }
     }
     borde=Math.min(d-fin,f-faja,paso-f,g-faja,paso-g,.051*(Math.sqrt(b)-Math.sqrt(a)))
     esquina=borde+.06
     celda=tinte[id]
    }
   }
   const tono=(celda&255)/255-.5,temperatura=((celda>>>8)&255)/255-.5
   const desgaste=((celda>>>16)&255)/255,rotura=(celda>>>24)/255
   const irregular=mancha*.0056+fino*.0031+veta*.0048+polvo*.0028
   const bisel=arido?borde:Math.min(borde,(esquina-.010-.021*rotura)*.7071)
   const distancia=bisel+irregular-(arido?.0058:.0065)
   const pieza=clip(.5+distancia/delta)
   const caida=1-clip(distancia/(arido?.012:.012+.009*desgaste))
   const grano=10*mancha+8*fino+22*polvo+11*veta+8*amplia
   const hoyos=polvo<-.795||fino*mancha>.59?42*azar():0
   const vetaFria=clip((.58*veta-.32*amplia+.24*fino-.31)*3.1)
   const humedad=clip(.33-1.21*amplia+.51*veta-.52*mancha)*caida*caida
   const estria=arido?0:clip((.065-Math.abs(veta*.44+amplia*.74+mancha*.08+.09*tono))/.065)
   const n=grano+(arido?42:25)*tono-23*caida-hoyos-22*humedad+7*vetaFria+estria*11
   const rosa=clip((1.52-d)*.75)
   const r=(arido?184:191)+n-7*rosa+temperatura*10
   const g=(arido?171:179)+n-15*rosa+temperatura*3+humedad*5
   const b=(arido?151:162)+n-14*rosa-temperatura*14+vetaFria*5
   const base=117+grano*.92-19*humedad+3*mancha
   color[k]=base+10+(r-base-10)*pieza
   color[k+1]=base+(g-base)*pieza
   color[k+2]=base-13+(b-base+13)*pieza
   const z=(arido?190:204)+16*tono+9*fino+6*veta+11*mancha+13*polvo-hoyos-87*caida
   const t=(arido?207:186)+12*fino+10*mancha+17*polvo+23*caida-15*humedad
   relieve[k]=(37+17*polvo+8*mancha)*(1-pieza)+z*pieza
   relieve[k+1]=(230+7*fino)*(1-pieza)+t*pieza
  }
 }
 return {w,h,color:new Uint8Array(color.buffer),relieve:new Uint8Array(relieve.buffer),escala}
}
