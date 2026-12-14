// Estudio de grano sin juntas. Los tonos se ordenan por contraste relativo
// del paño con LF01 y la calzada, sin tomar la intensidad por reflectancia.
export const semilla=20250913,periodo=1.82
export function composicion(tipo='LF02',w=512){
 const n=w*w,h=w,calzada=tipo==='calzada'
 const color=new Uint8Array(n*4),relieve=new Uint8Array(n*4)
 let s=semilla
 const azar=()=>((s=s*16807%2147483647)/2147483647)-.5
 const cap=a=>Math.min(255,Math.max(0,Math.round(a)))
 const campo=new Float32Array(n)
 function ruido(k,peso){
  const m=Float32Array.from({length:k*k},azar)
  const base=new Int32Array(w),prox=new Int32Array(w),f=new Float32Array(w)
  for(let i=0;i<w;i++){
   const x=i*k/w,r=x-Math.floor(x)
   base[i]=Math.floor(x);prox[i]=(base[i]+1)%k;f[i]=r*r*(3-2*r)
  }
  for(let y=0;y<w;y++){
   const a=base[y]*k,b=prox[y]*k,T=f[y]
   for(let x=0;x<w;x++){
    const j=base[x],l=prox[x],U=f[x]
    const p=m[a+j]+(m[a+l]-m[a+j])*U,q=m[b+j]+(m[b+l]-m[b+j])*U
    campo[y*w+x]+=peso*(p+(q-p)*T)
   }
  }
 }
 ruido(5,9);ruido(12,6);ruido(22,6);ruido(73,10);ruido(186,15)
 for(let i=0;i<n;i++){
  const l=i*4,h=azar(),j=azar(),gota=azar(),claro=gota>.448?35:gota<-.472?-44:0
  const base=(calzada?106:151)+campo[i]+h*29+claro
  color[l]=cap(base+(calzada?1:5)+j*9)
  color[l+1]=cap(base+(calzada?1:1))
  color[l+2]=cap(base-(calzada?0:6)-j*6)
  color[l+3]=255
  relieve[l]=cap(137+h*86+campo[i]*1.6+.55*claro)
  relieve[l+1]=cap(200+j*36+campo[i]*.8)
  relieve[l+2]=0;relieve[l+3]=255
 }
 return {w,h,color,relieve,escala:calzada?.0036:.0042}
}
export function mezclaEnBorde(x,y,c){
 const e=c.borde_difuso
 let minimo=Infinity
 for(let j=1;j<e.length;j++){
  const [a,b]=e[j-1],u=e[j][0]-a,v=e[j][1]-b
  const f=Math.max(0,Math.min(1,((x-a)*u+(y-b)*v)/(u*u+v*v||1)))
  minimo=Math.min(minimo,(x-a-u*f)**2+(y-b-v*f)**2)
 }
 const t=Math.min(1,Math.sqrt(minimo)/c.desvanecer)
 return t*t*(3-2*t)
}
export function transicion(T,geo,material,c){
 const p=geo.attributes.position,uv=geo.attributes.uv,colors=[]
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),y=-p.getZ(i)
  uv.setXY(i,x/periodo,y/periodo)
  const f=.91+.047*Math.sin(x*1.72+Math.cos(y*.68))+.026*Math.cos(y*2.7+x)
  colors.push(f,f,f,mezclaEnBorde(x,y,c))
 }
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,4))
 material.vertexColors=true;material.transparent=true;material.depthWrite=false
 material.name=c.tipo==='calzada'?'Barbacana · calzada':'Tono intermedio sin juntas'
}
