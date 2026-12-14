// Horneado aritmético autónomo desde las funciones originales de Three.js.
// No lee fotos. El PNG de altura solo controla el sombreado a escala de junta.
import {writeFileSync,readFileSync} from 'node:fs'
import {deflateSync,crc32} from 'node:zlib'
import {createHash} from 'node:crypto'
import {canto,density} from '../../../../../PrototipoWeb/humedad.js'
import {sobreCanal} from './canaleta.js'
import bandas from './Bandas_estudio.json' with {type:'json'}
import firme from './../../../firme.json' with {type:'json'}
const w=4096,h=1024,dx=.023,dy=.016,wm=w*dx,hm=h*dy,u0=-20.5,v0=6.4
const a=294*Math.PI/180,ux=Math.sin(a),uy=Math.cos(a),vx=Math.cos(a),vy=-Math.sin(a)
const b=firme[0].azimut*Math.PI/180,f=Math.sin(b)/1.86,g=Math.cos(b)/1.86
const fin=bandas.datos.at(-1)[5],canal=bandas.ancho_canal*.5,bord=bandas.ancho_bordillo*.5
const imagen=canto().image,ruido=density.value.image
const hash=x=>createHash('sha256').update(x).digest('hex')
const ruta=nombre=>new URL(nombre,import.meta.url)
const clip=x=>Math.max(0,Math.min(1,x))
const smooth=(a,b,x)=>{const q=clip((x-a)/(b-a));return q*q*(3-2*q)}
const fract=x=>x-Math.floor(x)
const linear=Array.from({length:256},(_,i)=>i<=10.31475?i/3294.6:((i/255+.055)/1.055)**2.4)
const srgb=x=>Math.round(255*clip(x<=.0031308?12.92*x:1.055*x**(1/2.4)-.055))
function patina(u,v,k){
 const x=fract(u)*ruido.width-.5,y=fract(v)*ruido.height-.5
 const i=Math.floor(x),j=Math.floor(y),a=x-i,b=y-j
 const p=(m,n)=>ruido.data[4*((n&255)*256+(m&255))+k]
 return ((p(i,j)*(1-a)+p(i+1,j)*a)*(1-b)+(p(i,j+1)*(1-a)+p(i+1,j+1)*a)*b)/255
}
function canalColor(u,v,dist,z){
 const moteado=patina(v*.41,u*.31,2)
 const finReal=fin-u-.36*moteado-.13*Math.abs(v)
 const fade=smooth(0,.80,u)*smooth(0,1.70,finReal)
 if(!fade)return
 const aa=.005
 const med=1-smooth(-aa,aa,Math.abs(v)-canal),lado=smooth(-aa,aa,dist+bord),rampa=smooth(-aa,aa,dist-bord)
 const pieza=Math.max(lado,med)*fade
 if(!pieza)return
 const fase=u/(.68+.11*lado)+.23*lado+(v>=0?.43:0)*lado
 const grano=patina(v*.87,u*1.69,0),sombra=patina(v*.49,u*.52,1)
 const junta=1-smooth(0,.017,Math.abs(fract(fase+.5)-.5))
 const margen=Math.min(Math.abs(Math.abs(v)-canal),Math.abs(Math.abs(dist)-bord))
 const filete=1-smooth(0,.012+aa,margen)
 const variacion=fract(52.982*fract(.231*Math.floor(fase)+.07))
 const detalle=Math.max(filete,junta*(1-rampa))
 const brillo=(.85+.165*grano+.151*sombra)*(1+(variacion-.5)*.16*(1-rampa))*(1-.44*detalle)
 z[0]=z[0]*(1-pieza)+(.480-.192*rampa)*brillo*pieza
 z[1]=z[1]*(1-pieza)+(.429-.159*rampa)*brillo*pieza
 z[2]=z[2]*(1-pieza)+(.356-.120*rampa)*brillo*pieza
 z[3]=z[3]*(1-pieza)+(.612+.055*(grano-.5)-.088*detalle)*pieza
}
function pintar(x,y,z){
 const u=fract(x*f+y*g),v=fract(x*g-y*f)
 const k=(Math.floor(v*512)*512+Math.floor(u*512))*4
 z[0]=linear[imagen.data[k]];z[1]=linear[imagen.data[k+1]];z[2]=linear[imagen.data[k+2]]
 z[3]=clip(.025+1.245*z[0])
 if(x< -19&&x> -56&&y>24.5&&y<40.5){
  const [s,e,r,l]=sobreCanal(x,y)
  if(s>0&&s<fin)canalColor(s,e,Math.max(r,l),z)
 }
}
function filas(){
 // El margen mitiga filtración de los mipmaps. El color exterior no añade superficie.
 const pol=firme[0].puntos.map(([x,y])=>[(x*ux+y*uy-u0)/dx,(v0+hm-x*vx-y*vy)/dy])
 const clips=new Uint8Array(w*h)
 for(let j=0;j<h;j++){
   const y=j+.5,cruces=[]
   for(let p=0,q=pol.length-1;p<pol.length;q=p++){
     const [a,b]=pol[p],[c,d]=pol[q]
     if((b>y)!==(d>y))cruces.push(a+(y-b)*(c-a)/(d-b))
   }
   cruces.sort((a,b)=>a-b)
   if(cruces.length%2)throw Error('Sección abierta')
   for(let i=0;i<cruces.length;i+=2){
     const a=Math.max(0,Math.floor(cruces[i])-14),b=Math.min(w,Math.ceil(cruces[i+1])+14)
     for(let y=Math.max(0,j-17);y<=Math.min(h-1,j+17);y++)clips.fill(1,y*w+a,y*w+b)
   }
 }
 return clips
}
function bitmaps(){
 const mask=filas(),rgb=Buffer.alloc(w*h*3),relieve=Buffer.alloc(w*h)
 const z=Array(4).fill(0),sum=z.slice()
 let n=0
 for(let j=0;j<h;j++){
   for(let i=0;i<w;i++){
     const idx=j*w+i
     if(!mask[idx]){rgb[3*idx]=154;rgb[3*idx+1]=147;rgb[3*idx+2]=134;relieve[idx]=124;continue}
     n++
     sum.fill(0)
     for(let m=0;m<4;m++){
       const uu=u0+(i+.25+.5*(m&1))*dx,vv=v0+hm-(j+.25+.5*(m>>1))*dy
       pintar(ux*uu+vx*vv,uy*uu+vy*vv,z)
       for(let k=0;k<4;k++)sum[k]+=.25*z[k]
     }
     for(let k=0;k<3;k++)rgb[3*idx+k]=srgb(sum[k])
     relieve[idx]=Math.round(255*clip(sum[3]))
   }
 }
 return {rgb,relieve,n}
}
function u32(x){const b=Buffer.alloc(4);b.writeUInt32BE(x>>>0);return b}
function trozo(nombre,p){
 const data=Buffer.concat([Buffer.from(nombre),p])
 return Buffer.concat([u32(p.length),data,u32(crc32(data))])
}
function png(data,c){
 const n=w*c,sub=Buffer.alloc((1+n)*h)
 for(let j=0;j<h;j++){
   sub[j*(n+1)]=1
   for(let k=0;k<n;k++)sub[j*(n+1)+k+1]=data[j*n+k]-(k<c?0:data[j*n+k-c])
 }
 const ihdr=Buffer.concat([u32(w),u32(h),Buffer.from([8,c===1?0:2,0,0,0])])
 const color=c===1?trozo('gAMA',u32(100000)):trozo('sRGB',Buffer.from([0]))
 return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),trozo('IHDR',ihdr),color,trozo('IDAT',deflateSync(sub,{level:6})),trozo('IEND',Buffer.alloc(0))])
}
const {rgb,relieve,n}=bitmaps()
const colores=png(rgb,3),alturas=png(relieve,1)
const info={id:'ES01',tipo:'empedrado_irregular',ancho_px:w,alto_px:h,ancho_m:wm,alto_m:hm,azimut_grados:294,origen_xy:[ux*u0+vx*v0,uy*u0+vy*v0],
 eje_u:[ux,uy],eje_v:[vx,vy],min_u_m:u0,min_v_m:v0,
 proyeccion:'U = (X × eje_u[0] + Y × eje_u[1] − min_u_m) / ancho_m. V = (X × eje_v[0] + Y × eje_v[1] − min_v_m) / alto_m. UV desde abajo para Blender. Desde arriba para UE se toma 1 − V. X = E − 437250, Y = N − 4572050. Unidades locales en metros.',
 uv_png_desde_arriba:[[ux/wm,uy/wm,-u0/wm],[-vx/hm,-vy/hm,1+v0/hm]],
 uv_blender_desde_abajo:[[ux/wm,uy/wm,-u0/wm],[vx/hm,vy/hm,-v0/hm]],
 rgb:{archivo:'RGB.png',sha256:hash(colores),bytes:colores.length,canales:3,espacio:'sRGB',pixeles_sha256:hash(rgb)},
 altura:{archivo:'Altura.png',sha256:hash(alturas),bytes:alturas.length,canales:1,espacio:'lineal',pixeles_sha256:hash(relieve),escala_mm:18},
 filtro_png:'Sub',muestras_por_pixel:4,pixeles_utiles_con_margen:n,
 shader_sha256:hash(readFileSync(ruta('canaleta.js'))),secciones_sha256:hash(readFileSync(ruta('Bandas_estudio.json'))),mascara_sha256:hash(readFileSync(ruta('../../../firme.json'))),
 limites:'Material procedural. El pigmento base no incluye humedad dinámica, cielo, oclusión o iluminación. El relieve es solo para normal o bump. No desplazar vértices ni usar para colisión. El margen externo no amplía la geometría.',
 procedencia:bandas.referencias}
console.log(info.rgb,info.altura,n)
if(process.argv.includes('--guardar')){
 writeFileSync(ruta(info.rgb.archivo),colores)
 writeFileSync(ruta(info.altura.archivo),alturas)
 writeFileSync(ruta('Texturas.json'),JSON.stringify(info,null,1)+'\n')
}
