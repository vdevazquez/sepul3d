/** Lectura de atributos interpolados en una retícula uniforme de posiciones comunes. */
import {piezas,montar,liberar,height,mezclaEnBorde,sobreCanal,proyectorBanda} from './mallas.mjs'
import {writeFileSync} from 'node:fs'
const paso=.083,x0=.353,y0=.2649
const r=x=>+x.toFixed(8)
function stats(arr){
 if(!arr.length)return null
 const s=arr.slice().sort((a,b)=>a-b)
 return {media:r(s.reduce((a,b)=>a+b)/s.length),p95:r(s[Math.floor(s.length*.95)]),max:r(s.at(-1))}
}
function campo(g){
 const {position:p,normal:n,uv:v,color:c,canalES:e}=g.attributes
 const idx=g.index?.array||Array.from({length:p.count},(_,i)=>i)
 const out=new Map()
 let centros=0,area=0,maxZ=0,solapes=0,zero=0
 for(let s=0;s<idx.length;s+=3){
  const i=idx[s],j=idx[s+1],k=idx[s+2]
  const x=p.getX(i),y=-p.getZ(i),X=p.getX(j),Y=-p.getZ(j),U=p.getX(k),V=-p.getZ(k)
  const ux=X-x,uy=Y-y,vx=U-x,vy=V-y,A=ux*vy-uy*vx
  if(Math.abs(A)<1e-10){zero++;continue}
  const z=(p.getY(i)+p.getY(j)+p.getY(k))/3
  maxZ=Math.max(maxZ,Math.abs(z-height([(x+X+U)/3,(y+Y+V)/3])))
  centros++
  area+=A*.5
  const xmin=Math.ceil(Math.min(x,X,U)/paso-x0),xmax=Math.floor(Math.max(x,X,U)/paso-x0)
  const ymin=Math.ceil(Math.min(y,Y,V)/paso-y0),ymax=Math.floor(Math.max(y,Y,V)/paso-y0)
  for(let a=xmin;a<=xmax;a++)for(let b=ymin;b<=ymax;b++){
   const px=(a+x0)*paso,py=(b+y0)*paso,dx=px-x,dy=py-y
   const tj=(dx*vy-dy*vx)/A,tk=(ux*dy-uy*dx)/A,ti=1-tj-tk
   if(Math.min(ti,tj,tk)<-1e-10)continue
   const interp=(attr,d)=>attr.array[i*attr.itemSize+d]*ti+attr.array[j*attr.itemSize+d]*tj+attr.array[k*attr.itemSize+d]*tk
   const clave=a*1e5+b
   if(out.has(clave))solapes++
   const nn=[interp(n,0),interp(n,1),interp(n,2)],l=Math.hypot(...nn)
   const cortes=e?[interp(e,0),interp(e,1),interp(e,2),interp(e,3)]:null
   out.set(clave,{px,py,z:interp(p,1),n:nn.map(u=>u/l),uv:[interp(v,0),interp(v,1)],
    albedo:c?interp(c,0):null,alfa:c?.itemSize===4?interp(c,3):null,cortes})
  }
 }
 return {out,info:{centros,area:r(area),maxZ:r(maxZ),solapes,zero,cuadricula:out.size}}
}
const d=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
const angle=(a,b)=>Math.acos(Math.max(-1,Math.min(1,a[0]*b[0]+a[1]*b[1]+a[2]*b[2])))*180/Math.PI
function comparar(p){
 const [a,b]=[0,1].map(i=>{const g=montar(p,i,true),f=campo(g);liberar(g);return f})
 const f=p.id==='LF01'?proyectorBanda(p.eje):null
 const dz=[],ang=[],tex=[],gris=[],alpha=[],datoES=[],errA=[],errB=[],aBorde=[],bBorde=[]
 let foco=null,peor=-1
 for(const [k,u]of a.out){
  const v=b.out.get(k)
  if(!v)continue
  const {px:x,py:y}=u
  dz.push(Math.abs(v.z-u.z))
  const theta=angle(u.n,v.n)
  ang.push(theta)
  if(theta>peor){peor=theta;foco=[r(x),r(y)]}
  tex.push(d(u.uv,v.uv))
  if(v.albedo!=null)gris.push(Math.abs(v.albedo-u.albedo))
  if(p.borde_difuso){
   const t=mezclaEnBorde(x,y,p)
   alpha.push(Math.abs(v.alfa-u.alfa))
   errA.push(Math.abs(u.alfa-t));errB.push(Math.abs(v.alfa-t))
   if(t<.999999&&t>.000001){aBorde.push(errA.at(-1));bBorde.push(errB.at(-1))}
  }else if(p.id==='ES01'){
   const t=sobreCanal(x,y)
   const desvio=o=>Math.max(Math.abs(o.cortes[2]-t[2]),Math.abs(o.cortes[3]-t[3]))
   datoES.push(Math.max(...u.cortes.map((x,j)=>Math.abs(v.cortes[j]-x))))
   errA.push(desvio(u));errB.push(desvio(v))
  }else if(f){
   const t=f(x,y),err=o=>d([o.uv[0]*p.periodo-p.origen_uv[0],p.origen_uv[1]-o.uv[1]*p.periodo],t)
   errA.push(err(u));errB.push(err(v))
  }
 }
 return {id:p.id,paso,comun:dz.length,previo:a.info,ensayo:b.info,diferencias:{z:stats(dz),angulo_grados:stats(ang),
   mayor_angulo:foco,uv:stats(tex),tono:stats(gris),alfa:stats(alpha),canal:stats(datoES)},
   funcion:{previo:stats(errA),ensayo:stats(errB),muestras_en_transicion:aBorde.length,
   previo_transicion:stats(aBorde),ensayo_transicion:stats(bBorde)}}
}
if(import.meta.main){
 const salida=[]
 for(const p of piezas){
  const r=comparar(p),d=r.diferencias
  console.log(p.id,r.comun,r.ensayo.maxZ,d.z?.max,d.angulo_grados?.p95,d.angulo_grados?.max,d.alfa?.p95||0,r.funcion.previo?.p95||0,r.funcion.ensayo?.p95||0)
  salida.push(r)
 }
 if(process.argv.includes('--guardar'))writeFileSync(new URL('Muestras.json',import.meta.url),JSON.stringify(salida,null,1)+'\n')
}
