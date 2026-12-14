// Se generan los mismos texeles para Blender, Unreal y Three.js.
// La primera fila de la textura corresponde a la cota más alta del paño.
import metrica from './Observacion.json' with {type:'json'}
import lectura from './Hiladas.json' with {type:'json'}
const hiladas=lectura.plantas
const saturar=t=>t<0?0:t>1?1:t
const paso=t=>{t=saturar(t);return t*t*(3-2*t)}
const mezclar=(a,b,t)=>a+(b-a)*t
const ruidoInicial=s=>{
 // Método de Schrage para Park–Miller 16807. Mantiene enteros firmados de 31 bits.
 const r=()=>{
  const hi=s/127773|0,lo=s-hi*127773
  s=16807*lo-2836*hi
  if(s<0)s+=2147483647
  return s/2147483647-.5
 }
 const a=Float32Array.from({length:256*256},r)
 function f(x,y,tile=256){
  const i=Math.floor(x),j=Math.floor(y),u=paso(x-i),v=paso(y-j),m=tile-1
  const p=i&m,q=(i+1)&m,h=(j&m)<<8,k=((j+1)&m)<<8
  return mezclar(mezclar(a[h+p],a[h+q],u),mezclar(a[k+p],a[k+q],u),v)
 }
 return [r,f]
}
export const piezas=[
 {directorio:'Regidor',nombre:'Sillería · Regidor',semilla:540010,repetir:false,ancho_m:9.9381,fondo_m:10.53,cota_inferior_m:77.26,
  tamano_px:[1024,1024],coeficiente_color_sRGB:'f4d8b8',relieve_m:.035,
  UV:'U crece desde la esquina de 0540 en la Plaza del Trigo. En Blender v=(Z−77,26)/10,53. UV glTF=(u,1−v). Las molduras y el zócalo reutilizan la franja del atlas situada bajo la plaza. Vértices de retornos y caras ocultas con su propio desarrollo.'},
 {directorio:'Torreones',nombre:'Mampostería · Castillo',semilla:539009,repetir:true,ancho_m:4,fondo_m:4,cota_inferior_m:76,
  tamano_px:[1024,1024],coeficiente_color_sRGB:'f4dfc1',relieve_m:.083,sigma_altura_mm:4.1015625,
  UV:'El desarrollo métrico de G se conserva al dividir las coordenadas UV de glTF por cuatro. V de glTF en las caras verticales equivale a (80−Z)/4. La única costura longitudinal por cuerpo queda en el dorso.'}]
