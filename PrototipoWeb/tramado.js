import {losaContinua} from './calidad.js'
import {uvCarcel} from '../Arte/Referencias/Pavimentos/carcel.js'
import {mezclaEnBorde} from './mezcla.js'
import * as T from 'three'
import {height} from './geo.js'
import {uvLosa} from './losas.js'
import {uvPlaza} from './adoquin.js'
import {bordeFaces,bordeVertices,bordeCells,usarNube} from './borde.js'
// Recorte de cada losa de cobertura en el plano horizontal. Los puntos
// intermedios heredan la Z de su triángulo, también en secciones irregulares.
const area=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

// Intersección en planta. Las tres rectas del soporte son semiplanos.
// Cada porción hereda después la cota de ese único plano.
function corte(v,a,b){
 if(!v.length)return v
 let p=v.at(-1),s=area(a,b,p)
 const out=[]
 for(const q of v){
   const r=area(a,b,q)
   if((s>=0)!==(r>=0)){
    const t=s/(s-r)
    out.push([p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t])
   }
   if(r>=0)out.push(q)
   p=q;s=r
 }
 return out
}
export function superficie(tramo){
 const {id,tipo,azimut}=tramo
 // Dejar intacta la lista de entrada, también al recibir un contorno horario.
 const pts=tramo.puntos
 const puntos=pts.reduce((s,p,i)=>s+area(pts[0],p,pts[(i+1)%pts.length]),0)<0?pts.slice().reverse():pts
 const x=puntos.map(a=>a[0]),y=puntos.map(a=>a[1])
 const left=Math.floor(Math.min(...x)),top=Math.ceil(Math.max(...y)),w=Math.ceil(Math.max(...x))-left,h=top-Math.floor(Math.min(...y))
 const theta=azimut*Math.PI/180,scale=tipo==='losa_clara'?3.25:1.86
 const pos=[],uv=[],uv2=[],ids=new Map()
 let caras=[]
 const f=Math.sin(theta)/scale,g=Math.cos(theta)/scale
 const indice=([x,y,z])=>{
  // En planta se comparte el vértice que recibirá WebGL. El umbral de
  // cota solo absorbe una unidad de redondeo Float32 a unos 100 m.
  let k=(Math.abs(x)<1e-10?0:Math.fround(x))+','+(Math.abs(y)<1e-10?0:Math.fround(y))
  const anterior=ids.get(k)
  if(anterior!==undefined&&Math.abs(z-pos[3*anterior+1])>1e-5)k+=','+Math.fround(z)
  if(!ids.has(k)){
   ids.set(k,pos.length/3)
   pos.push(x,z,-y)
   if(id==='T01')uv.push(...uvLosa(x,y))
   else if(id==='T02'&&!losaContinua)uv.push(...uvCarcel(x,y))
   else if(id==='P01'||id==='P05')uv.push(...uvPlaza(id,x,y))
   else uv.push(x*f+y*g,x*g-y*f)
   uv2.push(x/305+.5,y/305+.5)
  }
  return ids.get(k)
 }
 let completa=0,vertical=0,alternativos=0,lotes
 const triangulos=pol=>T.ShapeUtils.triangulateShape(pol.map(([x,y])=>new T.Vector2(x,y)),[])
 function recortar(a,b,c,muro=false){
  const doble=area(a,b,c)
  if(Math.abs(doble)<2e-10)return
  if(doble<0){const p=b;b=c;c=p}
  const clip=pol=>corte(corte(corte(pol,a,b),b,c),c,a)
  const v=clip(puntos)
  if(v.length<3)return
  const z=Math.abs(doble)
  const pie=p=>[p[0],p[1],a[2]+(area(a,p,c)*(b[2]-a[2])+area(a,b,p)*(c[2]-a[2]))/z]
  function emitir(q){
    for(let i=2;i<q.length;i++){
     const v=q[0],u=q[i-1],w=q[i],d=area(v,u,w)*.5
     if(Math.abs(d)<1e-10)continue
     if(muro){vertical+=Math.abs(d);continue}
     const l=indice(pie(v)),m=indice(pie(u)),n=indice(pie(w))
     if(l===m||m===n||n===l)continue
     completa+=Math.abs(d)
     if(d>0)caras.push(l,m,n)
     else caras.push(l,n,m)
    }
  }
  if(id==='J01'){
   // Sobre el talud del jardín el material cambia de proyección según la
   // normal de cada cara. Se conserva el reparto de vértices de la referencia.
   if(!lotes)lotes=triangulos(puntos)
   for(const [i,j,k]of lotes){
    const p=puntos[i],q=puntos[j],r=puntos[k]
    emitir(corte(corte(corte([a,b,c],p,q),q,r),r,p))
   }
   return
  }
  // Un polígono cóncavo puede recortar más de una región del triángulo.
  // En esos casos se resuelve solo esa cara por partes para conservar huecos.
  const n=v.length
  for(let i=0;i<n;i++){
   if(area(v[i],v[(i+1)%n],v[(i+2)%n])< -1e-11){
    const tri=triangulos(v)
    const total=v.reduce((s,p,j)=>s+area(v[0],p,v[(j+1)%v.length]),0)
    const suma=tri.reduce((s,[i,j,k])=>s+Math.abs(area(v[i],v[j],v[k])),0)
    if(Math.abs(suma-total)<1e-9){
     for(const [i,j,k] of tri)emitir([v[i],v[j],v[k]])
    }else{
     if(!lotes)lotes=triangulos(puntos)
     alternativos++
     for(const [i,j,k]of lotes)emitir(clip([puntos[i],puntos[j],puntos[k]]))
    }
    return
   }
  }
  emitir(v)
 }
 const X0=Math.min(...x),X1=Math.max(...x),Y0=Math.min(...y),Y1=Math.max(...y)
 // Se recorre una sola vez cada triángulo del suelo. Se acota el barrido
 // en X por los tramos que se cruzan con la fila de medio metro.
 for(let i=Math.floor((152.5-Y1)*2);i<Math.ceil((152.5-Y0)*2);i++){
   const y=152.5-i*.5
   let lo=Infinity,hi=-Infinity
   for(let k=0,j=puntos.length-1;k<puntos.length;j=k++){
    const a=puntos[j],b=puntos[k],dy=b[1]-a[1]
    if(Math.min(a[1],b[1])>y||Math.max(a[1],b[1])<y-.5)continue
    for(const h of [y,y-.5]){
     const t=dy===0?(h===y?0:1):Math.max(0,Math.min(1,(h-a[1])/dy))
     const x=a[0]+(b[0]-a[0])*t
     lo=Math.min(lo,x);hi=Math.max(hi,x)
    }
   }
   for(let j=Math.floor((lo+152.5)*2);j<Math.ceil((hi+152.5)*2);j++){
    if(bordeCells.has(i*1000+j))continue
    const x=j*.5-152.5,punto=(u,v)=>[u,v,height([u,v])]
    const l=punto(x,y),r=punto(x+.5,y),s=punto(x,y-.5),t=punto(x+.5,y-.5)
    recortar(l,s,r)
    recortar(s,t,r)
   }
 }
 if(usarNube)for(const [v,u,k,t] of bordeFaces){
   const r=bordeVertices[v],s=bordeVertices[u],q=bordeVertices[k]
   if(Math.min(r[0],s[0],q[0])>=X1||Math.max(r[0],s[0],q[0])<=X0||
      Math.min(r[1],s[1],q[1])>=Y1||Math.max(r[1],s[1],q[1])<=Y0)continue
   recortar(r,s,q,t!==0)
 }
 // La transparencia se define por una curva cúbica. Cuando las dos
 // puntas apenas muestrean la curva, partir la arista compartida en ambas
 // caras. Cada hijo sigue sobre su mismo plano y conserva los extremos.
 if(tramo.borde_difuso){
  const valores=[]
  function alfa(i){
   return valores[i]??=mezclaEnBorde(pos[3*i],-pos[3*i+2],tramo)
  }
  const aristas=new Map(),n=pos.length/3
  const medio=(a,b)=>{
   const k=a<b?a*n+b:b*n+a,antes=aristas.get(k)
   if(antes!==undefined)return antes
   const u=a*3,v=b*3,dx=pos[v]-pos[u],dy=pos[v+2]-pos[u+2]
   const peso=t=>mezclaEnBorde(pos[u]+dx*t,-pos[u+2]-dy*t,tramo)
   const t=peso(.5),f=alfa(a),g=alfa(b)
   let j=-1
   if(Math.abs(t-(f+g)*.5)>.065||Math.abs(f-g)>.8){
    let s=.5,w=t,error=Math.abs(t-(f+g)*.5)
    for(const h of [.25,.75,.375,.625]){
     const h1=peso(h),e=Math.abs(h1-(f+(g-f)*h))
     if(e>error+.045){s=h;w=h1;error=e}
    }
    j=indice([pos[u]+s*dx,-pos[u+2]-s*dy,pos[u+1]+(pos[v+1]-pos[u+1])*s]);valores[j]=w
    if(j===a||j===b)j=-1
   }
   aristas.set(k,j)
   return j
  }
  const nuevas=[]
  const dos=(a,b,c,i,j)=>nuevas.push(a,i,c,i,b,j,i,j,c)
  for(let h=0;h<caras.length;h+=3){
   const a=caras[h],b=caras[h+1],c=caras[h+2],i=medio(a,b),j=medio(b,c),k=medio(c,a)
   if(i>=0&&j>=0&&k>=0)nuevas.push(a,i,k,b,j,i,c,k,j,i,j,k)
   else if(i>=0&&j>=0)dos(a,b,c,i,j)
   else if(j>=0&&k>=0)dos(b,c,a,j,k)
   else if(k>=0&&i>=0)dos(c,a,b,k,i)
   else if(i>=0)nuevas.push(a,i,c,i,b,c)
   else if(j>=0)nuevas.push(b,j,a,j,c,a)
   else if(k>=0)nuevas.push(c,k,b,k,a,b)
   else nuevas.push(a,b,c)
  }
  caras=nuevas
 }
 const geo=new T.BufferGeometry()
 geo.setIndex(caras)
 for(const [k,v,n] of [['position',pos,3],['uv',uv,2],['uv2',uv2,2]])
  geo.setAttribute(k,new T.Float32BufferAttribute(v,n))
 geo.computeVertexNormals()
 geo.userData={id,anterior:8*w*h,area:completa,vertical,alternativos}
 return geo
}
