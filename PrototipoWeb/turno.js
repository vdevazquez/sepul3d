import {centros,pasoLab,dist,lerp,wall,clamp} from './geo.js'
// Sección del vano de ensayo. El eje OSM y la planta quedan intactos.
// Se busca un sitio para pasar a ambos lados de una mula detenida. La
// solución solo aporta puntos de mira. La colisión del motor tiene veto.
const [a,b]=centros,largo=dist(a,b),ux=(b[0]-a[0])/largo,uy=(b[1]-a[1])/largo
const s=p=>(p[0]-a[0])*ux+(p[1]-a[1])*uy
const w=p=>(p[1]-a[1])*ux-(p[0]-a[0])*uy
const p0=pasoLab.at(pasoLab.near(a).m-2.85),p1=pasoLab.at(pasoLab.near(b).m+3.16)
const ini=s(p0),fin=s(p1),cols=199,dx=(fin-ini)/cols
const altura=x=>x<0?w(p0)*x/ini:x>largo?w(p1)*(x-largo)/(fin-largo):0
const xy=(x,y)=>[a[0]+x*ux-y*uy,a[1]+x*uy+y*ux]
const medio=40,dy=.04,n=medio*2+1
let calle
function secciones(){
 const v=[]
 for(let i=0;i<=cols;i++){
  const x=ini+i*dx,c=altura(x)
  const fila=[]
  for(let j=0;j<n;j++){
   const h=(j-medio)*dy,y=c+h,q=xy(x,y),muro=wall(q,.765,true)
   if(muro&&muro.d<.267)continue
   const tarifa=h*h+.95*(.765-(muro?.d??.765))**2
   fila.push({q,j,y,tarifa})
  }
  v.push(fila)
 }
 return v
}
export function azogueLibre(m){
 const longitudinal=s(m),transversal=w(m)
 if(longitudinal<ini+1.02||longitudinal>fin-1.10||Math.abs(transversal-altura(longitudinal))>1.47)return
 calle??=secciones()
 let prev=new Array(n)
 // Programación dinámica sobre secciones de unos 5 cm. Al exigir el
 // encadenamiento de todos los cortes se descartan huecos aislados.
 for(let i=0;i<=cols;i++){
  const actual=new Array(n)
  let paso=false
  for(const punto of calle[i]){
   const {q,j,y,tarifa}=punto
   if((i===0||i===cols)&&j!==medio)continue
   const d=dist(q,m)
   if(d<.837)continue
   let elegido=null,coste=Infinity
   if(!i)coste=0
   else for(let k=j-3;k<=j+3;k++){
    const ant=prev[k]
    if(!ant)continue
    const longitud=Math.abs(y-ant.y)
    if(longitud>.092)continue
    const valor=ant.coste+560*longitud*longitud+Math.abs(k-j)*.22
    if(valor<coste){coste=valor;elegido=ant}
   }
   if(coste===Infinity)continue
   paso=true
   actual[j]={q,y,coste:coste+tarifa+2*Math.max(0,1.3-d)**2,ant:elegido}
  }
  if(!paso)return null
  prev=actual
 }
 const nodos=[]
 for(let k=prev[medio];k;k=k.ant)nodos.push(k.q)
 nodos.reverse()
 return (p,dest)=>{
  const t=s(dest),u=s(p)
  if(t<ini||t>fin)return
  const i=clamp((u+clamp(t-u,-.070,.070)-ini)/dx,0,cols-.00001)
  return lerp(nodos[Math.floor(i)],nodos[Math.floor(i)+1],i%1)
 }
}