// El grano aleatorio de cada texel económico corresponde al promedio de
// cuatro texeles de detalle en la misma superficie. Se avanza el generador
// por parejas de filas, sin construir el mapa completo ni alterar la semilla.
function granoLigero(ancho,r) {
 const fila=new Float32Array(ancho)
 let i=ancho
 return ()=>{
  if(i===ancho){
   for(let j=0;j<ancho;j++)fila[j]=r()+r()
   for(let j=0;j<ancho;j++)fila[j]=(fila[j]+r()+r())*.25
   i=0
  }
  return fila[i++]
 }
}
function silleria(d,c,a){
 const [W,H]=d.tamano_px
 const [r,f]=ruidoInicial(d.semilla)
 const ancho=d.ancho_m,alto=d.fondo_m
 const filas=Array.from({length:H},()=>[])
 // El signo de U en la fotografía coincide con la tangente de la arista.
 // El dibujo solo se acentúa donde se anotaron tendeles o llagas.
 for(const g of Object.values(hiladas)){
  for(const grupo of g.tramos)for(const franja of grupo){
   const {alto_m:arriba,bajo_m:abajo,cambio_u_m:x}=franja
   const x0=x[0],x1=x.at(-1),q=[]
   for(let j=1;j<x.length;j++)q.push([r(),r(),r(),r()])
   const min=Math.floor((8.91-Math.max(...arriba)-.027)*H/alto)
   const max=Math.ceil((8.91-Math.min(...abajo)+.027)*H/alto)
   const t={q,x0,x1,x,arriba,abajo}
   for(let j=Math.max(0,min);j<=Math.min(max,H-1);j++)filas[j].push(t)
  }
 }
 const muestra=d.ligera?granoLigero(W,r):r
 const c3=metrica.medianas
 for(let j=0,k=0;j<H;j++){
  const y=8.91-(j+.5)*alto/H
  const baja=y<4,medio=y>=4&&y<6.45,nivel=baja?'PB':medio?'P1':'P2'
  const aspereza=c3[nivel].contraste_3cm/c3.PB.contraste_3cm
  for(let i=0;i<W;i++,k++){
   const x=(i+.5)*ancho/W
   const nube=f(1.63*x+13,1.52*y), veta=f(4.16*x,3.8*y+11)
   const tono=f(8.7*x,9.13*y),med=f(21*x+15,22*y),fino=f(48*x,45*y)
   const poro=f(94*x,108*y),grano=(d.ligera?.509:.54)*med+(d.ligera?.648:.82)*fino+(d.ligera?.315:.74)*poro+.55*muestra()
   const irregular=x+.009*f(9*x+11,8*y)+.005*f(30*x+2,33*y)+.004*grano
   const cota=y+.009*tono+.005*med+.004*grano
   let peso=0,dist=100,cc=0,hue=0,vol=0,arena=0
   for(let n=0;n<filas[j].length;n++){
    const t=filas[j][n]
    if(irregular<t.x0||irregular>t.x1)continue
    const u=(irregular-t.x0)/(t.x1-t.x0),hi=mezclar(t.arriba[0],t.arriba[1],u),lo=mezclar(t.abajo[0],t.abajo[1],u)
    if(cota>hi||cota<lo)continue
    let l=1
    while(l<t.x.length-1&&t.x[l]<irregular)l++
    const v=(cota-lo)/(hi-lo)
    const p=t.q[l-1]
    peso=paso(Math.min(irregular-t.x0,t.x1-irregular)/.087)
    dist=Math.min(hi-cota,cota-lo,l===1?10:irregular-t.x[l-1],l===t.x.length-1?10:t.x[l]-irregular)
    cc=p[0];hue=p[1];vol=p[2];arena=p[3]
    // Un pequeño cambio de plano dentro del sillar, sin crear aristas.
    vol+=p[0]*(v-.5)*.43
    break
   }
   const arranque=baja&&y<1.53
   const luzClara=arranque&&y>.94&&x>6.93&&x<9.44&&y<1.44? .065:0
   const piso=baja?.448:medio?.807:.826
   const hueco=Math.max(0,(-grano-.32)*1.1)
   const bolsillo=paso((-.11-grano-.94*tono-.61*veta)*2.65)
   const granoClaro=paso((.04+grano+.74*med-.52*tono)*2.44)
   const variacion=.056*nube+.054*veta+.092*tono+.296*grano-.124*hueco+.047*granoClaro-.035*bolsillo
   const zocalo=paso((y+.03)/.73)
   const anchoLlaga=(baja?.011:.009)+.004*med+.003*grano+.003*tono
   const junta=peso*(1-paso((dist-anchoLlaga*.26)/(anchoLlaga*1.14)))
   const sombra=peso*(1-paso((dist-.0007)/(.005+anchoLlaga*.33)))
   const masa=piso+luzClara+(baja?.248:.294)*cc*peso+variacion*(baja?1.32:medio?2.11:2.36)
   const ribete=.104*paso((-arena+.06)*2)*peso
   const lum=Math.max(.058,(masa-(.144+ribete)*junta-.147*sombra+.054*granoClaro*junta)*(.88+.12*zocalo))
   if(y<-.006){
    // Cuatro bandas de piedra sin tendel para las molduras y el zócalo.
    // El sombreado se limita al material. No se suponen nuevas piezas.
    const tramo=y+1.62
    const base=tramo>=1.35?.756:x<4.983?(tramo>1.13?.518:.374):.278
    const q=Math.max(.069,base+.094*nube+.113*veta+.112*tono+.257*grano)
    c[3*k]=255*q*(1.025+.047*tono)
    c[3*k+1]=255*q
    c[3*k+2]=255*q*(.896-.047*tono)
    a[k]=255*(.56+.04*veta+.074*tono+.112*grano)
    continue
   }
   const matiz=.06*tono+.091*hue*peso+.052*nube+.024*arena*peso+.035*junta
   c[k*3]=255*lum*((baja?1.016:1.067)+matiz)
   c[k*3+1]=255*lum*(1-.12*matiz)
   c[k*3+2]=255*lum*((baja?.924:medio?.833:.916)-.82*matiz)
   a[k]=255*(.56+.109*vol*peso+.036*veta+(1.07-.07*aspereza)*(.091*tono+.169*grano-.066*hueco)-.282*junta-.095*sombra)
  }
 }
}
function torre(d,c,a){
 const [W,H]=d.tamano_px
 const [r,f]=ruidoInicial(d.semilla)
 const cols=15,rows=22
 const datos=Array.from({length:cols*rows},()=>{
  const pieza=(x,y,n)=>[x,y,n,r(),r(),r(),r(),r(),r()]
  let x=.5+.675*r(),y=.5+.281*r()
  const p=[pieza(x,y,.129*r())]
  if(r()<-.261)p.push(pieza(x>.5?.106:.894, .5+.893*r(), .137))
  if(r()<-.342)p.push(pieza(.5+.848*r(),y>.5?.076:.924,.16))
  return p
 })
 // Cada celda y sus vecinas mantienen la misma ordenación al repetir
 // el mapa. Preparar los grupos una vez evita rehacerlos por texel.
 const vecinas=datos.map((_,i)=>{
   const x=i%cols,y=i/cols|0,grupo=[]
   for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){
    for(const q of datos[((y+b+rows)%rows)*cols+(x+a+cols)%cols])grupo.push([a+q[0],b+q[1],q[2],.183*q[8],q])
   }
   return grupo
 })
 const muestra=d.ligera?granoLigero(W,r):r
 for(let j=0,k=0;j<H;j++)for(let i=0;i<W;i++,k++){
  const u=(i+.5)/W,v=(j+.5)/H
  const f0=f(u*4,v*4,4),f1=f(u*8,v*8,8),f2=f(u*16,v*16,16),f3=f(u*32,v*32,32)
  const f4=f(u*64,v*64,64),f5=f(u*128,v*128,128),f6=f(u*256,v*256)
  const grano=.48*f4+.58*f5+(d.ligera?.562:.64)*f6+.53*muestra()
  const x=u*cols+.48*f1+.378*f2+.145*f3+.101*f4+.08*f5+.03*f6
  const y=v*rows+.415*f(u*4+.312,4*v,4)+.183*f(8*u+.3,v*8,8)+.133*f(16*u+3,v*16,16)+.085*f(32*u+11,v*32,32)+.068*f(64*u+7,v*64,64)+.052*grano
  const ix=Math.floor(x),iy=Math.floor(y)
  let d1=9,d2=9,Q,R,tx=0,ty=0
  const vecinos=vecinas[((iy+rows)%rows)*cols+(ix+cols)%cols]
  const u0=x-ix,v0=y-iy
  for(let i=0;i<vecinos.length;i++){
    const q=vecinos[i],dx=u0-q[0],dy=v0-q[1]
    const t=.362*(dx*dx+dy*dy)+1.214*Math.max(dx*dx,dy*dy)+q[3]*dx*dy+q[2]
    if(t<d1){d2=d1;d1=t;R=Q;Q=q[4];tx=dx;ty=dy}else if(t<d2){d2=t;R=q[4]}
  }
  const salto=.77*(d2-d1)/(1+Math.sqrt(Math.max(0,d1+d2)))+.078*grano
  const cara=paso((salto-.023)/.112),borde=paso((salto-.012)/.047)
  const tono=.129*Q[4]+.084*f0+.074*f2
  // Variación entre bloques y juntas, con la misma mezcla en toda la superficie.
  const co=.835+.583*Q[3]+.228*f3+.202*f4+.128*f1+.172*f0-.166*d1
  const llaga=.89+.233*f2+.182*f3+.146*f1+.148*f0
  const bolsillo=paso((-.083-1.16*grano-.61*f4-.34*f3)*4.18)
  const amp=.344*grano+.129*f5+.124*f6
  const caraPiedra=mezclar(llaga,co,.87*cara+.13*borde)
  const refraccion=paso((f4+f5+.47*grano+.13)*4.6)
  const hueco=bolsillo*(.294+.555*(1-cara))
  // Solo el lado más hundido participa en la oclusión junto a cada pieza.
  // El mortero entre piezas vecinas a igual altura conserva su tono.
  const clin=paso((R[5]-Q[5]+.069)*7.5)
  const razon=paso((f3+.34*Q[4]+.55*f4+.314)*3.15)
  const contacto=paso((salto+.013)/.072)*(1-paso((salto-.067)/.046))
  const valor=Math.min(1.035,Math.max(0,caraPiedra+amp-.533*hueco-.709*contacto*clin*razon+.096*refraccion))
  const luz=.019+valor*(.101+.805*valor)
  c[k*3]=255*luz*(1+.72*tono)
  c[k*3+1]=255*luz*(1-.038*tono)
  c[k*3+2]=255*luz*(1.042-.78*tono)
  const plano=.719+.445*Q[5]+.51*tx*Q[6]+.52*ty*Q[7]-.193*d1
  a[k]=255*(.189+.062*f1+.098*f3+.112*grano+(.73*cara+.27*borde)*(plano-.151)-.145*hueco+.081*refraccion)
 }
}

