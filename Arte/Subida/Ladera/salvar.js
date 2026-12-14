// Recuperación al abrir guardados anteriores al plano 10. En metros UTM locales.
// Solo cambia una posición si la nueva obra toca una cápsula o corta el ramal.
import C from '../../../PrototipoWeb/control.json' with {type:'json'}
import contornos from '../../../PrototipoWeb/contornos.json' with {type:'json'}
import {places,parts,equipamiento,feet,invadido,height,wall,dist,lerp,closest,onStairs,move,fixedObstacles,nearObstacle} from '../../../PrototipoWeb/geo.js'
import {cuello,despeje}from '../../../PrototipoWeb/contactoMula.js'
// El carro del corral permanece incluso al ocultar el tráfico contemporáneo.
// La prueba lo coteja con motor.props[1] sin introducir una importación circular.
const carro=[places.corral,.94,1.66]
const tapaCarro=(a,b,r)=>dist(carro[0],closest(carro[0],a,b))<r+carro[1]
const radios=[C.radioElvira,C.radioMula],epsilon=.0005
const ids=['Margen','Curva','Peana']
const punto=(p,u,r)=>p[0]>=u.x0-r&&p[0]<=u.x1+r&&p[1]>=u.y0-r&&p[1]<=u.y1+r
function anillo(p){
 const x=p.map(a=>a[0]),y=p.map(a=>a[1])
 return {p,x0:Math.min(...x),x1:Math.max(...x),y0:Math.min(...y),y1:Math.max(...y)}
}
function toca(a,b,r,muros){
 const x0=Math.min(a[0],b[0])-r,x1=Math.max(a[0],b[0])+r,y0=Math.min(a[1],b[1])-r,y1=Math.max(a[1],b[1])+r
 for(const h of muros){
   if(h.x0>x1||h.x1<x0||h.y0>y1||h.y1<y0)continue
   const p=h.p
   let dentro=false
   for(let j=0,i=p.length-1;j<p.length;i=j++){
     const u=p[i],v=p[j]
     if((u[1]>a[1])!==(v[1]>a[1])&&a[0]<(v[0]-u[0])*(a[1]-u[1])/(v[1]-u[1])+u[0])dentro=!dentro
     if(Math.min(u[0],v[0])>x1||Math.max(u[0],v[0])<x0||Math.min(u[1],v[1])>y1||Math.max(u[1],v[1])<y0)continue
     if(lado(a,b,u)*lado(a,b,v)<0&&lado(u,v,a)*lado(u,v,b)<0)return true
     if(dist(a,closest(a,u,v))<r||dist(b,closest(b,u,v))<r||dist(u,closest(u,a,b))<r||dist(v,closest(v,a,b))<r)return true
   }
   if(dentro)return true
 }
 return false
}
function lado(a,b,c){return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])}
const lotes=[]
for(const id of ids){
 const nuevas=contornos.filter(h=>h.id===id).map(h=>anillo(h.puntos))
 if(!nuevas.length)continue
 const limites=anillo(nuevas.flatMap(h=>h.p))
 const l={id,nuevas,limites,banco:[[],[]]}
 lotes.push(l)
}
export function lotesMuretes(){return lotes}
function preparar(l){
 if(l.anteriores)return
 const h=l.limites
 const previos=[...parts.flatMap(e=>e[1]),...equipamiento,...feet].filter(p=>!l.nuevas.some(a=>a.p===p))
 l.anteriores=[]
 for(const p of previos){
   const b=anillo(p)
   if(b.x0>h.x1+8||b.x1<h.x0-8||b.y0>h.y1+8||b.y1<h.y0-8)continue
   l.anteriores.push(b)
 }
 l.todas=[...l.nuevas,...l.anteriores]
 l.carro=l.id==='Peana'
}
function tocaBestia(v,muros,conCarro=false){
 for(const [a,r,,e]of [v,v[3].grupa,v[3].flanco])if(toca(a,e.extremo,r-epsilon,muros)||conCarro&&tapaCarro(a,e.extremo,r-epsilon))return true
 return false
}
export function afectaMuretes(d){
 return lotes.some(l=>conflicto(l,d))
}
export function conflicto(l,d){
 if(!punto(d.p,l.limites,3.8)&&!punto(d.m,l.limites,3.8))return
 const p=toca(d.p,d.p,radios[0]-epsilon,l.nuevas)
 const m=toca(d.m,d.m,radios[1]-epsilon,l.nuevas)
 const cuelloAfectado=punto(d.m,l.limites,2.1)&&tocaBestia(cuello(d.m,d.ma),l.nuevas)
 const cordel=!!d.s.ramal&&toca(d.p,d.m,.06,l.nuevas)
 if(p||m||cuelloAfectado||cordel)return {p,m,cuello:cuelloAfectado,cordel}
}
// Margen, borde público [0,3]. Curva, borde público [1,2]. El patio de Curva
// solo tiene preferencia si la cápsula ya estaba del lado norte y rozaba poco.
function preferencia(l,x,k){
 if(l.id==='Peana')return 0
 let mejor=Infinity,lado=0
 for(const {p}of l.nuevas){
    const j=l.id==='Margen'?1:3,u=p[j],v=p[(j+1)%4]
    const q=closest(x,u,v),d=dist(x,q)
    if(d>=mejor)continue
    mejor=d
    const a=((x[0]-q[0])*(v[1]-u[1])-(x[1]-q[1])*(v[0]-u[0]))/dist(u,v)
    lado=a>(l.id==='Curva'?radios[k]-.14:0)+1e-8?-1:1
 }
 return lado
}
export function candidatos(l,k){
 preparar(l)
 const salida=l.banco[k]
 if(salida.length)return salida
 const r=radios[k],objetos=[carro,...fixedObstacles(true,true)]
 for(const {p}of l.nuevas){
   const tramos=l.id==='Peana'?p.map((_,j)=>[j,0]):l.id==='Margen'?[[3,1],[1,-1]]:[[1,1],[3,-1]]
   for(const [j,lado]of tramos){
     const u=p[j],v=p[(j+1)%p.length],d=dist(u,v)
     const n=Math.ceil(d/.22),ex=(v[1]-u[1])/d,ey=(u[0]-v[0])/d
     for(let i=0;i<n;i++){
       const q=lerp(u,v,(i+.5)/n)
       const pos=h=>[q[0]+ex*h,q[1]+ey*h]
       for(const extra of [.06,.26,.56,.94,1.42,1.96]){
         const h=r+extra,t=pos(h),escalera=onStairs(t)
         if(k&&escalera||wall(t,r+.036,true)||invadido(t,r+.036)||toca(t,t,r+.036,l.todas))continue
         if(objetos.some(o=>nearObstacle(t,o,r+.036)))continue
         const z=height(t),paso=pos(h+.34)
         if(Math.abs(height(paso)-z)>.214||Math.abs(height(pos(h-.15))-z)>.168)continue
         if(dist(t,move(t,paso,r,true,objetos,!!k))<.31)continue
         salida.push({q:t,z,lado,escalera,angulo:Math.atan2(-ey,ex)})
       }
     }
   }
 }
 return salida
}
function resolver(l,d,afecta){
 preparar(l)
 const juntas=!!d.s.ramal,anteriores=[d.p,d.m],raiz=[afecta.p,afecta.m]
 const cerca=dist(d.p,d.m)<=4
 function opciones(k){
   const p=anteriores[k],lado=preferencia(l,p,k),z=height(p),r=[]
   for(const v of candidatos(l,k)){
     if(juntas&&v.escalera)continue
     const cuad=(p[0]-v.q[0])**2+(p[1]-v.q[1])**2
     if(cuad>4.9**2||Math.abs(z-v.z)>1.16)continue
     const cambio=v.lado!==lado
     const coste=Math.round(1e6*(cuad+.72*(z-v.z)**2+(cambio?2.45:0)))
     r.push({...v,coste})
   }
   return r.sort((a,b)=>a.coste-b.coste)
 }
 const listas=anteriores.map((q,k)=>raiz[k]?opciones(k):[{q,z:height(q),coste:0,ok:true,angulo:d.ma}])
 const libre=(v,k)=>v.ok??(v.ok=!toca(anteriores[k],v.q,.045,l.anteriores)&&(!l.carro||!tapaCarro(anteriores[k],v.q,.045)))
 function buscar(){
   let mejor,valor=Infinity
   for(const a of listas[0]){
     if(a.coste>=valor)break
     if(!libre(a,0))continue
     for(const b of listas[1]){
       const coste=a.coste+b.coste
       if(coste>=valor)break
       const largo=dist(a.q,b.q)
       if(largo<(juntas?1.84:radios[0]+radios[1]+.06)-1e-9||!libre(b,1))continue
       if(juntas&&(largo>3.1+1e-9||Math.abs(a.z-b.z)>.46*largo||toca(a.q,b.q,.096,l.todas)||l.carro&&tapaCarro(a.q,b.q,.096)))continue
       const hacia=Math.atan2(a.q[0]-b.q[0],a.q[1]-b.q[1])
       const signo=Math.cos(b.angulo-d.ma)>=0?b.angulo:b.angulo+Math.PI
       const vista=juntas?[hacia,d.ma,hacia+.28,hacia-.28]:[d.ma,signo,signo+Math.PI]
       for(const ma of vista){
         const v=cuello(b.q,ma)
         if(despeje(a.q,v)<.002||punto(b.q,l.limites,5)&&tocaBestia(v,l.todas,l.carro))continue
         mejor={p:a.q.slice(),m:b.q.slice(),ma};valor=coste
         break
       }
     }
   }
   return mejor
 }
 let salida=buscar()
 if(!salida||juntas&&Math.max(dist(salida.p,d.p),dist(salida.m,d.m))>2.66){
   // En una partida con la rienda atravesada o el hocico atrapado, los
   // centros pueden ser libres. Se prefiere conservar el primer apoyo.
   for(let k=0;k<2;k++)if(!raiz[k]&&(juntas||cerca||k===1&&afecta.cuello))listas[k].push(...opciones(k))
   salida=buscar()
 }
 if(!salida)throw Error('Revisa la posición guardada junto al murete de '+l.id+'.')
 Object.assign(d,salida)
}
export function salvarMuretes(d){
 if(!d.lab)return false
 let movida=false
 for(const l of lotes){
   const afecta=conflicto(l,d)
   if(!afecta)continue
   resolver(l,d,afecta)
   movida=true
 }
 if(movida){
   if(!d.hilo)d.trail=[]
   delete d.impulso
 }
 return movida
}
