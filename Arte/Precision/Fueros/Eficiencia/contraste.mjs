// Comparación aislada. El importador de Node inyecta la lista opcional en memoria.
import assert from 'node:assert/strict'
import {registerHooks} from 'node:module'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {performance} from 'node:perf_hooks'
import {cargar} from '../motor.mjs'
import {uvBanda,proyectorBanda} from '../banda.js'
import lf from '../LF01.json' with {type:'json'}
const u=p=>new URL(p,import.meta.url)
const ini=registerHooks({
 load(id,ctx,next){
  const src=next(id,ctx)
  if(!id.includes('/PrototipoWeb/tramado.js'))return src
  const r=readFileSync(u('Referencia.js.txt'),'utf8')
  assert(r.includes('const lotes=T.ShapeUtils.'))
  return {...src,source:r.replace('const lotes=T.ShapeUtils.','const lotes=tramo.triangulos??T.ShapeUtils.')}
 }})
const m=await cargar(true)
ini.deregister()
const P=lf.puntos,n=P.length
const area=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
const med=(t,q=.5)=>t.slice().sort((a,b)=>a-b)[Math.floor(t.length*q)]
const red=n=>+n.toFixed(8)
const suma=a=>a.reduce((s,c)=>s+c,0)
const soporte=()=>{
 const aristas=new Map()
 function linea(a,b){
  const minX=Math.min(a[0],b[0]),maxX=Math.max(a[0],b[0]),minY=Math.min(a[1],b[1]),maxY=Math.max(a[1],b[1])
  if(maxX<-22||minX>27||minY>-39||maxY<-49)return
  const key=[a.slice(0,2).join(','),b.slice(0,2).join(',')].sort().join(' ')
  if(!aristas.has(key))aristas.set(key,{a,b,minX,maxX,minY,maxY})
 }
 for(let x=-22;x<=27;x+=.5)for(let y=-39;y>=-49;y-=.5){
   const i=(152.5-y)*2,j=(x+152.5)*2
   if(m.bordeCells.has(i*1000+j))continue
   const A=[x,y],B=[x+.5,y],C=[x,y-.5],D=[x+.5,y-.5]
   linea(A,B);linea(B,D);linea(D,C);linea(C,A);linea(C,B)
 }
 for(const [i,j,k,t]of m.bordeFaces){
  if(t)continue
  const [a,b,c]=[i,j,k].map(k=>m.bordeVertices[k])
  linea(a,b);linea(b,c);linea(c,a)
 }
 return [...aristas.values()]
}
const aristas=soporte()
function coste(a,b){
 const x=Math.min(a[0],b[0]),X=Math.max(a[0],b[0]),y=Math.min(a[1],b[1]),Y=Math.max(a[1],b[1])
 let n=0
 for(const l of aristas){
  if(l.minX>X||l.maxX<x||l.minY>Y||l.maxY<y)continue
  if(area(a,b,l.a)*area(a,b,l.b)<0&&area(l.a,l.b,a)*area(l.a,l.b,b)<0)n++
 }
 return n+.1*m.dist(a,b)
}
function dividir(){
 const D=Array.from({length:n},()=>new Float64Array(n).fill(Infinity))
 const K=Array.from({length:n},()=>new Int16Array(n).fill(-1))
 for(let i=0;i<n-1;i++)D[i][i+1]=0
 // Un polígono simple y orientado en sentido positivo se divide en abanicos
 // de menor coste. Se preservan el orden de cada lado y todos los vértices.
 for(let salto=2;salto<n;salto++)for(let i=0;i<n-salto;i++){
  const j=i+salto,a=P[i],b=P[j]
  for(let k=i+1;k<j;k++){
   const p=P[k]
   if(area(a,p,b)<1e-9)continue
   const dx=Math.max(a[0],b[0],p[0])-Math.min(a[0],b[0],p[0])
   const dy=Math.max(a[1],b[1],p[1])-Math.min(a[1],b[1],p[1])
   const c=D[i][k]+D[k][j]+.075*dx*dy
   if(c<D[i][j]){D[i][j]=c;K[i][j]=k}
  }
  if(Number.isFinite(D[i][j]))D[i][j]+=coste(a,b)
 }
 const out=[]
 function recoger(i,j){
  if(j<=i+1)return
  const k=K[i][j]
  assert(k>i&&k<j)
  out.push([i,k,j]);recoger(i,k);recoger(k,j)
 }
 recoger(0,n-1)
 assert.equal(out.length,n-2)
 return out
}
const tr=dividir(),cand={...lf,triangulos:tr}
const pole=suma(P.map((a,k)=>area([0,0],a,P[(k+1)%n])))/2
const proy=proyectorBanda(lf.eje)
function examen(z){
 const g=m.superficie(z);uvBanda(g,z.eje,z.periodo,z.origen_uv)
 const {position:p,uv}=g.attributes,idx=g.index.array
 const punto=i=>[p.getX(i),-p.getZ(i),p.getY(i)]
 const tex=i=>[uv.getX(i)*z.periodo-z.origen_uv[0],-uv.getY(i)*z.periodo+z.origen_uv[1]]
 const dZ=[],dUV=[],distorsion=[]
 let degenerados=0,invertidos=0
 for(let i=0;i<idx.length;i+=3){
   const ids=[idx[i],idx[i+1],idx[i+2]],p=ids.map(punto),uv=ids.map(tex)
   const t=area(...p)
   if(t<0)invertidos++
   if(Math.abs(t)<1e-10)degenerados++
   const c=[0,1,2].map(i=>(p[0][i]+p[1][i]+p[2][i])/3)
   const q=[0,1].map(i=>(uv[0][i]+uv[1][i]+uv[2][i])/3)
   dZ.push(Math.abs(c[2]-m.height(c)))
   dUV.push(m.dist(q,proy(c[0],c[1])))
   for(let a=0;a<3;a++){
    const b=(a+1)%3,dist=m.dist(p[a],p[b])
    if(dist>.005)distorsion.push(m.dist(uv[a],uv[b])/dist)
   }
 }
 assert(Math.abs(g.userData.area-pole)<1e-7&&g.userData.vertical===0)
 assert(Math.max(...dZ)<.00001)
 let bytes=g.index.array.byteLength
 for(const a of Object.values(g.attributes))bytes+=a.array.byteLength
 const res={caras:idx.length/3,vertices:p.count,bytes,area:red(g.userData.area),vertical:g.userData.vertical,
   error_altura:red(Math.max(...dZ)),error_uv_p95:red(med(dUV,.95)),error_uv_max:red(Math.max(...dUV)),
   escala_uv:[red(Math.min(...distorsion)),red(Math.max(...distorsion))],degenerados,invertidos}
 g.dispose()
 return res
}
const ensayo=examen(cand),previo=examen(lf)
const veces=[[],[]]
for(let n=0;n<32;n++)for(const i of (n%2===0?[0,1]:[1,0])){
 const z=i?cand:lf
 const t=performance.now()
 const g=uvBanda(m.superficie(z),z.eje,z.periodo,z.origen_uv)
 const ms=performance.now()-t
 if(n>=8)veces[i].push(red(ms))
 g.dispose()
}
for(const [i,caso]of [previo,ensayo].entries())caso.ms={mediana:med(veces[i]),p95:med(veces[i],.95),muestras:veces[i]}
const fuentes=Object.fromEntries(['../LF01.json','../PieFueros.json','../motor.mjs','../banda.js','Referencia.js.txt','contraste.mjs'].map(n=>[n,createHash('sha256').update(readFileSync(u(n))).digest('hex')]))
const informe={metodo:'Recorte del suelo y proyección UV por Three.js en Node, sin GPU. Ocho repeticiones de calentamiento y 24 medidas por alternativa en orden alternado.',fuentes,previo,ensayo,
  incremento_bytes:Buffer.byteLength(JSON.stringify(cand))-Buffer.byteLength(JSON.stringify(lf)),n:n,aristas:aristas.length}
if(process.argv.includes('--guardar')){
 writeFileSync(u('Ensayo.json'),JSON.stringify(informe,null,2)+'\n')
 writeFileSync(u('Triangulos.json'),JSON.stringify(tr)+'\n')
}
for(const k of [previo,ensayo])console.log({...k,ms:k.ms.mediana})
