// Calle de la Barbacana. Los 324 triángulos pertenecen a la cara y su arranque.
// Los dos atributos de material se comparten con otros recortes, de ahí el límite de ids.
// Sin alteración geométrica. La textura se calcula en metros sin repetirla ni proyectar imágenes.
import perfil from './Perfil.json' with {type:'json'}
export const ancho=22*4/3,fondo=11*4/3,cota=75.5,relieve=.058,semilla=437250
export function esMuro(a,b,c,t){return (t===1||t===2)&&Math.max(a,b,c)<perfil.n}
export function coordenada(x,y,z){
 const u=(x-perfil.O[0])*perfil.T[0]+(y-perfil.O[1])*perfil.T[1]
 return [u/ancho,(z-cota)/fondo]
}
const paso=(x)=>{x=Math.max(0,Math.min(x,1));return x*x*(3-2*x)}
const mezclar=(a,b,t)=>a+(b-a)*t
export function crearMapas(W=2048){
 const H=W/2
 if(W%2||W<64)throw Error('Se precisa un ancho par para la textura de Barbacana')
 let s=semilla
 const rand=()=>((s=s*16807%2147483647)/2147483647)-.5
 const tone=new Uint8ClampedArray(W*H*4),bump=new Uint8ClampedArray(W*H*4)
 const seeds=Float32Array.from({length:256*256},rand)
 const noise=(x,y)=>{
  const i=Math.floor(x),j=Math.floor(y),f=paso(x-i),g=paso(y-j),a=(j&255)<<8,b=((j+1)&255)<<8,v=i&255,w=(i+1)&255
  return mezclar(mezclar(seeds[a+v],seeds[a+w],f),mezclar(seeds[b+v],seeds[b+w],f),g)
 }
 // Se cambia de escala al llegar a la franja rugosa que precede a la pared.
 // Los módulos y la dispersión son convenciones gráficas, sin conteo de piezas.
 function campo(nx,ny){
  const celda=()=>{
   const forma=(x,y)=>[x,y,rand(),rand(),rand(),rand(),rand(),rand(),rand()]
   const a=[forma(.5+.92*rand(),.5+.82*rand())]
   if(rand()<-.25)a.push(forma(1-a[0][0],1-a[0][1]))
   return a
  }
  // Conservar todas las semillas del paño anterior y completar el campo por los tres bordes.
  const tabla=Array.from({length:(nx+8)*(ny+8)},celda)
  const s0=s
  s=nx*429319+ny*62807
  const nuevo=new Map()
  for(let j=-5;j<=Math.ceil(ny*4/3)+4;j++)for(let i=-5;i<=Math.ceil(nx*4/3)+4;i++){
   if(i< -4||j< -4||i>=nx+4||j>=ny+4)nuevo.set(j*256+i,celda())
  }
  s=s0
  const v=new Float64Array(7)
  return (x,y,ruido)=>{
   const ix=Math.floor(x),iy=Math.floor(y)
   let d=99,m=99,p,dx=0,dy=0
   for(let j=iy-1;j<=iy+1;j++)for(let i=ix-1;i<=ix+1;i++){
    for(const q of (i< -4||j< -4||i>=nx+4||j>=ny+4?nuevo.get(j*256+i):tabla[(j+4)*(nx+8)+i+4])){
     const a=x-i-q[0],b=y-j-q[1],t=a*a+b*b+.33*q[2]+.19*q[8]*a*b
     if(t<d){m=d;d=t;p=q;dx=a;dy=b}else if(t<m)m=t
    }
   }
   v[0]=(m-d)/(1+Math.sqrt(Math.max(0,d+m)))+.055*ruido
   v[1]=p[3];v[2]=p[4]+(p[5]*dx+p[6]*dy)*.62-.14*d
   v[3]=p[7];v[4]=p[8];v[5]=dx;v[6]=dy
   return v
  }
 }
 const fabrica=campo(69,51),roca=campo(38,36)
 let semillaExtra=615829
 const extra=()=>((semillaExtra=semillaExtra*16807%2147483647)/2147483647)-.5
 const tabla=perfil.perfil
 const rasante=Array.from({length:W},(_,j)=>{
  const t=Math.max(0,Math.min(tabla.length-1,(j+.5)*22/(W*.75)-.5))
  const i=Math.min(tabla.length-2,Math.floor(t))
  return mezclar(tabla[i][1],tabla[i+1][1],paso(t-i))
 })
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
  // La primera línea de una DataTexture se lee desde abajo, sin flipY.
  const x=(i+.5)*22/(W*.75),y=(j+.5)*11/(H*.75),k=4*(j*W+i)
  const n0=noise(x*.63,y*.8),n1=noise(x*2.73+13,y*2.53+62),n2=noise(x*7.48+97,y*9.23),n3=noise(x*16,y*19),n4=noise(x*37+67,y*35)
  const q=n1+.58*n2+.34*n3+.22*n4
  const grano=n3+.69*n4+.46*(i<W*.75&&j<H*.75?rand():extra())+.45*n2
  const z=y+cota,contacto=z-rasante[i]+.34*n1+.12*n2+.08*n3+.055*n4
  const f=paso(.5+contacto*1.28)
  let co=0,h=0,r=0,v=0,b=0
  if(f>.0001){
   const a=fabrica(x*69/22+.36*q+.17*n0,y*51/11+.23*n1+.124*n2+.072*n3+.04*n4+.09*n0,grano)
   const cara=paso((a[0]-.015)*10),junto=paso((a[0]-.028)*34)
   const piedra=.746+.37*a[1]+.09*a[2]-.06*(1-cara)
   const junta=.669+.18*n2+.09*n1
   co+=f*(mezclar(junta,piedra,junto)+.135*grano+.105*n0+.074*q)
   h+=f*(.149+.091*grano+.106*n1+(.43+.286*a[2]+.15*grano)*cara)
   r+=f*(.043+.094*a[3]+.04*n0);v+=f*(.023+.037*a[4]);b+=f*(-.022-.089*a[3]+.026*n1)
  }
  if(f<.9999){
   const a=roca(x*38/22+.45*q+.49*n0,y*36/11+.42*n1+.28*n2+.17*n3+.37*n0,grano)
   const veta=paso(a[0]*13),hueco=paso((-n1-.5*n2-.31*n3-.32)*3.5)
   co+=(1-f)*(.50+.165*a[1]+.24*q+.17*grano+.27*n0+.115*veta-.164*hueco)
   h+=(1-f)*(.41+.196*a[2]+.26*q+.143*grano+.115*n0+.18*veta-.18*hueco)
   r+=(1-f)*(.013+.029*a[3]);v+=(1-f)*.015;b+=(1-f)*(.03-.04*a[3])
  }
  // La confianza en el aparejo es menor cerca de la curva sur.
  const apoyo=.49+.51*paso((x-2)/10)
  const base=.82+.18*paso((z-75.9)*.55)
  co=mezclar(.70,co,apoyo)*base
  h=mezclar(.47,h,apoyo)
  tone[k]=255*(co+r);tone[k+1]=255*(co+v);tone[k+2]=255*(co+b);tone[k+3]=255
  bump[k]=bump[k+1]=bump[k+2]=255*h;bump[k+3]=255
 }
 return {width:W,height:H,color:new Uint8Array(tone.buffer),altura:new Uint8Array(bump.buffer)}
}
const memoria=new WeakMap()
function capas(T){
 if(memoria.has(T))return memoria.get(T)
 const {width,height,color,altura}=crearMapas()
 function mapa(d){
  const t=new T.DataTexture(d,width,height,T.RGBAFormat,T.UnsignedByteType)
  t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true
  t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true
  return t
 }
 // El mismo búfer alimenta los tres paños. El rectángulo de Borde no sale de la zona interior.
 // Los remates y reversos fuera de la zona frontal sí repiten el patrón.
 const textura=mapa(color),normal=mapa(altura)
 const cara=t=>{
  const v=t.clone()
  // glTF da en cada bucle (U,1-V). Las DataTexture conservan la primera fila inferior.
  v.repeat.set(1/ancho,-1/fondo)
  v.offset.set(0,(1-cota)/fondo)
  v.needsUpdate=true
  return v
 }
 const resultado={textura,normal,muro:cara(textura),bulto:cara(normal)}
 memoria.set(T,resultado)
 return resultado
}
export function materialMuro(T){
 const {textura,normal}=capas(T)
 const m=new T.MeshStandardMaterial({color:0xb4ad9f,roughness:.94,metalness:0,map:textura,bumpMap:normal,bumpScale:relieve})
 m.name='Barbacana · muralla de poniente'
 return m
}

// Compartir el aparejo de Barbacana solo con las dos primitivas cuya UV se midió en ese plano.
export function sobreMuro(T,material){
 if(!['Mampostería · Remate_ensayo','Mampostería · Merlones_ensayo'].includes(material.name))return false
 const {muro,bulto}=capas(T)
 material.map=muro;material.bumpMap=bulto;material.bumpScale=relieve;material.roughness=.94
 return true
}
