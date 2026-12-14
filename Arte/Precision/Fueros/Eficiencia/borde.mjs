import {piezas,montar,liberar} from './mallas.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
const red=x=>+x.toFixed(8)
export function bordes(g,p){
 const v=g.attributes.position,index=g.index.array,n=v.count
 const aristas=new Map()
 function anotar(i,j){
  const k=i<j?i*n+j:j*n+i
  aristas.set(k,(aristas.get(k)||0)+1)
 }
 let area=0,degenerados=0,invertidos=0,vertical=0
 for(let k=0;k<index.length;k+=3){
  const a=index[k],b=index[k+1],c=index[k+2]
  anotar(a,b);anotar(b,c);anotar(c,a)
  const t=((v.getX(c)-v.getX(a))*(v.getZ(b)-v.getZ(a))-(v.getX(b)-v.getX(a))*(v.getZ(c)-v.getZ(a)))*.5
  area+=t
  if(t<0)invertidos++
  if(Math.abs(t)<1e-10)degenerados++
 }
 let limite=0,multiples=0,contorno=0
 for(const [k,reps]of aristas){
  if(reps>2)multiples++
  if(reps!==1)continue
  limite++
  const a=Math.floor(k/n),b=k%n
  contorno+=Math.hypot(v.getX(b)-v.getX(a),v.getZ(b)-v.getZ(a))
 }
 let bytes=index.byteLength
 for(const k of Object.values(g.attributes))bytes+=k.array.byteLength
 let perimetro=0,poligono=0
 for(let i=0,j=p.puntos.length-1;i<p.puntos.length;j=i++){
   const [x,y]=p.puntos[j],[u,v]=p.puntos[i]
   perimetro+=Math.hypot(x-u,y-v);poligono+=(x*v-y*u)/2
 }
 return {vertices:n,caras:index.length/3,bytes,area:red(g.userData.area),vertical:g.userData.vertical,areaFloat:red(area),
  excesoArea:red(g.userData.area-poligono),perimetro:red(perimetro),excesoPerimetro:red(contorno-perimetro),
  limite,multiples,invertidos,degenerados,alternativos:g.userData.alternativos}
}
if(import.meta.main){
 const out=[]
 for(const p of piezas){
  const [previo,nuevo]=[0,1].map(i=>{const g=montar(p,i,false),r=bordes(g,p);liberar(g);return r})
  out.push({id:p.id,previo,nuevo})
  console.log(p.id,previo.caras,nuevo.caras,previo.excesoArea,nuevo.excesoArea,red(previo.excesoPerimetro),red(nuevo.excesoPerimetro),nuevo.invertidos,nuevo.degenerados,nuevo.alternativos)
 }
 if(process.argv.includes('--guardar'))writeFileSync(new URL('Bordes.json',import.meta.url),JSON.stringify(out,null,1)+'\n')
}