// La variante para equipos modestos conserva la escala en metros, los
// anclajes y el trazado. Su ruido se muestrea de nuevo a mitad de resolución.
export function fichaLigera(d){
 return {...d,tamano_px:d.tamano_px.map(n=>n/2),ligera:true}
}
// El mismo filtrado en ambos ejes deja la costura periódica. Los pesos
// equivalen a una gaussiana de radio 4 σ con σ=1,05 texeles a 1024².
// Suman 2^20 para que la convolución se resuelva con enteros exactos
// antes del redondeo final, incluso entre motores JavaScript diferentes.
function filtrarAltura(d,a){
 const [w,h]=d.tamano_px
 if(w!==h||![512,1024].includes(w))throw Error('Escala de torreón no prevista')
 const k=w===1024?[281,6725,64936,253143,398406,253143,64936,6725,281]:[558,128755,789950,128755,558]
 const x=new Int32Array(w*h),m=w-1,r=k.length>>1
 for(let j=0,p=0;j<h;j++)for(let i=0;i<w;i++,p++){
  let t=0
  for(let n=0;n<k.length;n++)t+=k[n]*a[j*w+((i+n-r)&m)]
  x[p]=t
 }
 for(let j=0,p=0;j<h;j++)for(let i=0;i<w;i++,p++){
  let t=0
  for(let n=0;n<k.length;n++)t+=k[n]*x[((j+n-r)&m)*w+i]
  a[p]=t/1099511627776
 }
}
export function crearMapas(d){
 const n=d.tamano_px[0]*d.tamano_px[1]
 const c=new Uint8ClampedArray(n*3),a=new Uint8ClampedArray(n)
 ;(d.repetir?torre:silleria)(d,c,a)
 if(d.ligera){
  // Con menos muestras, las juntas y las altas luces quedan más extremas.
  // Se compensa la variación de media y contraste de las propias texturas.
  const k=d.repetir?.915:.94,b=d.repetir?12.4:4.4
  for(let j=0;j<c.length;j++)c[j]=c[j]*k+b
  if(d.repetir)for(let j=0;j<a.length;j++)a[j]=a[j]*.949+7.08
 }
 if(d.sigma_altura_mm)filtrarAltura(d,a)
 return {color:new Uint8Array(c.buffer),altura:new Uint8Array(a.buffer)}
}
