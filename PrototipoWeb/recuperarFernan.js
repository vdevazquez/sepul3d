// Migración local del pretil de Fernán González y la parcela a cota baja.
// E y N son los metros locales del proyecto. Solo se trasladan posiciones
// antiguas que ahora quedarían dentro del volumen o con el ramal cortado.
import contornos from './contornos.json' with {type:'json'}
import C from './control.json' with {type:'json'}
import {path,roads,cuadricula,height,dist,closest,clear,invadido,wall,wallTramo,nearObstacle,fixedObstacles,onStairs,move,lerp} from './geo.js'
import {cuello,despeje} from './contactoMula.js'

const radios=[C.radioElvira,C.radioMula],epsilon=.0005
const bordes=contornos.filter(e=>e.id==='Fernan12')
// Ocho tramos ordenados de NO a SE, seguidos del recinto inferior. Cada
// pareja de vértices consecutivos del pretil es una sección transversal.
const tramos=bordes.slice(0,8).map(({puntos:[a,b,c,d]})=>{
 const u=lerp(a,b,.5),v=lerp(c,d,.5),l=dist(u,v),r=dist(a,b)*.5
 return {u,v,l,r,tx:(v[0]-u[0])/l,ty:(v[1]-u[1])/l}
})
const cerca=([x,y])=>x> -35&&x< -17&&y>62&&y<81
export function enFernan(p,r=0){
 if(!cerca(p))return false
 for(const {puntos}of bordes){
  let dentro=false
  for(let i=0,j=puntos.length-1;i<puntos.length;j=i++){
   const a=puntos[j],b=puntos[i]
   const d=dist(p,closest(p,a,b))
   if(d<r||d<1e-8)return true
   if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<a[0]+(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1]))dentro=!dentro
  }
  if(dentro)return true
 }
 return false
}
const lado=([x,y],[u,v],[s,t])=>(u-x)*(t-y)-(v-y)*(s-x)
export function cruzaFernan(p,m,r=.06){
 if(Math.max(p[0],m[0])+r< -30.65||Math.min(p[0],m[0])-r> -19.86||
    Math.max(p[1],m[1])+r<65.99||Math.min(p[1],m[1])-r>79.06)return false
 if(enFernan(p,r)||enFernan(m,r))return true
 for(const {puntos}of bordes)for(let i=0;i<puntos.length;i++){
  const a=puntos[i],b=puntos[(i+1)%puntos.length]
  if(lado(a,b,p)*lado(a,b,m)<0&&lado(p,m,a)*lado(p,m,b)<0)return true
  const d=dist(a,closest(a,p,m))
  if(d<r||d<1e-8)return true
 }
 return false
}
function chocaMula(m,ma){
 if(!cerca(m))return false
 if(enFernan(m,radios[1]-epsilon))return true
 const v=cuello(m,ma)
 for(const [a,r,,e]of [v,v[3].grupa,v[3].flanco]){
  if(cruzaFernan(a,e.extremo,r-epsilon))return true
 }
 return false
}
export function afectaFernan(p,m,ma,ramal){
 return enFernan(p,radios[0]-epsilon)||chocaMula(m,ma)||(!!ramal&&cruzaFernan(p,m))
}
function colision(v){
 for(const [a,r,,e]of [v,v[3].grupa,v[3].flanco]){
  if(wallTramo(a,e.extremo,r-epsilon,true))return true
 }
 return false
}
function lateralAnterior(p){
 let mejor,ancho=Infinity
 for(const {u,v,tx,ty}of tramos){
  const q=closest(p,u,v),d=dist(p,q)
  if(d<ancho){
   const lateral=(p[1]-q[1])*tx-(p[0]-q[0])*ty
   mejor=lateral
   ancho=d
  }
 }
 return mejor
}

