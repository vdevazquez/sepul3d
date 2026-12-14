// Colocación al cargar una partida anterior al pretil. El tramo por el que
// se llegó permanece en la partida. No se usa para mover personajes en juego.
import perfil from '../Arte/Precision/Fueros/Perfil.json' with {type:'json'}
import contornos from './contornos.json' with {type:'json'}
import C from './control.json' with {type:'json'}
import {height,cuadricula,wall,invadido,dist,onStairs,closest,move,clear,fixedObstacles,nearObstacle,parts} from './geo.js'
const perfiles=contornos.filter(v=>v.id==='Fueros').map(m=>m.puntos)
const radio=[C.radioElvira,C.radioMula]
const cerca=([x,y],r=0)=>x>-22-r&&x<21+r&&y>-56-r&&y< -40+r
const cache=[[],[]]
const margen=.0005
const limite=parts.flatMap(p=>p[1]).filter(a=>a.some(q=>cerca(q,6)))
function toca(p,ring,r){
 let dentro=false
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
  const a=ring[j],b=ring[i]
  if(dist(p,closest(p,a,b))<r)return true
  if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<a[0]+(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1]))dentro=!dentro
 }
 return dentro
}
export function enPretil(p,r=0){
 return cerca(p,r)&&perfiles.some(v=>toca(p,v,r))
}
export function cruzaPretil(a,b){
 if(!cerca(a,3.3)||!cerca(b,3.3))return false
 const lado=([x,y],[u,v],[s,t])=>(u-x)*(t-y)-(v-y)*(s-x)
 for(const anillo of perfiles)for(let i=0,j=anillo.length-1;i<anillo.length;j=i++){
  const u=anillo[i],v=anillo[j]
  if(lado(a,b,u)*lado(a,b,v)<0&&lado(u,v,a)*lado(u,v,b)<0)return true
  if(dist(u,closest(u,a,b))<.061||dist(a,closest(a,u,v))<.061||dist(b,closest(b,u,v))<.061)return true
 }
 return false
}
function lugares(k){
 const banco=cache[k]
 if(banco.length)return banco
 const r=radio[k],obst=fixedObstacles(true,true)
 for(const [j,a] of perfil.calle.entries()){
  const b=perfil.exterior[j],l=dist(a,b)
  const n=[(a[0]-b[0])/l,(a[1]-b[1])/l]
  for(const signo of [1,-1]){
   const ref=signo>0?a:b
   for(const libre of [.10,.42,.82]){
    const d=(r+libre)*signo
    const q=[ref[0]+n[0]*d,ref[1]+n[1]*d]
    if(wall(q,r+.04,true)||onStairs(q)||invadido(q,r+.04))continue
    if(obst.some(o=>nearObstacle(q,o,r+.04))||limite.some(v=>toca(q,v,r+.04)))continue
    // En la cara exterior se exige un apoyo de salida, también por la pendiente.
    const destino=[q[0]+signo*n[0]*.42,q[1]+signo*n[1]*.42]
    if(dist(q,move(q,destino,r,true,obst,!!k))<.38)continue
    const z=height(q)
    if(Math.abs(z-height(destino))>.29)continue
    banco.push({q,z,signo})
   }
  }
 }
 return banco
}
function opciones(p,k){
 const z=cuadricula(p),out=[]
 for(const {q,z:h,signo} of lugares(k)){
  const d=dist(p,q)
  if(d>3.8)continue
  // Cuando el borde era ambiguo se prefiere el lado calle. Si el apoyo
  // anterior estaba a cota inferior, podrá conservar su propio lado.
  if(signo<0&&z-h>1.45)continue
  out.push({q,coste:d*d+.55*(h-z)**2+(signo<0?.23:0)})
 }
 return out.sort((a,b)=>a.coste-b.coste)
}
export function salvarPretil(d,revisar){
 if(!perfiles.length||!d.lab)return false
 const poses=[d.p,d.m],afecta=poses.map((p,k)=>enPretil(p,radio[k]-margen))
 const juntos=!!d.s.ramal
 if(!afecta.some(Boolean)&&(!juntos||!cruzaPretil(...poses)))return false
 const candidatos=poses.map((p,k)=>afecta[k]?opciones(p,k):[{q:revisar(p,radio[k]-margen,!!k),coste:0,ok:true}])
 const permite=(c,k)=>c.ok??(c.ok=clear(poses[k],c.q,.045,false))
 function buscar(){
  let coste=Infinity,salida
  for(const a of candidatos[0]){
   if(a.coste>=coste)break
   if(!permite(a,0))continue
   for(const b of candidatos[1]){
    const c=a.coste+b.coste
    if(c>=coste)break
    const l=dist(a.q,b.q)
    if(l<(juntos?1.84:radio[0]+radio[1]+.06)||juntos&&l>3.1||!permite(b,1))continue
    if(juntos&&Math.abs(height(a.q)-height(b.q))>l*.48)continue
    if(juntos&&(!clear(a.q,b.q,.1,true)||cruzaPretil(a.q,b.q)))continue
    coste=c;salida=[a.q.slice(),b.q.slice()]
    break
   }
  }
  return salida
 }
 let mejor=buscar()
 if(!mejor&&juntos){
  // Primero se intenta dejar quieta a la persona o a la mula que ya está
  // libre. Si la nueva pared corta la cuerda, se conservan unión y cargas.
  for(let k=0;k<2;k++)if(!afecta[k])candidatos[k].push(...opciones(poses[k],k))
  mejor=buscar()
 }
 if(!mejor)throw Error('El guardado en Los Fueros requiere revisar la posición junto al pretil.')
 ;[d.p,d.m]=mejor
 if(!d.hilo)d.trail=[]
 delete d.impulso
 if(juntos)d.ma=Math.atan2(d.p[0]-d.m[0],d.p[1]-d.m[1])
 return true
}