const bancos=[[],[]]
function candidatos(k){
 const banco=bancos[k]
 if(banco.length)return banco
 const radio=radios[k],objetos=fixedObstacles(true,true)
 for(const tramo of tramos){
  const {u,v,l,r,tx,ty}=tramo
  const n=Math.ceil(l/.225)
  for(let j=0;j<=n;j++){
   if(j===0&&tramo!==tramos[0])continue
   const c=lerp(u,v,j/n)
   for(const lado of [-1,1])for(const extra of [.055,.24,.52,.84,1.18,1.52]){
    const al=d=>[c[0]-lado*ty*d,c[1]+lado*tx*d]
    const d=r+radio+extra,q=al(d)
    if(wall(q,radio+.036,true)||invadido(q,radio+.036)||onStairs(q))continue
    if(objetos.some(o=>nearObstacle(q,o,radio+.036)))continue
    // La salida debe seguir siendo practicable al dar un paso desde la
    // posición adaptada. Una pendiente falsa se rechaza sin suavizarla.
    const libre=al(d+.34),z=height(q)
    if(Math.abs(height(libre)-z)>.214||Math.abs(height(al(d-.19))-z)>.168)continue
    if(dist(q,move(q,libre,radio,true,objetos,!!k))<.31)continue
    banco.push({q,z,lado,angulo:Math.atan2(tx,ty)})
   }
  }
 }
 // El extremo del patio está varios metros por debajo de la calle alta.
 // Se explora la salida natural por el vial de abajo, incluido su margen
 // interior. Estos puntos solo se emplean al abrir una partida anterior.
 const abajo=path(roads.find(v=>String(v[5])==='292739247')[2])
 for(let m=22.8;m<=35.4;m+=.22){
  const p=abajo.at(m),fin=abajo.at(m+.12),l=dist(p,fin)
  if(l<.01)continue
  const tx=(fin[0]-p[0])/l,ty=(fin[1]-p[1])/l
  for(const h of [.12,.48,.84,1.2,1.54,1.88]){
   const q=[p[0]+ty*h,p[1]-tx*h]
   if(wall(q,radio+.036,true)||invadido(q,radio+.036)||onStairs(q))continue
   if(objetos.some(o=>nearObstacle(q,o,radio+.036)))continue
   const libre=[q[0]-ty*.34,q[1]+tx*.34],z=height(q)
   if(Math.abs(height(libre)-z)>.164)continue
   if(dist(q,move(q,libre,radio,true,objetos,!!k))<.31)continue
   banco.push({q,z,lado:1,angulo:Math.atan2(tx,ty)})
  }
 }
 return banco
}

export function salvarFernan(d,revisar=p=>p){
 if(!d.lab||!tramos.length)return false
 const anterior=[d.p,d.m],juntos=!!d.s.ramal
 const toca=[enFernan(d.p,radios[0]-epsilon),chocaMula(d.m,d.ma)]
 if(!toca.some(Boolean)&&!(juntos&&cruzaFernan(d.p,d.m)))return false
 function alternativas(k){
  const p=anterior[k],z=cuadricula(p)
  const lado=lateralAnterior(p)>.12?1:-1
  const opciones=[]
  for(const t of candidatos(k)){
   const l=dist(p,t.q)
   if(l>4.9)continue
   const cambio=t.lado!==lado
   const coste=l*l+.72*(z-t.z)**2+(cambio?(k?.37:1.6):0)
   opciones.push({...t,coste})
  }
  return opciones.sort((a,b)=>a.coste-b.coste)
 }
 // El coste combina distancia en planta y diferencia de cota. Al buscar una
 // pareja se conserva primero la raíz libre, si el cordón todavía alcanza.
 const opciones=anterior.map((p,k)=>{
  if(toca[k])return alternativas(k)
  const q=revisar(p,radios[k]-epsilon,!!k)
  return [{q,z:height(q),coste:0,ok:true,angulo:d.ma}]
 })
 const permitido=(v,k)=>v.ok??(v.ok=clear(anterior[k],v.q,.045,false))
 function buscar(){
  let mejor,mejorCoste=Infinity
  for(const a of opciones[0]){
   if(a.coste>=mejorCoste)break
   if(!permitido(a,0))continue
   for(const b of opciones[1]){
    const coste=a.coste+b.coste
    if(coste>=mejorCoste)break
    const l=dist(a.q,b.q)
    if(l<(juntos?1.84:radios[0]+radios[1]+.06))continue
    if(juntos&&(l>3.1||Math.abs(a.z-b.z)>.46*l||!clear(a.q,b.q,.093,true)||cruzaFernan(a.q,b.q)))continue
    if(!permitido(b,1))continue
    const dir=Math.atan2(a.q[0]-b.q[0],a.q[1]-b.q[1])
    const t=b.angulo,menor=Math.cos(t-d.ma)>=0?t:t+Math.PI
    for(const ma of juntos?[dir,d.ma]:[d.ma,menor,menor+Math.PI]){
     const v=cuello(b.q,ma)
     if(despeje(a.q,v)<.002||cerca(b.q)&&colision(v))continue
     mejor={p:a.q.slice(),m:b.q.slice(),ma}
     mejorCoste=coste
     break
    }
   }
  }
  return mejor
 }
 let mejor=buscar()
 if(!mejor){
  // Dejar quieta una raíz libre suele bastar. Si el ramal alterna niveles,
  // probar una segunda vez con las dos posiciones de la misma calle.
  for(let k=0;k<2;k++)if(!toca[k]&&cerca(anterior[k]))opciones[k].push(...alternativas(k))
  mejor=buscar()
 }
 if(!mejor)throw Error('Revisa la posición de la partida junto a la calle de Fernán González.')
 Object.assign(d,mejor)
 if(!d.hilo)d.trail=[]
 delete d.impulso
 return true
}
